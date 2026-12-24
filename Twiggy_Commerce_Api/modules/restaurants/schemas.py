from datetime import time

from pydantic import BaseModel, ConfigDict, Field

from ..dishes.schemas import DishResponse


class RestaurantSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    city: str
    cuisine: str
    description: str
    lat: float
    lng: float
    distance_km: float | None = None
    rating: float
    price_band: str
    open_time: time
    close_time: time
    is_open: bool


class RestaurantDetailResponse(RestaurantSummaryResponse):
    dishes: list[DishResponse] = Field(default_factory=list)