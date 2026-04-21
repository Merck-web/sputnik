import mimetypes
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.config import Settings
from src.enums import ProcessingStatus
from src.exceptions import (
    EmptyFileError,
    FileNotFoundError,
    FileTooLargeError,
    StoredFileNotFoundError,
    UnsupportedMimeTypeError,
)
from src.models import StoredFile
from src.storage import FileStorage


async def list_files(session: AsyncSession) -> list[StoredFile]:
    result = await session.execute(
        select(StoredFile).order_by(StoredFile.created_at.desc())
    )
    return list(result.scalars().all())


async def get_file(session: AsyncSession, file_id: str) -> StoredFile:
    file_item = await session.get(StoredFile, file_id)
    if not file_item:
        raise FileNotFoundError(file_id)
    return file_item


async def create_file(
    session: AsyncSession,
    storage: FileStorage,
    settings: Settings,
    title: str,
    upload_file: UploadFile,
) -> StoredFile:
    content = await upload_file.read()
    if not content:
        raise EmptyFileError()

    if len(content) > settings.MAX_FILE_SIZE:
        raise FileTooLargeError(len(content), settings.MAX_FILE_SIZE)

    mime = (
        upload_file.content_type
        or mimetypes.guess_type(upload_file.filename or "")[0]
        or "application/octet-stream"
    )
    if mime not in settings.ALLOWED_MIME_TYPES:
        raise UnsupportedMimeTypeError(mime)

    file_id = str(uuid4())
    suffix = Path(upload_file.filename or "").suffix
    stored_name = f"{file_id}{suffix}"

    await storage.save(stored_name, content)

    file_item = StoredFile(
        id=file_id,
        title=title,
        original_name=upload_file.filename or stored_name,
        stored_name=stored_name,
        mime_type=mime,
        size=len(content),
        processing_status=ProcessingStatus.UPLOADED,
    )
    session.add(file_item)
    await session.commit()
    await session.refresh(file_item)
    return file_item


async def update_file(
    session: AsyncSession, file_id: str, title: str
) -> StoredFile:
    file_item = await get_file(session, file_id)
    file_item.title = title
    await session.commit()
    await session.refresh(file_item)
    return file_item


async def delete_file(
    session: AsyncSession, storage: FileStorage, file_id: str
) -> None:
    file_item = await get_file(session, file_id)
    stored_name = file_item.stored_name
    await session.delete(file_item)
    await session.commit()
    await storage.delete(stored_name)


async def get_file_path(
    session: AsyncSession, storage: FileStorage, file_id: str
) -> tuple[StoredFile, Path]:
    file_item = await get_file(session, file_id)
    if not await storage.exists(file_item.stored_name):
        raise StoredFileNotFoundError(file_id)
    return file_item, storage.get_full_path(file_item.stored_name)
