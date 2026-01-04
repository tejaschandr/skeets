"""Skeets CLI entrypoint."""
import argparse
from .chat import run_chat, ask_once
from .history import HistoryManager, format_size


def cmd_chat(args):
    """Start interactive chat."""
    run_chat(
        incognito=args.incognito,
        system_prompt=args.system,
        resume=args.resume,
    )


def cmd_ask(args):
    """Ask a single question."""
    print("Thinking...", end=" ", flush=True)
    response = ask_once(args.question, system_prompt=args.system, files=args.files)
    print("\r" + " " * 15 + "\r", end="")
    print(response)


def cmd_history(args):
    """List saved sessions."""
    history = HistoryManager()
    sessions = history.list_sessions()

    if not sessions:
        print("No saved sessions.")
        return

    print(f"{len(sessions)} saved session(s):\n")
    for name in sessions[:20]:
        print(f"  {name}")

    if len(sessions) > 20:
        print(f"  ... and {len(sessions) - 20} more")


def cmd_storage(args):
    """Show disk usage."""
    history = HistoryManager()
    usage = history.get_disk_usage()

    print("Skeets Storage:\n")
    print(f"  Chat history:  {format_size(usage['history_bytes'])} ({usage['history_count']} sessions)")
    print(f"  MLX models:    {format_size(usage['model_bytes'])} (in HF cache)")
    print(f"  -----------------------")
    print(f"  App data:      {format_size(usage['history_bytes'])}")
    print(f"\n  Models stored in ~/.cache/huggingface/hub/")
    print(f"  Run 'hf cache delete' to manage models.")


def cmd_clear(args):
    """Clear history."""
    history = HistoryManager()

    if args.all:
        count = history.clear(keep_recent=0)
        print(f"Deleted all {count} session(s).")
    elif args.keep:
        count = history.clear(keep_recent=args.keep)
        print(f"Deleted {count} session(s), kept {args.keep} recent.")
    else:
        sessions = history.list_sessions()
        if not sessions:
            print("Nothing to clear.")
            return

        confirm = input(f"Delete all {len(sessions)} session(s)? [y/N] ").strip().lower()
        if confirm == "y":
            count = history.clear(keep_recent=0)
            print(f"Deleted {count} session(s).")
        else:
            print("Cancelled.")


def main():
    parser = argparse.ArgumentParser(
        prog="skeets",
        description="Skeets - Local AI chat powered by MLX",
    )
    subparsers = parser.add_subparsers(dest="command")

    # chat
    chat_parser = subparsers.add_parser("chat", help="Start interactive chat")
    chat_parser.add_argument("-i", "--incognito", action="store_true", help="Don't save history")
    chat_parser.add_argument("-s", "--system", type=str, help="Custom system prompt")
    chat_parser.add_argument("-r", "--resume", type=str, help="Resume a saved session")
    chat_parser.set_defaults(func=cmd_chat)

    # ask
    ask_parser = subparsers.add_parser("ask", help="Ask a single question")
    ask_parser.add_argument("question", type=str, help="Question to ask")
    ask_parser.add_argument("-s", "--system", type=str, help="Custom system prompt")
    ask_parser.add_argument("-f", "--file", action="append", dest="files", metavar="PATH",
                            help="File(s) to include in context")
    ask_parser.set_defaults(func=cmd_ask)

    # history
    history_parser = subparsers.add_parser("history", help="List saved sessions")
    history_parser.set_defaults(func=cmd_history)

    # storage
    storage_parser = subparsers.add_parser("storage", help="Show disk usage")
    storage_parser.set_defaults(func=cmd_storage)

    # clear
    clear_parser = subparsers.add_parser("clear", help="Clear chat history")
    clear_parser.add_argument("--all", action="store_true", help="Delete all without confirmation")
    clear_parser.add_argument("--keep", type=int, metavar="N", help="Keep N most recent sessions")
    clear_parser.set_defaults(func=cmd_clear)

    args = parser.parse_args()

    if args.command is None:
        run_chat()
    else:
        args.func(args)


if __name__ == "__main__":
    main()