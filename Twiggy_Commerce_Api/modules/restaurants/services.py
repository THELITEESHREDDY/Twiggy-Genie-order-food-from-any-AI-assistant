from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from math import asin, cos, radians, sin, sqrt

from .models import Restaurant
from .schemas import RestaurantSummaryResponse,RestaurantDetailResponse
from modules.dishes.models import Dish, VegType

def distance_km(lat1: float, lon1: float,
                lat2: float, lon2: float) -> float:
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = (
        sin(dlat / 2) ** 2
        + cos(radians(lat1)) * cos(radians(lat2))
        * sin(dlon / 2) ** 2
    )
    return 6371 * 2 * asin(sqrt(min(1.0, a)))


async def list_restaurants(
    db: AsyncSession,
    *,
    q: str | None = None,
    city: str | None = None,
    cuisine: str | None = None,
    veg_type: VegType | None = None,
    min_rating: float | None = None,
    lat: float | None = None,
    lon: float | None = None,
    limit: int,
    offset:int
) -> list[RestaurantSummaryResponse]:
    stmt = select(Restaurant)

    if q and q.strip():
        term = q.strip()
        stmt = stmt.where(or_(
            Restaurant.name.icontains(term, autoescape=True),
            Restaurant.description.icontains(term, autoescape=True),
            Restaurant.city.icontains(term, autoescape=True),
            Restaurant.dishes.any(
                Dish.name.icontains(term, autoescape=True)
            ),
        ))

    if city:
        stmt = stmt.where(Restaurant.city.ilike(city))

    if cuisine:
        stmt = stmt.where(Restaurant.cuisine.ilike(cuisine))

    if veg_type is not None:
        stmt = stmt.where(
            Restaurant.dishes.any(Dish.veg_type == veg_type)
        )

    if min_rating is not None:
        stmt = stmt.where(Restaurant.rating >= min_rating)

    stmt = stmt.order_by(Restaurant.rating.desc(), Restaurant.id)
    has_location = lat is not None and lon is not None

    if not has_location:
        stmt = stmt.offset(offset).limit(limit)

    restaurants = (await db.scalars(stmt)).all()
    results = []

    for restaurant in restaurants:
        item = RestaurantSummaryResponse.model_validate(
            restaurant, from_attributes=True
        )
        if has_location:
            item.distance_km = distance_km(
                lat, lon, restaurant.lat, restaurant.lng
            )
        results.append(item)

    if has_location:
        results.sort(key=lambda r: (r.distance_km, -r.rating, r.id))
        return results[offset:offset + limit]

    return results



async def get_restaurant(
    db: AsyncSession,
    restaurant_id: str,
) -> RestaurantDetailResponse | None:
    restaurant = await db.get(Restaurant, restaurant_id)
    if restaurant is None:
        return None

    summary = RestaurantSummaryResponse.model_validate(
        restaurant, from_attributes=True
    )
    dishes = await list_dishes(db, restaurant_id)

    return RestaurantDetailResponse(
        **summary.model_dump(),
        dishes=dishes,
    )

async def list_dishes(db: AsyncSession, restaurant_id: str):
    result = await db.scalars(
        select(Dish).where(Dish.restaurant_id == restaurant_id)
    )
    return result.all()