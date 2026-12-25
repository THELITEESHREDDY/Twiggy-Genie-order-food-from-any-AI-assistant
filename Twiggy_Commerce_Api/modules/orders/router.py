from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from Twiggy_Commerce_Api.modules.users.services import get_current_active_user
from db.session import get_db
from .schemas import OrderResponse
from .services import (
    advance_order,
    get_orders,
    get_order,
    place_order,
    cancel_order,
)

router = APIRouter(prefix="/api/orders", tags=["Orders"],dependencies=[Depends(get_current_active_user)],)


@router.get("", response_model=list[OrderResponse])
async def list_orders(db: AsyncSession = Depends(get_db)):
    return await get_orders(db)


@router.get("/{order_id}", response_model=OrderResponse)
async def retrieve_order(order_id: str, db: AsyncSession = Depends(get_db)):
    return await get_order(db, order_id)


@router.post("", response_model=OrderResponse, status_code=201)
async def create_order(db: AsyncSession = Depends(get_db)):
    return await place_order(db)


@router.patch("/{order_id}/cancel", response_model=OrderResponse)
async def cancel(order_id: str, db: AsyncSession = Depends(get_db)):
    return await cancel_order(db, order_id)


#testing purpose only
@router.patch("/{order_id}/advance", response_model=OrderResponse)
async def advance(
    order_id: str,
    db: AsyncSession = Depends(get_db),
):
    return await advance_order(db, order_id)