from types import SimpleNamespace

import pytest_asyncio
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from db.session import get_db
from modules.users.services import get_current_active_user
from modules.orders.router import router
import pytest

from modules.carts.services import add_item

@pytest_asyncio.fixture
async def client(db, user_id):
    app = FastAPI()
    app.include_router(router)

    async def override_db():
        yield db

    async def override_user():
        return SimpleNamespace(id=user_id)

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_current_active_user] = override_user

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        yield client

    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_create_order(client, db_session, user_id, dish_id):
    await add_item(db_session, user_id, dish_id, 2)

    response = await client.post("/api/orders")

    assert response.status_code == 201
    data = response.json()
    assert data["id"]
    assert data["status"] == "Placed"



@pytest.mark.asyncio
async def test_list_orders(client):
    response = await client.get("/api/orders")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_create_order(client, db, user_id, dish_id):
    await add_item(db, dish_id=dish_id, quantity=2, user_id=user_id)

    response = await client.post("/api/orders")

    assert response.status_code == 201
    assert response.json()["id"]