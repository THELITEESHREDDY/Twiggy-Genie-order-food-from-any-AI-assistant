# modules/dishes/models.py
from enum import Enum

from sqlalchemy import (
    String, Float, Integer, Boolean, ForeignKey,
    JSON, Enum as SAEnum,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db.base import Base


class VegType(str, Enum):
    VEG = "VEG"
    NON_VEG = "NON-VEG"


class Dish(Base):
    __tablename__ = "dishes"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    restaurant_id: Mapped[str] = mapped_column(
        ForeignKey("restaurants.id"), index=True
    )
    name: Mapped[str] = mapped_column(String(150))
    veg_type: Mapped[VegType] = mapped_column(
        SAEnum(
            VegType,
            values_callable=lambda e: [v.value for v in e],
        )
    )
    jain_friendly: Mapped[bool] = mapped_column(Boolean)
    spice_level: Mapped[int] = mapped_column(Integer)
    allergens: Mapped[list[str]] = mapped_column(JSON, default=list)
    price: Mapped[float] = mapped_column(Float)
    prep_minutes: Mapped[int] = mapped_column(Integer)
    rating: Mapped[float] = mapped_column(Float)

    restaurant = relationship("Restaurant", back_populates="dishes")