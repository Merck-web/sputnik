import asyncio
import logging
from pathlib import Path

from celery import chord, group

from src.db import async_session_maker
from src.enums import AlertLevel, ProcessingStatus, ScanStatus
from src.models import Alert, StoredFile
from src.config import get_settings
from src.tasks.celery_app import celery_app

logger = logging.getLogger(__name__)


async def _mark_failed(file_id: str, detail: str) -> None:
    async with async_session_maker() as session:
        file_item = await session.get(StoredFile, file_id)
        if file_item:
            file_item.processing_status = ProcessingStatus.FAILED
            file_item.scan_status = file_item.scan_status or ScanStatus.FAILED
            file_item.scan_details = detail
            await session.commit()


@celery_app.task(bind=True, max_retries=3)
def process_uploaded_file(self, file_id: str) -> None:
    try:
        chord(
            group(
                scan_file_for_threats.s(file_id),
                extract_file_metadata.s(file_id),
            )
        )(send_file_alert.s(file_id=file_id))
    except Exception as exc:
        logger.exception("Failed to dispatch chord for file %s", file_id)
        raise self.retry(exc=exc, countdown=5)


@celery_app.task(bind=True, max_retries=3)
def scan_file_for_threats(self, file_id: str) -> dict:
    try:
        return asyncio.run(_scan_file_for_threats(file_id))
    except Exception as exc:
        logger.exception("Scan failed for file %s", file_id)
        asyncio.run(_mark_failed(file_id, f"scan error: {exc}"))
        raise self.retry(exc=exc, countdown=5)


@celery_app.task(bind=True, max_retries=3)
def extract_file_metadata(self, file_id: str) -> dict:
    try:
        return asyncio.run(_extract_file_metadata(file_id))
    except Exception as exc:
        logger.exception("Metadata extraction failed for file %s", file_id)
        asyncio.run(_mark_failed(file_id, f"metadata error: {exc}"))
        raise self.retry(exc=exc, countdown=5)


@celery_app.task(bind=True, max_retries=3)
def send_file_alert(self, results: list, file_id: str) -> None:
    try:
        asyncio.run(_send_file_alert(file_id))
    except Exception as exc:
        logger.exception("Alert failed for file %s", file_id)
        raise self.retry(exc=exc, countdown=5)


async def _scan_file_for_threats(file_id: str) -> dict:
    async with async_session_maker() as session:
        file_item = await session.get(StoredFile, file_id)
        if not file_item:
            return {"status": "skipped"}

        file_item.processing_status = ProcessingStatus.PROCESSING
        reasons: list[str] = []
        extension = Path(file_item.original_name).suffix.lower()

        if extension in {".exe", ".bat", ".cmd", ".sh", ".js"}:
            reasons.append(f"suspicious extension {extension}")

        if file_item.size > 10 * 1024 * 1024:
            reasons.append("file is larger than 10 MB")

        if extension == ".pdf" and file_item.mime_type not in {
            "application/pdf",
            "application/octet-stream",
        }:
            reasons.append("pdf extension does not match mime type")

        file_item.scan_status = ScanStatus.SUSPICIOUS if reasons else ScanStatus.CLEAN
        file_item.scan_details = ", ".join(reasons) if reasons else "no threats found"
        file_item.requires_attention = bool(reasons)
        await session.commit()

    return {"status": "done", "reasons": reasons}


async def _extract_file_metadata(file_id: str) -> dict:
    settings = get_settings()
    storage_dir = settings.STORAGE_DIR

    async with async_session_maker() as session:
        file_item = await session.get(StoredFile, file_id)
        if not file_item:
            return {"status": "skipped"}

        stored_path = storage_dir / file_item.stored_name
        if not stored_path.exists():
            file_item.processing_status = ProcessingStatus.FAILED
            file_item.scan_status = file_item.scan_status or ScanStatus.FAILED
            file_item.scan_details = "stored file not found during metadata extraction"
            await session.commit()
            return {"status": "failed"}

        metadata: dict = {
            "extension": Path(file_item.original_name).suffix.lower(),
            "size_bytes": file_item.size,
            "mime_type": file_item.mime_type,
        }

        if file_item.mime_type and file_item.mime_type.startswith("text/"):
            content = stored_path.read_text(encoding="utf-8", errors="ignore")
            metadata["line_count"] = len(content.splitlines())
            metadata["char_count"] = len(content)
        elif file_item.mime_type == "application/pdf":
            content_bytes = stored_path.read_bytes()
            metadata["approx_page_count"] = max(
                content_bytes.count(b"/Type /Page"), 1
            )

        file_item.metadata_json = metadata
        file_item.processing_status = ProcessingStatus.PROCESSED
        await session.commit()

    return {"status": "done"}


async def _send_file_alert(file_id: str) -> None:
    async with async_session_maker() as session:
        file_item = await session.get(StoredFile, file_id)
        if not file_item:
            return

        if file_item.processing_status == ProcessingStatus.FAILED:
            alert = Alert(
                file_id=file_id,
                level=AlertLevel.CRITICAL,
                message="File processing failed",
            )
        elif file_item.requires_attention:
            alert = Alert(
                file_id=file_id,
                level=AlertLevel.WARNING,
                message=f"File requires attention: {file_item.scan_details}",
            )
        else:
            alert = Alert(
                file_id=file_id,
                level=AlertLevel.INFO,
                message="File processed successfully",
            )

        session.add(alert)
        await session.commit()
