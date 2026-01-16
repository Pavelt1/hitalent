from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.dependencies.dependencies import get_db
from app.database.crud import create_chat, get_chat_with_messages, get_all_chats, delete_chat, create_message
from app.schems.schema import ChatCreate, ChatResponse, ChatWithMessages, MessageCreate, MessageResponse

router = APIRouter(prefix="/chats", tags=["chats"])


@router.post("/", response_model=ChatResponse, status_code=status.HTTP_201_CREATED)
async def create_new_chat(
    chat_data: ChatCreate,
    db: AsyncSession = Depends(get_db)):
    """Создать новый чат"""

    title = chat_data.title.strip()
    
    if not title:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Title cannot be empty or just spaces")
    
    if len(title) > 200:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Title too long (max 200 characters)")
    
    chat = await create_chat(db, title)
    
    return ChatResponse(
        id=chat.id,
        title=chat.title,
        created_at=chat.created_at)


@router.post("/{chat_id}/messages/", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
async def create_new_message(
    chat_id: int,
    message_data: MessageCreate,
    db: AsyncSession = Depends(get_db)):
    """Создать сообщение в чате"""

    text = message_data.text.strip()
    
    if not text:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message text cannot be empty or just spaces")
    
    if len(text) > 5000:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message text too long (max 5000 characters)")
    
    message = await create_message(db, chat_id, text)
    
    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Chat with id {chat_id} not found")
    
    return MessageResponse(
        id=message.id,
        chat_id=message.chat_id,
        text=message.text,
        created_at=message.created_at)


@router.get("/{chat_id}", response_model=ChatWithMessages)
async def get_chat_with_last_messages(
    chat_id: int,
    limit: int = Query(default=20, ge=1, le=100, description="Количество сообщений"),
    db: AsyncSession = Depends(get_db)):
    """Получить чат с последними сообщениями"""
    
    chat = await get_chat_with_messages(db, chat_id, limit)
    
    if not chat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Chat with id {chat_id} not found")
    
    return ChatWithMessages(
        id=chat.id,
        title=chat.title,
        created_at=chat.created_at,
        messages=[
            MessageResponse(
                id=msg.id,
                chat_id=msg.chat_id,
                text=msg.text,
                created_at=msg.created_at
            )
            for msg in chat.messages
        ]
    )


@router.delete("/{chat_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_chat_by_id(
    chat_id: int,
    db: AsyncSession = Depends(get_db)):
    """Удалить чат со всеми сообщениями"""

    deleted = await delete_chat(db, chat_id)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Chat with id {chat_id} not found")
    
    return None 


@router.get("/", response_model=List[ChatResponse])
async def get_all_chats_list(
    skip: int = Query(default=0, ge=0, description="Пропустить первых N чатов"),
    limit: int = Query(default=100, ge=1, le=1000, description="Лимит чатов"),
    db: AsyncSession = Depends(get_db)):
    """Получить список всех чатов"""

    chats = await get_all_chats(db, skip, limit)
    
    return [ChatResponse(
            id=chat.id,
            title=chat.title,
            created_at=chat.created_at
        )
        for chat in chats]