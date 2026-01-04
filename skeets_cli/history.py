"""Chat history management."""
import json
import re
from datetime import datetime
from pathlib import Path
from .config import HISTORY_DIR, HF_CACHE_DIR, ensure_dirs


def generate_session_name(messages: list[dict], files: list[str] | None = None) -> str:
    """Generate a session name from context."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M")

    if files:
        filename = Path(files[0]).stem
        clean_name = re.sub(r'[^\w\-]', '_', filename)[:30]
        return f"{clean_name}_{timestamp}"

    for msg in messages:
        if msg.get("role") == "user":
            content = msg.get("content", "")
            if "=== " in content:
                parts = content.split("\n\n")
                content = parts[-1] if parts else content

            words = re.findall(r'\b[a-zA-Z]{3,}\b', content.lower())
            if words:
                topic = "_".join(words[:4])[:30]
                return f"{topic}_{timestamp}"
            break

    return timestamp


class HistoryManager:
    """Handles saving, loading, and clearing chat sessions."""

    def __init__(self):
        ensure_dirs()
        self.history_dir = HISTORY_DIR

    def save_session(
        self,
        messages: list[dict],
        name: str | None = None,
        files: list[str] | None = None
    ):
        """Save a chat session to disk."""
        if len(messages) < 2:
            return None

        if name is None:
            name = generate_session_name(messages, files)

        base_name = name
        counter = 1
        while (self.history_dir / f"{name}.json").exists():
            name = f"{base_name}_{counter}"
            counter += 1

        filepath = self.history_dir / f"{name}.json"
        filepath.write_text(json.dumps(messages, indent=2))
        return filepath

    def load_session(self, name: str) -> list[dict] | None:
        """Load a chat session by name."""
        filepath = self.history_dir / f"{name}.json"
        if filepath.exists():
            return json.loads(filepath.read_text())
        return None

    def list_sessions(self) -> list[str]:
        """List all saved session names (most recent first)."""
        files = sorted(self.history_dir.glob("*.json"), reverse=True)
        return [f.stem for f in files]

    def get_disk_usage(self) -> dict:
        """Get disk usage statistics."""
        history_files = list(self.history_dir.glob("*.json"))
        history_size = sum(f.stat().st_size for f in history_files)
        history_count = len(history_files)

        model_size = 0
        if HF_CACHE_DIR.exists():
            for model_dir in HF_CACHE_DIR.glob("models--*"):
                if "qwen" in model_dir.name.lower() or "nomic" in model_dir.name.lower():
                    model_size += sum(
                        f.stat().st_size
                        for f in model_dir.rglob("*")
                        if f.is_file()
                    )

        return {
            "history_bytes": history_size,
            "history_count": history_count,
            "model_bytes": model_size,
        }

    def clear(self, keep_recent: int = 0):
        """Clear chat history."""
        files = sorted(self.history_dir.glob("*.json"))
        to_delete = files[:-keep_recent] if keep_recent > 0 else files

        deleted = 0
        for f in to_delete:
            f.unlink()
            deleted += 1

        return deleted


def format_size(bytes_size: int) -> str:
    """Format bytes as human-readable string."""
    for unit in ["B", "KB", "MB", "GB"]:
        if bytes_size < 1024:
            return f"{bytes_size:.1f} {unit}"
        bytes_size /= 1024
    return f"{bytes_size:.1f} TB"