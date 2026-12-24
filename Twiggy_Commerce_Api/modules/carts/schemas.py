from datetime import datetime
from pydantic import BaseModel, Field


class AddCartItem(BaseModel):
    dish_id: str
    quantity: int = Field(ge=1)


class UpdateCartItem(BaseModel):
    quantity: int = Field(ge=1)


class CartItemResponse(BaseModel):
    id: str
    dish_id: str
    dish_name: str
    restaurant_id: str
    price: float
    quantity: int
    item_total: float


class CartResponse(BaseModel):
    id: str
    user_id: str
    updated_at: datetime
    total_amount: float
    cart_items: list[CartItemResponse] = Field(default_factory=list)
    estimated_eta_minutes: int | None = None