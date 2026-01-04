# Skeets

Local AI chat powered by MLX.

## Install
```bash
pip install -e .
pip install pymupdf  # optional, for PDF support
```

## Usage
```bash
skeets                    # interactive chat
skeets ask "question"     # one-off question
skeets ask "q" -f file.py # with file context
skeets history            # list sessions
skeets chat -r <session>  # resume session
```

In-chat commands: `/file <path>`, `/folder <path>`, `save`, `clear`, `quit`
