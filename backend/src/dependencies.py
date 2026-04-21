from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from src.config import Settings, get_settings
from src.db import async_session_maker
from src.storage import FileStorage


async def get_db_session() -> AsyncGenerator[AsyncSession]:
    async with async_session_maker() as session:
        yield session


def get_storage() -> FileStorage:
    settings = get_settings()
    return FileStorage(settings.STORAGE_DIR)


def get_app_settings() -> Settings:
    return get_settings()
