
import pytest
from fastapi import HTTPException
from sqlalchemy import func, select

from modules.carts import services as cart_services
from modules.orders import services as orders
from modules.orders.models import Order, OrderStatus


@pytest.mark.asyncio
async def test_place_order(db):
    await cart_services.add_item(db, "d1", 2, "u1")

    order = await orders.place_order(db, "u1")

    assert order.status == OrderStatus.PLACED
    assert order.total_amount == 130.0
    assert len(order.order_items) == 1
    assert order.order_items[0].quantity == 2
    assert order.prep_minutes == 19
    assert (await cart_services.get_cart(db, "u1")).cart_items == []


@pytest.mark.asyncio
async def test_empty_cart(db):
    with pytest.raises(HTTPException) as exc:
        await orders.place_order(db, "u1")

    assert exc.value.status_code == 400
    assert await db.scalar(select(func.count()).select_from(Order)) == 0


@pytest.mark.asyncio
async def test_closed_restaurant_keeps_cart(db):
    await cart_services.add_item(db, "d1", 1, "u1")
    await cart_services.add_item(db, "d2", 2, "u1")

    with pytest.raises(HTTPException) as exc:
        await orders.place_order(db, "u1")

    assert exc.value.status_code == 400
    assert "Restaurant 2" in exc.value.detail

    cart = await cart_services.get_cart(db, "u1")
    assert len(cart.cart_items) == 2
    assert cart.total_amount == 195.0
    assert await db.scalar(select(func.count()).select_from(Order)) == 0


@pytest.mark.asyncio
async def test_place_order_isolation(db):
    await cart_services.add_item(db, "d1", 2, "u1")
    await cart_services.add_item(db, "d1", 3, "u2")

    await orders.place_order(db, "u1")

    other_cart = await cart_services.get_cart(db, "u2")
    assert other_cart.total_amount == 195.0
    assert other_cart.cart_items[0].quantity == 3


@pytest.mark.asyncio
async def test_cannot_access_another_users_order(db):
    await cart_services.add_item(db, "d1", 1, "u1")
    order = await orders.place_order(db, "u1")

    for action in (
        orders.get_order,
        orders.cancel_order,
        orders.advance_order,
    ):
        with pytest.raises(HTTPException) as exc:
            await action(db, order.id, "u2")
        assert exc.value.status_code == 404


@pytest.mark.asyncio
async def test_cancel_placed_order(db):
    await cart_services.add_item(db, "d1", 1, "u1")
    order = await orders.place_order(db, "u1")

    cancelled = await orders.cancel_order(db, order.id, "u1")

    assert cancelled.status == OrderStatus.CANCELLED


@pytest.mark.asyncio
async def test_cannot_cancel_accepted_order(db):
    await cart_services.add_item(db, "d1", 1, "u1")
    order = await orders.place_order(db, "u1")
    await orders.advance_order(db, order.id, "u1")

    with pytest.raises(HTTPException) as exc:
        await orders.cancel_order(db, order.id, "u1")

    assert exc.value.status_code == 400


@pytest.mark.asyncio
async def test_cannot_advance_delivered_order(db):
    await cart_services.add_item(db, "d1", 1, "u1")
    order = await orders.place_order(db, "u1")

    for _ in range(4):
        result = await orders.advance_order(db, order.id, "u1")

    assert result.status == OrderStatus.DELIVERED

    with pytest.raises(HTTPException) as exc:
        await orders.advance_order(db, order.id, "u1")

    assert exc.value.status_code == 400