import re
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from .schemas import SearchFilters
from ..restaurants.services import list_restaurants
from ..dishes.services import list_dishes
from .schemas import SearchFilters,SearchResponse


async def search(
    db: AsyncSession,
    q: str,
    lat: float | None = None,
    lon: float | None = None,
    limit: int = 20,
    offset: int = 0,
) -> SearchResponse:
    filters = parse_query(q, lat=lat, lon=lon)

    if filters.near_me and (lat is None or lon is None):
        raise HTTPException(
            status_code=422,
            detail="Latitude and longitude are required for 'near me'.",
        )

    restaurants = await list_restaurants(
        db,
        q=filters.q,
        city=filters.city,
        lat=lat,
        lon=lon,
        limit=limit,
        offset=offset,
    )

    dishes = await list_dishes(
        db,
        q=filters.q,
        city=filters.city,
        lat=lat,
        lon=lon,
        limit=limit,
        offset=offset,
    )

    return SearchResponse(
        restaurants=restaurants,
        dishes=dishes,
    )

def parse_query(
    q: str,
    lat: float | None = None,
    lon: float | None = None,
) -> SearchFilters:
    text = q.strip()
    filters = SearchFilters(lat=lat, lon=lon)

    if re.search(r"\bnear me\b", text, re.IGNORECASE):
        filters.near_me = True
        text = re.sub(r"\bnear me\b", "", text, flags=re.IGNORECASE)

    city_match = re.search(r"\bin\s+(.+)$", text, re.IGNORECASE)
    if city_match:
        filters.city = city_match.group(1).strip()
        text = text[:city_match.start()]

    filters.q = text.strip() or None
    return filters

