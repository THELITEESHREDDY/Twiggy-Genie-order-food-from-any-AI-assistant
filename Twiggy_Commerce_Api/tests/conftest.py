from datetime import time

import pytest_asyncio
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from db.base import Base
from modules.restaurants.models import Restaurant, PriceBand
from modules.dishes.models import Dish, VegType
import pytest

@pytest.fixture
def user_id():
    return "u1"  # Use the ID of your seeded test user.

@pytest.fixture
def dish_id():
    return "d1"

@pytest_asyncio.fixture
async def db():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    factory = async_sessionmaker(engine, expire_on_commit=False)

    async with factory() as session:
        for i, is_open in [(1, True), (2, False)]:
            session.add(Restaurant(
                id=f"r{i}",
                name=f"Restaurant {i}",
                city="Ludhiana",
                cuisine="Indian",
                description="Test restaurant",
                lat=30.9,
                lng=75.8,
                rating=4.5,
                open_time=time(9, 0),
                close_time=time(22, 0),
                is_open=is_open,
                price_band=PriceBand.LOW,
            ))
            session.add(Dish(
                id=f"d{i}",
                restaurant_id=f"r{i}",
                name=f"Dish {i}",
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