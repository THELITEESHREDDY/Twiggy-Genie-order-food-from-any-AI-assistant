from decimal import Decimal
from datetime import datetime, timezone
from fastapi import HTTPException
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import Cart, CartItem
from .schemas import CartResponse, CartItemResponse
from ..dishes.models import Dish
from ..dishes.schemas import DishResponse



async def ensure_cart(db: AsyncSession,user_id:str) -> Cart:
    cart = await db.scalar(
        select(Cart).where(Cart.user_id == user_id)
    )
    if cart is None:
        cart = Cart(user_id=user_id)
        db.add(cart)
        await db.flush()
    return cart


async def get_cart(db: AsyncSession,user_id:str) -> CartResponse:
    cart = await ensure_cart(db,user_id)
    rows = (await db.execute(
        select(CartItem, Dish)
        .join(Dish, CartItem.dish_id == Dish.id)
        .where(CartItem.cart_id == cart.id)
        .order_by(Dish.name, Dish.id)
    )).all()

    items = []
    total = Decimal("0")

    for item, dish in rows:
        subtotal = Decimal(str(dish.price)) * item.quantity
        total += subtotal

        items.append(CartItemResponse(
            id=item.id,
            dish_id=dish.id,
            dish_name=dish.name,
            restaurant_id=dish.restaurant_id,
            price=dish.price,
            quantity=item.quantity,
            item_total=float(subtotal),
        ))

    return CartResponse(
        id=cart.id,
        user_id=cart.user_id,
        updated_at=cart.updated_at,
        total_amount=float(total),
        cart_items=items,
        estimated_eta_minutes=None,
    )

async def add_item(db: AsyncSession, dish_id: str, quantity: int,user_id:str):
    if await db.get(Dish, dish_id) is None:
        raise HTTPException(404, "Dish not found")

    cart = await ensure_cart(db,user_id)
    item = await db.scalar(
        select(CartItem).where(
            CartItem.cart_id == cart.id,
            CartItem.dish_id == dish_id,
        )
    )
    
    if item is None:
        db.add(CartItem(
            cart_id=cart.id, dish_id=dish_id, quantity=quantity
        ))
    else:
        item.quantity += quantity

    await db.commit()
    return await get_cart(db, user_id)


async def update_item(
    db: AsyncSession, dish_id: str, quantity: int,user_id:str
):
    cart = await ensure_cart(db,user_id)

    result = await db.execute(
        select(CartItem).where(
            CartItem.cart_id == cart.id,
            CartItem.dish_id == dish_id
        )
    )
    item = result.scalar_one_or_none()

    if item is None:
        raise HTTPException(404, "Cart item not found")

    item.quantity = quantity
    cart.updated_at = datetime.now(timezone.utc)

    await db.commit()
    return await get_cart(db, user_id)


async def remove_item(db: AsyncSession, dish_id: str,user_id:str):
    cart = await ensure_cart(db,user_id)

    result = await db.execute(
        select(CartItem).where(
            CartItem.cart_id == cart.id,
            CartItem.dish_id == dish_id
        )
    )
    item = result.scalar_one_or_none()

    if item is None:
        raise HTTPException(404, "Cart item not found")

    await db.delete(item)
    cart.updated_at = datetime.now(timezone.utc)

    await db.commit()
    return await get_cart(db, user_id)


async def clear_cart(db: AsyncSession,user_id:str):
    cart = await ensure_cart(db,user_id)

    await db.execute(
        delete(CartItem).where(
            CartItem.cart_id == cart.id
        )
    )

    cart.updated_at = datetime.now(timezone.utc)

    await db.commit()
    return await get_cart(db, user_id)