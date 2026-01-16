import uvicorn
from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.middleware.log_middleware import LoggingMiddleware
from app.routers.chats import router
from app.logs.log_config import logger
from app.database.models import init_models

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        logger.info("Запуск")
        await init_models()
        logger.info("Подключение к Базе данных")
        yield
    finally:
        logger.info("Выключение")

app = FastAPI(lifespan=lifespan,
              title="Chat API",
              version="1.0.0",
              description="Простое API для чатов")

app.add_middleware(LoggingMiddleware)
app.include_router(router)

@app.get("/")
async def root():
    return {"message": "Оно работает!"}


if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, log_level="info", reload=True)