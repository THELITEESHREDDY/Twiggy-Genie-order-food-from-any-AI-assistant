from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import Chat, ChatMessage, MessageRole
from .schemas import (
    ChatCreate, MessageContent, TextBlock
)


async def create_chat(db: AsyncSession, user_id: str,
                      payload: ChatCreate):
    chat = Chat(user_id=user_id, title=payload.title)
    db.add(chat)
    await db.commit()
    await db.refresh(chat)
    return chat


async def get_chat(db: AsyncSession, user_id: str,
                   chat_id: str):
    chat = await db.scalar(
        select(Chat).where(
            Chat.id == chat_id,
            Chat.user_id == user_id
        )
    )
    if chat is None:
        raise HTTPException(404, "Chat not found")
    return chat


async def get_chats(db: AsyncSession, user_id: str):
    result = await db.scalars(
        select(Chat)
        .where(Chat.user_id == user_id)
        .order_by(Chat.updated_at.desc())
    )
    return result.all()


async def get_messages(db: AsyncSession, user_id: str,
                       chat_id: str):
    await get_chat(db, user_id, chat_id)

    result = await db.scalars(
        select(ChatMessage)
        .where(ChatMessage.chat_id == chat_id)
        .order_by(ChatMessage.created_at, ChatMessage.id)
    )
    return result.all()


async def save_message(db: AsyncSession, user_id: str,
                       chat_id: str, role: MessageRole,
                       content: MessageContent):
    chat = await get_chat(db, user_id, chat_id)

    message = ChatMessage(
        chat_id=chat.id,
        role=role,
        content=content.model_dump(mode="json")
    )
    chat.updated_at = datetime.now(timezone.utc)
    db.add(message)
    await db.commit()
    await db.refresh(message)
    return message


async def add_user_message(db: AsyncSession, user_id: str,
                           chat_id: str, text: str, role:MessageRole):
    content = MessageContent(
        blocks=[TextBlock(text=text)]
    )
    return await save_message(
        db, user_id, chat_id, role, content
    )