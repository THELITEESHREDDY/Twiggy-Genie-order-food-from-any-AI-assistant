from datetime import datetime
from typing import Annotated, Literal
from pydantic import BaseModel, Field

from .models import MessageRole
from modules.restaurants.schemas import RestaurantSummaryResponse
from modules.dishes.schemas import DishResponse


class TextBlock(BaseModel):
    type: Literal["text"] = "text"
    text: str


class RestaurantListBlock(BaseModel):
    type: Literal["restaurant_list"] = "restaurant_list"
    restaurants: list[RestaurantSummaryResponse]


class RestaurantBlock(BaseModel):
    type: Literal["restaurant"] = "restaurant"
    restaurant: RestaurantSummaryResponse


class DishListBlock(BaseModel):
    type: Literal["dish_list"] = "dish_list"
    dishes: list[DishResponse]


class DishBlock(BaseModel):
    type: Literal["dish"] = "dish"
    dish: DishResponse


class CartBlock(BaseModel):
    type: Literal["cart"] = "cart"
    cart: dict


class OrderStatusBlock(BaseModel):
    type: Literal["order_status"] = "order_status"
    order: dict


MessageBlock = Annotated[
    TextBlock | RestaurantListBlock | RestaurantBlock
    | DishListBlock | DishBlock | CartBlock | OrderStatusBlock,
    Field(discriminator="type")
]


class MessageContent(BaseModel):
    version: int = 1
    blocks: list[MessageBlock] = Field(min_length=1)


class ChatCreate(BaseModel):
    title: str | None = Field(default=None, max_length=200)


class MessageCreate(BaseModel):
    text: str = Field(min_length=1)
    role: MessageRole = MessageRole.USER


class MessageResponse(BaseModel):
    id: str
    chat_id: str
    role: MessageRole
    content: MessageContent
    created_at: datetime


class ChatResponse(BaseModel):
    id: str
    title: str | None
    created_at: datetime
    updated_at: datetime