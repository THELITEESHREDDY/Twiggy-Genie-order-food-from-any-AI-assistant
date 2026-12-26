from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from Twiggy_Commerce_Api.modules.users.models import User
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
async def list_orders(db: AsyncSession = Depends(get_db),current_user: User = Depends(get_current_active_user),):
    return await get_orders(db,current_user.id)


@router.get("/{order_id}", response_model=OrderResponse)
async def retrieve_order(order_id: str, db: AsyncSession = Depends(get_db),current_user: User = Depends(get_current_active_user)):
    return await get_order(db, order_id,current_user.id)


@router.post("", response_model=OrderResponse, status_code=201)
async def create_order(db: AsyncSession = Depends(get_db),current_user: User = Depends(get_current_active_user),):
    return await place_order(db,current_user.id)


@router.patch("/{order_id}/cancel", response_model=OrderResponse)
async def cancel(order_id: str, db: AsyncSession = Depends(get_db),current_user: User = Depends(get_current_active_user)):
    return await cancel_order(db, order_id,current_user.id)


#testing purpose only
@router.patch("/{order_id}/advance", response_model=OrderResponse)
async def advance(
    order_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return await advance_order(db, order_id,current_user.id)