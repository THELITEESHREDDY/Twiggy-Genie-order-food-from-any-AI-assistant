from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from modules.carts import router as cart_router
from modules.users.services import get_current_active_user
from db.session import get_db


@pytest.fixture
def cart_data():
    return {
        "id": "cart-1",
        "user_id": "user-1",
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "total_amount": 130.0,
        "cart_items": [
            {
                "id": "item-1",
                "dish_id": "dish-1",
                "dish_name": "Dal",
                "restaurant_id": "restaurant-1",
                "price": 65.0,
                "quantity": 2,
                "item_total": 130.0,
            }
        ],
        "estimated_eta_minutes": None,
    }


@pytest.fixture
def client():
    app = FastAPI()
    app.include_router(cart_router.router)

    async def override_db():
        yield SimpleNamespace(commit=AsyncMock())

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_current_active_user] = (
        lambda: SimpleNamespace(id="user-1")
    )

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()


def test_get_cart(client, cart_data, monkeypatch):
    service = AsyncMock(return_value=cart_data)
    monkeypatch.setattr(cart_router.services, "get_cart", service)

    response = client.get("/api/cart")

    assert response.status_code == 200
    assert response.json()["total_amount"] == 130.0
    assert service.await_args.args[1] == "user-1"


def test_add_item(client, cart_data, monkeypatch):
    service = AsyncMock(return_value=cart_data)
    monkeypatch.setattr(cart_router.services, "add_item", service)

    response = client.post(
        "/api/cart/items",
        json={"dish_id": "dish-1", "quantity": 2},
    )

    assert response.status_code == 200
    assert response.json()["cart_items"][0]["quantity"] == 2
    assert service.await_args.args[1:] == ("dish-1", 2, "user-1")


@pytest.mark.parametrize("quantity", [0, -1])
def test_add_invalid_quantity(client, quantity):
    response = client.post(
        "/api/cart/items",
        json={"dish_id": "dish-1", "quantity": quantity},
    )

    assert response.status_code == 422


def test_add_unknown_dish(client, monkeypatch):
    service = AsyncMock(
        side_effect=HTTPException(404, "Dish not found")
    )
    monkeypatch.setattr(cart_router.services, "add_item", service)

    response = client.post(
        "/api/cart/items",
        json={"dish_id": "unknown", "quantity": 1},
    )

    assert response.status_code == 404


def test_update_item(client, cart_data, monkeypatch):
    service = AsyncMock(return_value=cart_data)
    monkeypatch.setattr(cart_router.services, "update_item", service)

    response = client.patch(
        "/api/cart/items/dish-1",
        json={"quantity": 2},
    )

    assert response.status_code == 200
    assert service.await_args.args[1:] == ("dish-1", 2, "user-1")


def test_update_invalid_quantity(client):
    response = client.patch(
        "/api/cart/items/dish-1",
        json={"quantity": 0},
    )

    assert response.status_code == 422


def test_remove_item(client, cart_data, monkeypatch):
    cart_data.update(cart_items=[], total_amount=0)
    service = AsyncMock(return_value=cart_data)
    monkeypatch.setattr(cart_router.services, "remove_item", service)

    response = client.delete("/api/cart/items/dish-1")

    assert response.status_code == 200
    assert response.json()["cart_items"] == []
    assert service.await_args.args[1:] == ("dish-1", "user-1")


def test_clear_cart(client, cart_data, monkeypatch):
    cart_data.update(cart_items=[], total_amount=0)
    service = AsyncMock(return_value=cart_data)
    monkeypatch.setattr(cart_router.services, "clear_cart", service)

    response = client.delete("/api/cart")

    assert response.status_code == 200
    assert response.json()["total_amount"] == 0
    assert service.await_args.args[1] == "user-1"


@pytest.mark.parametrize(
    "params",
    [{"lat": 30.0}, {"lon": 75.0}, {"lat": 91, "lon": 75}],
)
def test_invalid_coordinates(client, params):
    response = client.get("/api/cart", params=params)
    assert response.status_code == 422