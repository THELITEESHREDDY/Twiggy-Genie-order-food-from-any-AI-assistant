from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from .models import OrderStatus


class OrderItemResponse(BaseModel):
    id: str
    dish_id: str
    dish_name: str
    restaurant_id: str
    price: float
    quantity: int
    item_total: float

    model_config = ConfigDict(from_attributes=True)


class OrderResponse(BaseModel):
    id: str
    user_id: str
    status: OrderStatus
    total_amount: float
    created_at: datetime
    order_items: list[OrderItemResponse] = Field(default_factory=list)
    prep_minutes: int
    next_transition_at: datetime | None = None
    model_config = ConfigDict(from_attributes=True)