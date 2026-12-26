from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from db.session import get_db
from modules.users.models import User
from modules.users.services import get_current_active_user
from . import services
from .schemas import (
    ChatCreate, ChatResponse,
    MessageCreate, MessageResponse
)

router = APIRouter(prefix="/api/chats", tags=["Chats"])


@router.post("", response_model=ChatResponse)
async def create_chat(
    payload: ChatCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return await services.create_chat(db, current_user.id, payload)


@router.get("", response_model=list[ChatResponse])
async def list_chats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return await services.get_chats(db, current_user.id)


@router.get("/{chat_id}", response_model=ChatResponse)
async def get_chat(
    chat_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return await services.get_chat(db, current_user.id, chat_id)


@router.get("/{chat_id}/messages",
            response_model=list[MessageResponse])
async def list_messages(
    chat_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return await services.get_messages(db, current_user.id, chat_id)


@router.post("/{chat_id}/messages",
             response_model=MessageResponse)
async def add_message(
    chat_id: str,
    payload: MessageCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return await services.add_user_message(
        db, current_user.id, chat_id, payload.text,payload.role
    )