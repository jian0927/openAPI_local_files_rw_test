from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from .models import ReadFileRequest, ReadFileResponse, WriteFileRequest, WriteFileResponse
from .tools import FileToolError, read_file, write_file

DEFAULT_ROOT_DIR = r"C:\Users\92917\myPC\file\工作\工作智能体\dify_script\openAPI_local_files_rw_test\my_files"
DEFAULT_PUBLIC_BASE_URL = "http://127.0.0.1:8001"


def _get_root_dir() -> Path:
    root_dir = Path(os.getenv("OPENAPI_FILES_ROOT_DIR", DEFAULT_ROOT_DIR)).expanduser().resolve()
    root_dir.mkdir(parents=True, exist_ok=True)
    return root_dir


app = FastAPI(
    title="openAPI_local_files_rw_test",
    description="Local filesystem read/write OpenAPI service (FastAPI)",
    version="0.1.0",
    openapi_version="3.0.3",
    servers=[
        {
            "url": (os.getenv("OPENAPI_PUBLIC_BASE_URL", DEFAULT_PUBLIC_BASE_URL)).rstrip("/"),
            "description": "Base URL used by clients (e.g., Dify) to call this service",
        }
    ],
)


@app.exception_handler(FileToolError)
def _file_tool_error_handler(_request, exc: FileToolError):
    return JSONResponse(status_code=400, content={"error": "FileToolError", "message": str(exc)})


@app.post("/read_file", response_model=ReadFileResponse)
def read_file_endpoint(payload: ReadFileRequest):
    root_dir = _get_root_dir()
    result = read_file(root_dir=root_dir, path=payload.path, encoding=payload.encoding)
    return result


@app.post("/write_file", response_model=WriteFileResponse)
def write_file_endpoint(payload: WriteFileRequest):
    root_dir = _get_root_dir()
    result = write_file(
        root_dir=root_dir,
        path=payload.path,
        content=payload.content,
        overwrite=payload.overwrite,
        mkdirs=payload.mkdirs,
        encoding=payload.encoding,
    )
    return result


def main() -> None:
    import uvicorn

    host = os.getenv("OPENAPI_HOST", "0.0.0.0")
    port = int(os.getenv("OPENAPI_PORT", "8001"))

    uvicorn.run("openapi_local_files_rw_test.main:app", host=host, port=port, log_level="info")
