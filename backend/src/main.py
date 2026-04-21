from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.db import engine
from src.exceptions import (
    EmptyFileError,
    FileNotFoundError,
    FileTooLargeError,
    StoredFileNotFoundError,
    UnsupportedMimeTypeError,
)
from src.routers import alerts, files


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await engine.dispose()


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(files.router)
app.include_router(alerts.router)


@app.exception_handler(FileNotFoundError)
async def file_not_found_handler(request: Request, exc: FileNotFoundError):
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(StoredFileNotFoundError)
async def stored_file_not_found_handler(request: Request, exc: StoredFileNotFoundError):
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(FileTooLargeError)
async def file_too_large_handler(request: Request, exc: FileTooLargeError):
    return JSONResponse(status_code=413, content={"detail": str(exc)})


@app.exception_handler(UnsupportedMimeTypeError)
async def unsupported_mime_handler(request: Request, exc: UnsupportedMimeTypeError):
    return JSONResponse(status_code=415, content={"detail": str(exc)})


@app.exception_handler(EmptyFileError)
async def empty_file_handler(request: Request, exc: EmptyFileError):
    return JSONResponse(status_code=400, content={"detail": "File is empty"})
