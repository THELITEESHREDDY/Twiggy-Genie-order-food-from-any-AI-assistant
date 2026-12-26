# app/modules/dishes/services.py
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import Dish, VegType
from .schemas import DishResponse
from modules.restaurants.models import Restaurant
from modules.restaurants.services import distance_km


async def list_dishes(
    db: AsyncSession,
    restaurant_id: str | None = None,
    q: str | None = None,
    cuisine: str | None = None,
    veg_type: VegType | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    rating: float | None = None,
    spicy: bool | None = None,
    is_open: bool | None = None,
    city:str | None =None,
    lat: float | None = None,
    lon: float | None = None,
    limit: int = 20,
    offset: int = 0,
) -> list[DishResponse]:
    stmt = select(Dish).join(Dish.restaurant)
    
    if q and q.strip():
        
        stmt = stmt.where(
            Dish.name.icontains(q.strip(), autoescape=True)
        )

    if restaurant_id is not None:
        stmt = stmt.where(Restaurant.id == restaurant_id)
    if cuisine:
        stmt = stmt.where(Restaurant.cuisine.ilike(cuisine))
    if veg_type is not None:
        stmt = stmt.where(Dish.veg_type == veg_type)
    if min_price is not None:
        stmt = stmt.where(Dish.price >= min_price)
    if max_price is not None:
        stmt = stmt.where(Dish.price <= max_price)
    if rating is not None:
        stmt = stmt.where(Dish.rating >= rating)
    if spicy is not None:
        # Define spicy as level 3 or higher.
        stmt = stmt.where(
            Dish.spice_level >= 3 if spicy
            else Dish.spice_level < 3
        )
    if city is not None:
        stmt = stmt.where(Restaurant.city == city)
    if is_open is not None:
        stmt = stmt.where(Restaurant.is_open == is_open)

    stmt = stmt.order_by(Dish.rating.desc(), Dish.id)

    if lat is not None and lon is not None:
        rows = (await db.execute(
            stmt.add_columns(Restaurant.lat, Restaurant.lng)
        )).all()
        rows.sort(key=lambda row: (
            distance_km(lat, lon, row[1], row[2]),
            -row[0].rating,
            row[0].id,
        ))
        dishes = [row[0] for row in rows[offset:offset + limit]]
    else:
        dishes = (await db.scalars(
            stmt.offset(offset).limit(limit)
        )).all()

    return [
        DishResponse.model_validate(d, from_attributes=True)
        for d in dishes
    ]