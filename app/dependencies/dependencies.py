from typing import AsyncGenerator
from app.database.models import async_session_maker

async def get_db() -> AsyncGenerator:
    async with async_session_maker() as session:
        try:
            yield session
        finally:
            await session.close()