from datetime import datetime
from typing import List

from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import relationship, Mapped, mapped_column
from .engine import engine,async_session_maker,Base


class Chat(Base):
    __tablename__ = "chats"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] =  mapped_column(DateTime,server_default=func.now(),nullable=False)

    messages: Mapped[List["Message"]] = relationship("Message", lazy= "select",back_populates="chat",cascade="all, delete-orphan")

class Message(Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    chat_id: Mapped[int] = mapped_column(ForeignKey("chats.id"))
    text: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] =  mapped_column(DateTime,server_default=func.now(),nullable=False)

    chat: Mapped[Chat] = relationship("Chat",back_populates="messages")


async def async_session():
    async with async_session_maker() as session:
        yield session
 

async def init_models() -> None:
    async with engine.begin() as conn:
        # await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

