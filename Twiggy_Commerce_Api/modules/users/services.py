from datetime import UTC, datetime, timedelta

from fastapi import Depends, HTTPException,status
from pwdlib import PasswordHash
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated
from fastapi.security import OAuth2PasswordBearer
import jwt


from db.session import get_db
from config.settings import settings
from .models import User
from .schemas import AuthResponse, UserLogin, UserProfileUpdate, UserRegister, UserResponse





password_hash = PasswordHash.recommended()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/users/login")





def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)


def get_password_hash(password):
    return password_hash.hash(password)





def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt





async def authenticate_user(db:AsyncSession, email: str, password: str):
    user = await db.scalar(
        select(User).where(User.email == email)
    )
    if not user:
        verify_password(password, settings.DUMMY_HASH)
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user






def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt





async def get_current_user(db:Annotated[AsyncSession, Depends(get_db)],token: Annotated[str, Depends(oauth2_scheme)]):

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        email = payload.get("sub")
        if email is None:
            raise credentials_exception

    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.InvalidTokenError:
        raise credentials_exception
    
    user = await db.scalar(
        select(User)
        .where(User.email==email)
    )
    
    if user is None:
        raise credentials_exception
    return user





async def get_current_active_user(
    db:Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    if current_user.disabled:
        raise HTTPException(status_code=400, detail="Inactive user")
    return UserResponse.model_validate(current_user)





async def login_user(
    db:AsyncSession,
    payload:UserLogin
) -> AuthResponse:
    
    user = await authenticate_user(db, payload.email, payload.password)

    if not user:
    
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return AuthResponse(user=UserResponse(id=user.id,email=user.email,mobile_no=user.mobile_no,veg_type=user.veg_type,allergens=user.allergens,default_order_budget=user.default_order_budget), access_token=access_token, token_type="bearer")






async def register_user(
    db: AsyncSession, payload: UserRegister
) -> UserResponse:
    existing = await db.scalar(
        select(User).where(
            or_(
                User.email == str(payload.email),
                User.mobile_no == payload.mobile_no,
            )
        )
    )

    if existing:
        raise HTTPException(409, "Email or mobile number already registered")

    user = User(
        email=str(payload.email),
        hashed_password=password_hash.hash(payload.password),
        mobile_no=payload.mobile_no,
        veg_type=payload.veg_type,
        allergens=payload.allergens,
        default_order_budget=payload.default_order_budget,
    )

    db.add(user)
    await db.commit()
    await db.refresh(user)

    return UserResponse.model_validate(user, from_attributes=True)





async def update_profile(
    db: AsyncSession,
    user: User,
    payload: UserProfileUpdate,
) -> UserResponse:
    changes = payload.model_dump(exclude_unset=True)

    if any(value is None for value in changes.values()):
        raise HTTPException(422, "Profile fields cannot be null")

    for field, value in changes.items():
        setattr(user, field, value)

    await db.commit()
    await db.refresh(user)

    return UserResponse.model_validate(user, from_attributes=True)






async def get_user(db: AsyncSession, user_id: str) -> UserResponse:
    user = await db.get(User, user_id)

    if user is None:
        raise HTTPException(404, "User not found")

    return UserResponse.model_validate(user, from_attributes=True)