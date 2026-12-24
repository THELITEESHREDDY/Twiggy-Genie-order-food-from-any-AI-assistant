# app/modules/search/router.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from db.session import get_db
from .schemas import SearchResponse
from .services import search

router = APIRouter(prefix="/api", tags=["Search"])


@router.get("/search", response_model=SearchResponse)
async def search_endpoint(
    q: str = Query(..., min_length=1),
    lat: float | None = Query(None, ge=-90, le=90),
    lon: float | None = Query(None, ge=-180, le=180),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    if (lat is None) != (lon is None):
        raise HTTPException(422, "Provide both lat and lon.")

    return await search(
        db, q=q, lat=lat, lon=lon,
        limit=limit, offset=offset,
    )