from fastapi import HTTPException
from sqlalchemy import select,delete
from sqlalchemy.ext.asyncio import AsyncSession
from decimal import Decimal
from datetime import datetime, timedelta, timezone


from .models import Order, OrderItem, OrderStatus
from .schemas import OrderResponse, OrderItemResponse
from modules.carts.services import ensure_cart
from modules.carts.models import Cart, CartItem
from modules.dishes.models import Dish
from modules.restaurants.models import Restaurant

NEXT_STATUS = {
    OrderStatus.PLACED: OrderStatus.ACCEPTED,
    OrderStatus.ACCEPTED: OrderStatus.PREPARING,
    OrderStatus.PREPARING: OrderStatus.OUT_FOR_DELIVERY,
    OrderStatus.OUT_FOR_DELIVERY: OrderStatus.DELIVERED,
}



def transition_delay_seconds(order: Order, status: OrderStatus) -> int | None:
    if status == OrderStatus.ACCEPTED:
        return 15
    if status == OrderStatus.PREPARING:
        return order.prep_minutes * 60
    if status == OrderStatus.OUT_FOR_DELIVERY:
        return 30
    return None


async def get_order(db: AsyncSession, order_id: str,user_id:str) -> OrderResponse:
    order = await db.scalar(
        select(Order).where(
            Order.id == order_id,
            Order.user_id == user_id
        )
    )

    if order is None:
        raise HTTPException(404, "Order not found")

    items = (await db.scalars(
        select(OrderItem).where(OrderItem.order_id == order.id)
    )).all()

    return OrderResponse(
        id=order.id,
        user_id=order.user_id,
        status=order.status,
        total_amount=order.total_amount,
        created_at=order.created_at,
        prep_minutes=order.prep_minutes,
        next_transition_at=order.next_transition_at,
        order_items=[
            OrderItemResponse.model_validate(item)
            for item in items
        ]
    )





async def get_orders(db: AsyncSession,user_id) -> list[OrderResponse]:
    order_ids = (await db.scalars(
        select(Order.id)
        .where(Order.user_id == user_id)
        .order_by(Order.created_at.desc())
    )).all()

    return [
        await get_order(db, order_id,user_id)
        for order_id in order_ids
    ]




async def cancel_order(db: AsyncSession, order_id: str,user_id:str) -> OrderResponse:
    order = await db.scalar(
        select(Order).where(
            Order.id == order_id,
            Order.user_id == user_id
        )
    )

    if order is None:
        raise HTTPException(404, "Order not found")

    if order.status != OrderStatus.PLACED:
        raise HTTPException(400, "Only placed orders can be cancelled")

    order.status = OrderStatus.CANCELLED
    await db.commit()

    return await get_order(db, order_id,user_id)




async def place_order(db: AsyncSession,user_id:str) -> OrderResponse:
    cart = await ensure_cart(db,user_id=user_id)

    rows = (await db.execute(
        select(CartItem, Dish, Restaurant)
        .join(Dish, CartItem.dish_id == Dish.id)
        .join(Restaurant, Dish.restaurant_id == Restaurant.id)
        .join(Cart,CartItem.cart_id == Cart.id)
        .where(
            Cart.id == cart.id,
            Cart.user_id == user_id
        )
    )).all()

    if not rows:
        raise HTTPException(400, "Cart is empty")

    closed_names = sorted({
        restaurant.name
        for _, _, restaurant in rows
        if not restaurant.is_open
    })

    if closed_names:
        raise HTTPException(
            status_code=400,
            detail=f"Closed restaurants: {', '.join(closed_names)}"
        )
    order = Order(
        user_id=cart.user_id,
        status=OrderStatus.PLACED,
        total_amount=Decimal("0"),
        prep_minutes=0,
    )
    db.add(order)
    await db.flush()

    total = Decimal("0")
    prep_minutes,extra_portions = 0,0
    next_transition_at = datetime.now(timezone.utc) + timedelta(seconds=10)

    for cart_item, dish, _ in rows:
        price = Decimal(str(dish.price))
        item_total = price * cart_item.quantity
        total += item_total

        db.add(OrderItem(
            order_id=order.id,
            dish_id=dish.id,
            dish_name=dish.name,
            restaurant_id=dish.restaurant_id,
            quantity=cart_item.quantity,
            price=price,
            item_total=item_total
        ))
        prep_minutes = max(dish.prep_minutes,prep_minutes)
        extra_portions += cart_item.quantity

    prep_minutes += extra_portions*2
    order.total_amount = total
    order.prep_minutes = prep_minutes
    order.next_transition_at = next_transition_at

    await db.execute(
        delete(CartItem).where(CartItem.cart_id == cart.id)
    )
    cart.updated_at = datetime.now(timezone.utc)

    await db.commit()
    return await get_order(db, order.id, user_id)


async def advance_order(db: AsyncSession, order_id: str,user_id:str):
    order = await db.scalar(
        select(Order).where(
            Order.id == order_id,
            Order.user_id == user_id,
        )
    )

    if order is None:
        raise HTTPException(404, "Order not found")

    next_status = NEXT_STATUS.get(order.status)

    if next_status is None:
        raise HTTPException(400, "Order cannot be advanced")

    order.status = next_status

    delay = transition_delay_seconds(order, next_status)

    order.next_transition_at = (
        datetime.now(timezone.utc) + timedelta(seconds=delay)
        if delay is not None else None
    )


    order.next_transition_at = (
        datetime.now(timezone.utc) + timedelta(seconds=delay)
        if delay is not None else None
    )

    await db.commit()
    return await get_order(db, order_id,user_id)