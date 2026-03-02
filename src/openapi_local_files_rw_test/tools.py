from __future__ import annotations

from pathlib import Path


class FileToolError(RuntimeError):
    pass


def _ensure_relative_path(path: str) -> Path:
    p = Path(path)
    if p.is_absolute():
        raise FileToolError("Absolute paths are not allowed")

    if path.startswith("\\\\"):
        raise FileToolError("UNC paths are not allowed")

    return p


def _resolve_under_root(*, root_dir: Path, user_path: str) -> Path:
    root = root_dir.resolve()
    rel = _ensure_relative_path(user_path)

    target = (root / rel).resolve()

    try:
        target.relative_to(root)
    except ValueError as e:
        raise FileToolError("Path escapes the configured root directory") from e

    return target


def read_file(*, root_dir: Path, path: str, encoding: str = "utf-8", max_bytes: int = 1024 * 1024) -> dict:
    target = _resolve_under_root(root_dir=root_dir, user_path=path)

    if not target.exists():
        raise FileToolError("File does not exist")
    if not target.is_file():
        raise FileToolError("Path is not a file")

    size = target.stat().st_size
    if size > max_bytes:
        raise FileToolError(f"File too large ({size} bytes)")

    content = target.read_text(encoding=encoding)

    return {
        "path": str(Path(path).as_posix()),
        "bytes": size,
        "content": content,
        "encoding": encoding,
    }


def write_file(
    *,
    root_dir: Path,
    path: str,
    content: str,
    overwrite: bool = True,
    mkdirs: bool = True,
    encoding: str = "utf-8",
) -> dict:
    target = _resolve_under_root(root_dir=root_dir, user_path=path)

    if target.exists() and not overwrite:
        raise FileToolError("File already exists and overwrite=false")

    if mkdirs:
        target.parent.mkdir(parents=True, exist_ok=True)

    target.write_text(content, encoding=encoding)

    size = target.stat().st_size

    return {
        "path": str(Path(path).as_posix()),
        "bytes": size,
        "written": True,
        "encoding": encoding,
    }
