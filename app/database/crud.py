from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import List, Optional

from .models import Chat, Message


async def create_chat(db: AsyncSession, title: str) -> Chat:
    """Создать новый чат"""

    chat = Chat(title=title)
    db.add(chat)
    await db.commit()
    await db.refresh(chat)
    return chat


async def get_chat(db: AsyncSession, chat_id: int) -> Optional[Chat]:
    """Получить чат по ID"""

    result = await db.execute(
        select(Chat).where(Chat.id == chat_id))
    return result.scalar_one_or_none()


async def get_chat_with_messages(db: AsyncSession, chat_id: int, limit: int = 20):
    """Получить чат с последними сообщениями"""

    result = await db.execute(
        select(Chat)
        .options(selectinload(Chat.messages))
        .where(Chat.id == chat_id)
)
    chat = result.scalar_one_or_none()
    
    if chat and hasattr(chat, 'messages'):
        chat.messages = sorted(chat.messages, key=lambda x: x.created_at, reverse=True)[:limit]
    
    return chat


async def get_all_chats(
    db: AsyncSession, 
    skip: int = 0, 
    limit: int = 100) -> List[Chat]:
    """Получить список всех чатов"""

    result = await db.execute(
        select(Chat)
        .order_by(Chat.created_at.desc())
        .offset(skip)
        .limit(limit))
    return result.scalars().all()


async def delete_chat(db: AsyncSession, chat_id: int) -> bool:
    """Удалить чат по ID"""

    chat = await get_chat(db, chat_id)
    if not chat:
        return False
    
    await db.delete(chat)
    await db.commit()
    return True


async def create_message(
    db: AsyncSession, 
    chat_id: int, 
    text: str) -> Optional[Message]:
    """Создать сообщение в чате"""

    chat = await get_chat(db, chat_id)
    if not chat:
        return None
    
    message = Message(
        chat_id=chat_id,
        text=text)
    
    db.add(message)
    await db.commit()
    await db.refresh(message)
    return message


async def get_messages_by_chat(
    db: AsyncSession, 
    chat_id: int, 
    skip: int = 0, 
    limit: int = 20) -> List[Message]:
    """Получить сообщения чата"""

    result = await db.execute(
        select(Message)
        .where(Message.chat_id == chat_id)
        .order_by(Message.created_at.desc())
        .offset(skip)
        .limit(limit))
    messages = result.scalars().all()
    
    return sorted(messages, key=lambda x: x.created_at)


async def get_message(db: AsyncSession, message_id: int) -> Optional[Message]:
    """Получить сообщение по ID"""

    result = await db.execute(
        select(Message).where(Message.id == message_id))
    return result.scalar_one_or_none()