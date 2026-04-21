import asyncio
from pathlib import Path


class FileStorage:
    def __init__(self, base_dir: Path) -> None:
        self._base_dir = base_dir
        self._base_dir.mkdir(parents=True, exist_ok=True)

    def _path(self, name: str) -> Path:
        return self._base_dir / name

    async def save(self, name: str, content: bytes) -> None:
        await asyncio.to_thread(self._path(name).write_bytes, content)

    async def delete(self, name: str) -> None:
        path = self._path(name)
        if await asyncio.to_thread(path.exists):
            await asyncio.to_thread(path.unlink)

    async def exists(self, name: str) -> bool:
        return await asyncio.to_thread(self._path(name).exists)

    def get_full_path(self, name: str) -> Path:
        return self._path(name)
