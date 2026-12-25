from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from Twiggy_Commerce_Api.modules.users.services import get_current_active_user

from .models import Dish
from .schemas import DishResponse


async def list_restaurant_dishes(
    db: AsyncSession, restaurant_id: str
) -> list[DishResponse]:
    stmt = (
        select(Dish)
        .where(Dish.restaurant_id == restaurant_id)
        .order_by(Dish.name, Dish.id)
    )
    dishes = (await db.scalars(stmt)).all()
    return [
        DishResponse.model_validate(dish, from_attributes=True)
        for dish in dishes
    ]



from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from db.session import get_db
from .models import VegType
from .schemas import DishResponse
from .services import list_dishes

router = APIRouter(prefix="/api/dishes", tags=["Dishes"])


@router.get("", response_model=list[DishResponse])
async def get_dishes(
    q: str | None = None,
    cuisine: str | None = None,
    veg_type: VegType | None = None,
    min_price: float | None = Query(None, ge=0),
    max_price: float | None = Query(None, ge=0),
    rating: float | None = Query(None, ge=0, le=5),
    spicy: bool | None = None,
    is_open: bool | None = None,
    lat: float | None = Query(None, ge=-90, le=90),
    lon: float | None = Query(None, ge=-180, le=180),
    city:str | None = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    if (lat is None) != (lon is None):
        raise HTTPException(422, "Provide both lat and lon.")
    if min_price is not None and max_price is not None:
        if min_price > max_price:
            raise HTTPException(422, "min_price exceeds max_price.")

    return await list_dishes(
        db, q=q, cuisine=cuisine, veg_type=veg_type,
        min_price=min_price, max_price=max_price,
        rating=rating, spicy=spicy,
        is_open=is_open, lat=lat, lon=lon,
        limit=limit, offset=offset,city=city
    )