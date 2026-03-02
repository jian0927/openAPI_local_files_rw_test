from __future__ import annotations

from pydantic import BaseModel, Field


class ReadFileRequest(BaseModel):
    path: str = Field(..., description="Relative path under the configured root directory")
    encoding: str = Field("utf-8", description="Text encoding")


class ReadFileResponse(BaseModel):
    path: str
    bytes: int
    content: str
    encoding: str


class WriteFileRequest(BaseModel):
    path: str = Field(..., description="Relative path under the configured root directory")
    content: str = Field(..., description="Text content")
    overwrite: bool = Field(True, description="Overwrite existing file")
    mkdirs: bool = Field(True, description="Create parent directories")
    encoding: str = Field("utf-8", description="Text encoding")


class WriteFileResponse(BaseModel):
    path: str
    bytes: int
    written: bool
    encoding: str
