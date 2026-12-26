import pytest
import pytest_asyncio
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
)

from db.base import Base
from modules.carts import services
from modules.dishes.models import Dish, VegType
from modules.restaurants.models import Restaurant  # Register FK table


@pytest_asyncio.fixture
async def db():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(
        engine, expire_on_commit=False
    )

    async with session_factory() as session:
        session.add(Dish(
            id="dish-1",
            restaurant_id="restaurant-1",
            name="Dal",
            veg_type=VegType.VEG,
            jain_friendly=True,
            spice_level=2,
            allergens=[],
            price=65.0,
            prep_minutes=15,
            rating=4.5,
        ))
        await session.commit()
        yield session

    await engine.dispose()


@pytest.mark.asyncio
async def test_empty_cart(db):
    cart = await services.get_cart(db, "user-1")

    assert cart.user_id == "user-1"
    assert cart.cart_items == []
    assert cart.total_amount == 0


@pytest.mark.asyncio
async def test_add_same_dish_twice(db):
    await services.add_item(db, "dish-1", 2, "user-1")
    cart = await services.add_item(db, "dish-1", 1, "user-1")

    assert len(cart.cart_items) == 1
    assert cart.cart_items[0].quantity == 3
    assert cart.total_amount == 195.0


@pytest.mark.asyncio
async def test_update_quantity(db):
    await services.add_item(db, "dish-1", 2, "user-1")
    cart = await services.update_item(db, "dish-1", 4, "user-1")

    assert cart.cart_items[0].quantity == 4
    assert cart.total_amount == 260.0


@pytest.mark.asyncio
async def test_remove_item(db):
    await services.add_item(db, "dish-1", 2, "user-1")
    cart = await services.remove_item(db, "dish-1", "user-1")

    assert cart.cart_items == []
    assert cart.total_amount == 0


@pytest.mark.asyncio
async def test_unknown_dish(db):
    with pytest.raises(HTTPException) as exc:
        await services.add_item(db, "unknown", 1, "user-1")

    assert exc.value.status_code == 404


@pytest.mark.asyncio
async def test_missing_cart_item(db):
    with pytest.raises(HTTPException) as exc:
        await services.remove_item(db, "dish-1", "user-1")

    assert exc.value.status_code == 404


@pytest.mark.asyncio
async def test_clear_cart_isolation(db):
    await services.add_item(db, "dish-1", 2, "user-1")
    await services.add_item(db, "dish-1", 3, "user-2")

    cleared = await services.clear_cart(db, "user-1")
    other = await services.get_cart(db, "user-2")

    assert cleared.cart_items == []
    assert cleared.total_amount == 0
    assert other.user_id == "user-2"
    assert other.cart_items[0].quantity == 3
    assert other.total_amount == 195.0


@pytest.mark.asyncio
async def test_update_missing_cart_item(db):
    with pytest.raises(HTTPException) as exc:
        await services.update_item(db, "dish-1", 2, "user-1")

    assert exc.value.status_code == 404