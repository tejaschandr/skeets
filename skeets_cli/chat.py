"""Core chat loop logic."""
from .model_manager import ModelManager
from .history import HistoryManager
from .files import read_file, read_files, read_folder, format_context
from .config import DEFAULT_SYSTEM_PROMPT


def run_chat(
    incognito: bool = False,
    system_prompt: str | None = None,
    resume: str | None = None,
):
    """Run the interactive chat loop."""
    model = ModelManager()
    history = HistoryManager()

    session_files = []
    file_context = []
    messages = []

    if resume:
        loaded = history.load_session(resume)
        if loaded:
            messages = loaded
            print(f"Resumed session: {resume}")
            print(f"({len([m for m in messages if m['role'] == 'user'])} previous exchanges)\n")
        else:
            print(f"Session '{resume}' not found, starting fresh.\n")

    if not messages:
        prompt = system_prompt or DEFAULT_SYSTEM_PROMPT
        messages.append({"role": "system", "content": prompt})

    print("Loading Skeets...", end=" ", flush=True)
    model.load()
    print("ready.\n")

    if incognito:
        print("Incognito mode: history won't be saved.\n")

    print("Commands: quit, save, clear, /file <path>, /folder <path>\n")
    print("-" * 40)

    try:
        while True:
            try:
                user_input = input("\nYou: ").strip()
            except EOFError:
                break

            if not user_input:
                continue

            if user_input.lower() in ("quit", "exit", "q"):
                break

            if user_input.lower() == "save":
                if incognito:
                    print("Can't save in incognito mode.")
                else:
                    path = history.save_session(messages, files=session_files)
                    if path:
                        print(f"Saved: {path.stem}")
                    else:
                        print("Nothing to save yet.")
                continue

            if user_input.lower() == "clear":
                messages = [m for m in messages if m["role"] == "system"]
                file_context = []
                print("Conversation cleared.")
                continue

            if user_input.lower().startswith("/file "):
                filepath = user_input[6:].strip().strip("'\"")
                result = read_file(filepath)
                if result:
                    file_context.append(result)
                    session_files.append(filepath)
                    print(f"Loaded: {result[0]}")
                else:
                    print(f"Could not read: {filepath}")
                continue

            if user_input.lower().startswith("/folder "):
                folderpath = user_input[8:].strip().strip("'\"")
                results = read_folder(folderpath)
                if results:
                    file_context.extend(results)
                    session_files.append(folderpath)
                    print(f"Loaded {len(results)} file(s) from {folderpath}:")
                    for name, _ in results[:10]:
                        print(f"  {name}")
                    if len(results) > 10:
                        print(f"  ... and {len(results) - 10} more")
                else:
                    print(f"No readable files in: {folderpath}")
                continue

            if file_context:
                enriched_input = format_context(file_context, user_input)
                messages.append({"role": "user", "content": enriched_input})
                file_context = []
            else:
                messages.append({"role": "user", "content": user_input})

            print("\nSkeets: ", end="", flush=True)
            try:
                response = model.chat(messages)
                print(response)
                messages.append({"role": "assistant", "content": response})
            except KeyboardInterrupt:
                print("\n[interrupted]")
                messages.pop()
                continue

    except KeyboardInterrupt:
        print("\n")

    if not incognito and len(messages) > 1:
        path = history.save_session(messages, files=session_files)
        if path:
            print(f"\nSession saved: {path.stem}")

    print("Bye.")


def ask_once(
    question: str,
    system_prompt: str | None = None,
    files: list[str] | None = None,
) -> str:
    """Ask a single question without interactive mode."""
    model = ModelManager()

    if files:
        file_context = read_files(files)
        if file_context:
            question = format_context(file_context, question)

    messages = [
        {"role": "system", "content": system_prompt or DEFAULT_SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]

    return model.chat(messages)