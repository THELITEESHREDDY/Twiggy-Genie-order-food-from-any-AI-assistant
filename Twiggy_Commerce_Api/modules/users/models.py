from uuid import uuid4
from enum import Enum
from decimal import Decimal

from sqlalchemy import String, Numeric, JSON, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column

from db.base import Base


class VegType(str, Enum):
    VEG = "VEG"
    NON_VEG = "NON-VEG"


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(
        String, primary_key=True, default=lambda: str(uuid4())
    )
    email: Mapped[str] = mapped_column(
        String, unique=True, index=True
    )
    hashed_password: Mapped[str] = mapped_column(String)
    mobile_no: Mapped[str] = mapped_column(
        String(10), unique=True
    )
    veg_type: Mapped[VegType] = mapped_column(SAEnum(VegType))
    allergens: Mapped[list[str]] = mapped_column(JSON, default=list)
    default_order_budget: Mapped[Decimal] = mapped_column(
        Numeric(12, 2)
    )
    disabled: Mapped[bool] = mapped_column(default=False)