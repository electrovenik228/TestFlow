import ast
import os
from pathlib import Path

TESTS_DIR = Path(__file__).parent.parent.parent / "tests"
FORBIDDEN = {"conftest.py"}


def list_test_files() -> list[dict]:
    files = []
    for path in sorted(TESTS_DIR.glob("test_*.py")):
        stat = path.stat()
        files.append({
            "name": path.name,
            "size": stat.st_size,
            "modified": stat.st_mtime,
        })
    return files


def read_file(filename: str) -> str:
    path = _safe_path(filename)
    return path.read_text(encoding="utf-8")


def save_file(filename: str, content: bytes) -> str | None:
    """Save uploaded file. Returns error string or None on success."""
    if not filename.endswith(".py"):
        return "Only .py files are allowed"
    if not filename.startswith("test_"):
        return "File name must start with 'test_'"
    if filename in FORBIDDEN:
        return f"Cannot overwrite {filename}"

    path = TESTS_DIR / filename
    path.write_bytes(content)

    # Syntax check
    try:
        ast.parse(content.decode("utf-8"))
    except SyntaxError as e:
        path.unlink(missing_ok=True)
        return f"Syntax error in uploaded file: {e}"

    return None


def delete_file(filename: str) -> str | None:
    """Delete file. Returns error string or None on success."""
    if filename in FORBIDDEN:
        return f"Cannot delete {filename}"
    path = _safe_path(filename)
    path.unlink()
    return None


def _safe_path(filename: str) -> Path:
    path = (TESTS_DIR / filename).resolve()
    if TESTS_DIR.resolve() not in path.parents and path != TESTS_DIR.resolve():
        raise ValueError("Invalid filename")
    return path
