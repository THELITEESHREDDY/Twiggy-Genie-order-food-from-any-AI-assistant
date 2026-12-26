from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from .models import VegType

class AuthResponse(BaseModel):
    user: UserResponse
    access_token: str
    token_type: str = "bearer"

class JWTToken(BaseModel):
    access_token : str
    token_type : str

class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    mobile_no: str = Field(pattern=r"^\d{10}$")
    veg_type: VegType
    allergens: list[str] = Field(default_factory=list)
    default_order_budget: Decimal = Field(ge=0)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserProfileUpdate(BaseModel):
    mobile_no: str | None = Field(
        default=None, pattern=r"^\d{10}$"
    )
    veg_type: VegType | None = None
    allergens: list[str] | None = None
    default_order_budget: Decimal | None = Field(default=None, ge=0)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    email: EmailStr
    mobile_no: str
    veg_type: VegType
    allergens: list[str]
    default_order_budget: Decimal