"""Materials and Samples API routes."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.database import get_db
from app.models.models import Material, Sample
from app.schemas.schemas import MaterialResponse, SampleResponse

router = APIRouter(prefix="/api", tags=["Materials & Samples"])


@router.get("/materials", response_model=List[MaterialResponse])
async def list_materials(db: AsyncSession = Depends(get_db)):
    """List all available materials."""
    result = await db.execute(select(Material).order_by(Material.name))
    return result.scalars().all()


@router.get("/samples", response_model=List[SampleResponse])
async def list_samples(db: AsyncSession = Depends(get_db)):
    """List all available samples."""
    result = await db.execute(select(Sample).order_by(Sample.name))
    return result.scalars().all()
