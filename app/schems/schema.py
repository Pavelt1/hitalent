from datetime import datetime
from pydantic import BaseModel, Field
from typing import List, Optional

class ChatCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)

class ChatResponse(BaseModel):
    id: int
    title: str
    created_at: datetime

class ChatWithMessages(ChatResponse):
    messages: List["MessageResponse"]

class ChatList(BaseModel):
    chats: List[ChatResponse]

class MessageCreate(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000)

class MessageResponse(BaseModel):
    id: int
    chat_id: int
    text: str
    created_at: datetime

ChatWithMessages.update_forward_refs()