"""Interaction API routes."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import List, Optional

from app.database import get_db
from app.models.models import (
    Interaction, InteractionAttendee, InteractionMaterial,
    InteractionSample, HCP
)
from app.schemas.schemas import (
    InteractionCreate, InteractionUpdate, InteractionResponse
)

router = APIRouter(prefix="/api/interactions", tags=["Interactions"])


def _interaction_query():
    """Base query with all relationships eagerly loaded."""
    return (
        select(Interaction)
        .options(
            selectinload(Interaction.hcp),
            selectinload(Interaction.attendees),
            selectinload(Interaction.materials).selectinload(InteractionMaterial.material),
            selectinload(Interaction.samples).selectinload(InteractionSample.sample),
            selectinload(Interaction.follow_ups),
        )
    )


@router.get("", response_model=List[InteractionResponse])
async def list_interactions(
    hcp_id: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """List interactions, optionally filtered by HCP."""
    query = _interaction_query()
    if hcp_id:
        query = query.where(Interaction.hcp_id == hcp_id)
    query = query.order_by(Interaction.created_at.desc())
    result = await db.execute(query)
    return result.scalars().unique().all()


@router.get("/{interaction_id}", response_model=InteractionResponse)
async def get_interaction(interaction_id: int, db: AsyncSession = Depends(get_db)):
    """Get a single interaction by ID."""
    query = _interaction_query().where(Interaction.id == interaction_id)
    result = await db.execute(query)
    interaction = result.scalar_one_or_none()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return interaction


@router.post("", response_model=InteractionResponse, status_code=201)
async def create_interaction(
    data: InteractionCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create a new interaction."""
    # Verify HCP exists
    hcp = await db.execute(select(HCP).where(HCP.id == data.hcp_id))
    if not hcp.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="HCP not found")

    # Create interaction
    interaction_data = data.model_dump(exclude={"attendees", "material_ids", "sample_entries"})
    interaction = Interaction(**interaction_data)
    db.add(interaction)
    await db.flush()

    # Add attendees
    if data.attendees:
        for att in data.attendees:
            db.add(InteractionAttendee(
                interaction_id=interaction.id,
                attendee_name=att.attendee_name,
            ))

    # Add materials
    if data.material_ids:
        for mat_id in data.material_ids:
            db.add(InteractionMaterial(
                interaction_id=interaction.id,
                material_id=mat_id,
            ))

    # Add samples
    if data.sample_entries:
        for sample_entry in data.sample_entries:
            db.add(InteractionSample(
                interaction_id=interaction.id,
                sample_id=sample_entry.sample_id,
                quantity=sample_entry.quantity,
            ))

    await db.flush()

    # Re-fetch with relationships
    query = _interaction_query().where(Interaction.id == interaction.id)
    result = await db.execute(query)
    return result.scalar_one()


@router.put("/{interaction_id}", response_model=InteractionResponse)
async def update_interaction(
    interaction_id: int,
    data: InteractionUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update an existing interaction."""
    result = await db.execute(select(Interaction).where(Interaction.id == interaction_id))
    interaction = result.scalar_one_or_none()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")

    # Update scalar fields
    update_data = data.model_dump(exclude_unset=True, exclude={"attendees", "material_ids", "sample_entries"})
    for key, value in update_data.items():
        setattr(interaction, key, value)

    # Update attendees if provided
    if data.attendees is not None:
        # Remove old attendees
        old_attendees = await db.execute(
            select(InteractionAttendee).where(InteractionAttendee.interaction_id == interaction_id)
        )
        for att in old_attendees.scalars().all():
            await db.delete(att)
        # Add new attendees
        for att in data.attendees:
            db.add(InteractionAttendee(
                interaction_id=interaction_id,
                attendee_name=att.attendee_name,
            ))

    # Update materials if provided
    if data.material_ids is not None:
        old_mats = await db.execute(
            select(InteractionMaterial).where(InteractionMaterial.interaction_id == interaction_id)
        )
        for m in old_mats.scalars().all():
            await db.delete(m)
        for mat_id in data.material_ids:
            db.add(InteractionMaterial(interaction_id=interaction_id, material_id=mat_id))

    # Update samples if provided
    if data.sample_entries is not None:
        old_samples = await db.execute(
            select(InteractionSample).where(InteractionSample.interaction_id == interaction_id)
        )
        for s in old_samples.scalars().all():
            await db.delete(s)
        for se in data.sample_entries:
            db.add(InteractionSample(
                interaction_id=interaction_id,
                sample_id=se.sample_id,
                quantity=se.quantity,
            ))

    await db.flush()

    # Re-fetch
    query = _interaction_query().where(Interaction.id == interaction_id)
    result = await db.execute(query)
    return result.scalar_one()


@router.delete("/{interaction_id}", status_code=204)
async def delete_interaction(interaction_id: int, db: AsyncSession = Depends(get_db)):
    """Delete an interaction."""
    result = await db.execute(select(Interaction).where(Interaction.id == interaction_id))
    interaction = result.scalar_one_or_none()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    await db.delete(interaction)
