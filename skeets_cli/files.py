"""File reading for Skeets."""
from pathlib import Path

MAX_FILE_SIZE = 500_000
MAX_FOLDER_FILES = 50

SKIP_DIRS = {
    '__pycache__', '.git', '.svn', 'node_modules', '.venv', 'venv',
    'env', '.env', 'dist', 'build', '.idea', '.vscode', '.pytest_cache',
    'egg-info', '.eggs', '.tox', '.mypy_cache', '.ruff_cache'
}

SKIP_FILES = {'.DS_Store', 'Thumbs.db', '.gitignore', '.dockerignore'}


def read_file(path: str | Path) -> tuple[str, str] | None:
    """Read a file and return (filename, content) or None if invalid."""
    path = Path(path).expanduser().resolve()

    if not path.exists() or not path.is_file():
        return None

    if path.stat().st_size > MAX_FILE_SIZE:
        return None

    if path.name in SKIP_FILES:
        return None

    if path.suffix.lower() == '.pdf':
        return _read_pdf(path)

    return _read_text(path)


def read_folder(path: str | Path, recursive: bool = True) -> list[tuple[str, str]]:
    """Read all files from a folder."""
    path = Path(path).expanduser().resolve()

    if not path.exists() or not path.is_dir():
        return []

    results = []
    files = path.rglob("*") if recursive else path.glob("*")

    for file_path in files:
        if file_path.is_dir():
            continue

        if any(skip in file_path.parts for skip in SKIP_DIRS):
            continue

        content = read_file(file_path)
        if content:
            rel_path = file_path.relative_to(path)
            results.append((str(rel_path), content[1]))

        if len(results) >= MAX_FOLDER_FILES:
            break

    return results


def _read_text(path: Path) -> tuple[str, str] | None:
    """Read file as plain text."""
    try:
        content = path.read_text(encoding='utf-8')
        return (path.name, content)
    except (UnicodeDecodeError, PermissionError):
        return None


def _read_pdf(path: Path) -> tuple[str, str] | None:
    """Extract text from PDF."""
    try:
        import pymupdf

        doc = pymupdf.open(path)
        text_parts = [page.get_text() for page in doc]
        doc.close()

        content = "\n\n".join(text_parts).strip()
        return (path.name, content) if content else None
    except ImportError:
        print("PDF support requires: pip3 install pymupdf")
        return None
    except Exception:
        return None


def read_files(paths: list[str]) -> list[tuple[str, str]]:
    """Read multiple files."""
    results = []
    for p in paths:
        result = read_file(p)
        if result:
            results.append(result)
    return results


def format_context(files: list[tuple[str, str]], user_message: str) -> str:
    """Combine file contents with user message."""
    if not files:
        return user_message

    parts = ["Files:\n"]
    for filename, content in files:
        parts.append(f"=== {filename} ===\n{content}\n")
    parts.append(f"\n{user_message}")

    return "\n".join(parts)