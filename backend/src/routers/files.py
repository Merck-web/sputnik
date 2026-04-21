from fastapi import APIRouter, Depends, File, Form, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from src.config import Settings
from src.dependencies import get_app_settings, get_db_session, get_storage
from src.schemas import FileItem, FileUpdate
from src.services import file_service
from src.storage import FileStorage
from src.tasks.file_tasks import process_uploaded_file

router = APIRouter(prefix="/files", tags=["files"])


@router.get("", response_model=list[FileItem])
async def list_files_view(
    session: AsyncSession = Depends(get_db_session),
):
    return await file_service.list_files(session)


@router.post("", response_model=FileItem, status_code=201)
async def create_file_view(
    title: str = Form(...),
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_db_session),
    storage: FileStorage = Depends(get_storage),
    settings: Settings = Depends(get_app_settings),
):
    file_item = await file_service.create_file(session, storage, settings, title, file)
    process_uploaded_file.delay(file_item.id)
    return file_item


@router.get("/{file_id}", response_model=FileItem)
async def get_file_view(
    file_id: str,
    session: AsyncSession = Depends(get_db_session),
):
    return await file_service.get_file(session, file_id)


@router.patch("/{file_id}", response_model=FileItem)
async def update_file_view(
    file_id: str,
    payload: FileUpdate,
    session: AsyncSession = Depends(get_db_session),
):
    return await file_service.update_file(session, file_id, payload.title)


@router.get("/{file_id}/download")
async def download_file_view(
    file_id: str,
    session: AsyncSession = Depends(get_db_session),
    storage: FileStorage = Depends(get_storage),
):
    file_item, stored_path = await file_service.get_file_path(session, storage, file_id)
    return FileResponse(
        path=stored_path,
        media_type=file_item.mime_type,
        filename=file_item.original_name,
    )


@router.delete("/{file_id}", status_code=204)
async def delete_file_view(
    file_id: str,
    session: AsyncSession = Depends(get_db_session),
    storage: FileStorage = Depends(get_storage),
):
    await file_service.delete_file(session, storage, file_id)
