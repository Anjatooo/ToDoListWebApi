import os
from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL не найден в переменных окружения!")

engine = create_async_engine(DATABASE_URL, echo=False)
session_factory = async_sessionmaker(
    engine, expire_on_commit=False, class_=AsyncSession
)
