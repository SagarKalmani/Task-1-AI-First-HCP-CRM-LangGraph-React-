"""HCP API routes."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional

from app.database import get_db
from app.models.models import HCP
from app.schemas.schemas import HCPCreate, HCPResponse

router = APIRouter(prefix="/api/hcps", tags=["HCPs"])


@router.get("", response_model=List[HCPResponse])
async def list_hcps(
    search: Optional[str] = Query(None, description="Search by name, specialty, or territory"),
    db: AsyncSession = Depends(get_db),
):
    """List all HCPs with optional search filter."""
    query = select(HCP)
    if search:
        search_term = f"%{search}%"
        query = query.where(
            (HCP.name.ilike(search_term)) |
            (HCP.specialty.ilike(search_term)) |
            (HCP.territory.ilike(search_term))
        )
    query = query.order_by(HCP.name)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{hcp_id}", response_model=HCPResponse)
async def get_hcp(hcp_id: int, db: AsyncSession = Depends(get_db)):
    """Get a single HCP by ID."""
    result = await db.execute(select(HCP).where(HCP.id == hcp_id))
    hcp = result.scalar_one_or_none()
    if not hcp:
        raise HTTPException(status_code=404, detail="HCP not found")
    return hcp


@router.post("", response_model=HCPResponse, status_code=201)
async def create_hcp(hcp_data: HCPCreate, db: AsyncSession = Depends(get_db)):
    """Create a new HCP."""
    hcp = HCP(**hcp_data.model_dump())
    db.add(hcp)
    await db.flush()
    await db.refresh(hcp)
    return hcp
