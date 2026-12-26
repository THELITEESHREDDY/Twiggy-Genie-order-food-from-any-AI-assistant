from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from db.session import get_db
from .schemas import AuthResponse, UserLogin, UserRegister, UserResponse, UserProfileUpdate
from .services import get_current_active_user, login_user, register_user,get_user, update_profile
from fastapi import HTTPException
from .models import User
from .services import get_current_user


router = APIRouter(prefix="/api/users", tags=["Users"])


@router.post("/register", response_model=UserResponse, status_code=201)
async def register(
    payload: UserRegister,
    db: AsyncSession = Depends(get_db),
):
    return await register_user(db, payload)



@router.post("/login", response_model=AuthResponse)
async def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    payload = UserLogin(email=form_data.username,password=form_data.password)
    return await login_user(db, payload)



@router.get("/me", response_model=UserResponse)
async def retrieve_profile(
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: AsyncSession = Depends(get_db),
):
    return current_user


@router.patch("/{user_id}/profile", response_model=UserResponse)
async def edit_profile(
    user_id: str,
    payload: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if user_id != current_user.id:
        raise HTTPException(403, "Cannot update another profile")

    return await update_profile(db, current_user, payload)