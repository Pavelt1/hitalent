import os
from dotenv import load_dotenv

from sqlalchemy import MetaData
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

load_dotenv()
POSTGRES_USER = os.getenv('POSTGRES_USER',"postgres")
POSTGRES_PASSWORD = os.getenv('POSTGRES_PASSWORD',"0596")
POSTGRES_DB = os.getenv('POSTGRES_DB',"postgres")
POSTGRES_PORT = os.getenv("POSTGRES_PORT","5432")
POSTGRES_HOST = os.getenv('POSTGRES_HOST', 'localhost')

DNS = f"postgresql+asyncpg://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
engine = create_async_engine(DNS) 

Base = declarative_base(metadata=MetaData())

async_session_maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
