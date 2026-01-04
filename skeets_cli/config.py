"""Skeets configuration and defaults."""
from pathlib import Path

APP_DIR = Path.home() / ".skeets"
HISTORY_DIR = APP_DIR / "history"
HF_CACHE_DIR = Path.home() / ".cache" / "huggingface" / "hub"

DEFAULT_MODEL = "mlx-community/Qwen2.5-14B-Instruct-4bit"
DEFAULT_MAX_TOKENS = 512
DEFAULT_TEMP = 0.7
DEFAULT_SYSTEM_PROMPT = "You are Skeets, a helpful AI assistant running locally via MLX. Be concise and helpful."


def ensure_dirs():
    """Create app directories if they don't exist."""
    APP_DIR.mkdir(parents=True, exist_ok=True)
    HISTORY_DIR.mkdir(parents=True, exist_ok=True)