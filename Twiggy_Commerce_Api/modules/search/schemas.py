from pydantic import BaseModel
from pydantic import BaseModel, Field

from ..restaurants.schemas import RestaurantSummaryResponse
from ..dishes.schemas import DishResponse


class SearchResponse(BaseModel):
    restaurants: list[RestaurantSummaryResponse] = Field(
        default_factory=list
    )
    dishes: list[DishResponse] = Field(default_factory=list)

class SearchFilters(BaseModel):
    q: str | None = None
    city: str | None = None
    near_me: bool = False
    lat: float | None = None
    lon: float | None = None