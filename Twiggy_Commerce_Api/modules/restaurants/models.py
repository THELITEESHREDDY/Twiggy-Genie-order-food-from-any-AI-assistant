# modules/restaurants/models.py
from datetime import time
from enum import Enum

from sqlalchemy import String, Float, Time, Boolean, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db.base import Base


class PriceBand(str, Enum):
    LOW = "Low"
    MID = "Mid"
    HIGH = "High"


class Restaurant(Base):
    __tablename__ = "restaurants"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String(150))
    city: Mapped[str] = mapped_column(String(100))
    cuisine: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(String(1000))
    lat: Mapped[float] = mapped_column(Float)
    lng: Mapped[float] = mapped_column(Float)
    rating: Mapped[float] = mapped_column(Float)
    open_time: Mapped[time] = mapped_column(Time)
    close_time: Mapped[time] = mapped_column(Time)
    is_open: Mapped[bool] = mapped_column(Boolean)
    price_band: Mapped[PriceBand] = mapped_column(
        SAEnum(
            PriceBand,
            values_callable=lambda e: [v.value for v in e],
        )
    )

    dishes = relationship("Dish", back_populates="restaurant")