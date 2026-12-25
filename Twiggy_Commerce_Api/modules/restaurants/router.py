from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from Twiggy_Commerce_Api.modules.users.services import get_current_active_user
from db.session import get_db
from .schemas import RestaurantSummaryResponse
from .services import get_restaurant, list_restaurants

from modules.dishes.services import list_dishes
from modules.dishes.schemas import DishResponse
from .models import Restaurant
router = APIRouter(prefix="/api/restaurants", tags=["Restaurants"])


@router.get("", response_model=list[RestaurantSummaryResponse])
async def get_restaurants(
    q: str | None = None,
    city: str | None = None,
    cuisine: str | None = None,
    min_rating: float | None = Query(None, ge=0, le=5),
    lat: float | None = Query(None, ge=-90, le=90),
    lon: float | None = Query(None, ge=-180, le=180),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    if (lat is None) != (lon is None):
        raise HTTPException(
            status_code=422,
            detail="Provide both lat and lon, or neither.",
        )

    return await list_restaurants(
        db, q=q, city=city, cuisine=cuisine,
        min_rating=min_rating, lat=lat, lon=lon,
        limit=limit, offset=offset,
    )


# modules/restaurants/router.py

@router.get("/{restaurant_id}", response_model=RestaurantSummaryResponse)
async def get_restaurant_by_id(
    restaurant_id: str,
    db: AsyncSession = Depends(get_db),
):
    restaurant = await get_restaurant(db, restaurant_id)

    if restaurant is None:
        raise HTTPException(status_code=404, detail="Restaurant not found")

    return restaurant



@router.get("/{restaurant_id}/dishes", response_model=list[DishResponse])
async def get_restaurant_dishes(
    restaurant_id: str,
    db: AsyncSession = Depends(get_db),
):
    if await db.get(Restaurant, restaurant_id) is None:
        raise HTTPException(status_code=404, detail="Restaurant not found")

    return await list_dishes(db, restaurant_id)

from .schemas import RestaurantDetailResponse
from .services import get_restaurant


@router.get(
    "/{restaurant_id}",
    response_model=RestaurantDetailResponse,
)
async def get_restaurant_by_id(
    restaurant_id: str,
    db: AsyncSession = Depends(get_db),
):
    restaurant = await get_restaurant(db, restaurant_id)
    if restaurant is None:
        raise HTTPException(404, "Restaurant not found")
    return restaurant