from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from Twiggy_Commerce_Api.modules.users.services import get_current_active_user
from modules.users.models import User
from db.session import get_db
from . import services
from .schemas import AddCartItem, UpdateCartItem, CartResponse

router = APIRouter(prefix="/api/cart", tags=["Cart"],dependencies=[Depends(get_current_active_user)],)


@router.get("", response_model=CartResponse)
async def get_cart(
    lat: float | None = Query(None, ge=-90, le=90),
    lon: float | None = Query(None, ge=-180, le=180),
    db: AsyncSession = Depends(get_db),
):
    if (lat is None) != (lon is None):
        raise HTTPException(422, "Provide both lat and lon.")
    cart = await services.get_cart(db)
    await db.commit()  # Persist an auto-created cart.
    return cart


@router.post("/items", response_model=CartResponse)
async def add_item(body: AddCartItem, db: AsyncSession = Depends(get_db)):
    return await services.add_item(db, body.dish_id, body.quantity)


@router.patch("/items/{dish_id}", response_model=CartResponse)
async def update_item(
    dish_id: str, body: UpdateCartItem,
    db: AsyncSession = Depends(get_db),
):
    return await services.update_item(db, dish_id, body.quantity)


@router.delete("/items/{dish_id}", response_model=CartResponse)
async def remove_item(dish_id: str, db: AsyncSession = Depends(get_db)):
    return await services.remove_item(db, dish_id)


@router.delete("", response_model=CartResponse)
async def clear_cart(db: AsyncSession = Depends(get_db)):
    return await services.clear_cart(db)