import json
import os
import platform
import subprocess
import urllib.parse
import webbrowser
from pathlib import Path
import psutil

MEMORY_FILE = Path(__file__).parent / "memory.json"
WORKFLOWS_FILE = Path(__file__).parent / "workflows.json"


def read_file(path: str) -> str:
    """Read and return the contents of a text file at the given path."""
    try:
        p = Path(path).expanduser().resolve()
        if not p.exists():
            return f"Error: File not found: {p}"
        return p.read_text(encoding="utf-8", errors="replace")
    except Exception as e:
        return f"Error reading file: {e}"


def write_file(path: str, content: str) -> str:
    """Write content to a file at the given path, creating parent directories if needed."""
    try:
        p = Path(path).expanduser().resolve()
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        return f"Successfully wrote {len(content)} characters to {p}"
    except Exception as e:
        return f"Error writing file: {e}"


def list_directory(path: str = ".") -> str:
    """List files and folders inside the given directory path."""
    try:
        p = Path(path).expanduser().resolve()
        if not p.is_dir():
            return f"Error: Not a directory: {p}"
        items = sorted(p.iterdir(), key=lambda x: (not x.is_dir(), x.name.lower()))
        lines = [f"{'[DIR] ' if item.is_dir() else '[FILE]'} {item.name}" for item in items[:100]]
        if len(items) > 100:
            lines.append(f"... and {len(items) - 100} more items.")
        return "\n".join(lines) if lines else "(empty directory)"
    except Exception as e:
        return f"Error listing directory: {e}"


def open_app_or_url(target: str) -> str:
    """Open a website URL in the default browser, or launch a local file/application on Windows."""
    try:
        if target.startswith(("http://", "https://")):
            webbrowser.open(target)
            return f"Opened URL in browser: {target}"
        os.startfile(target)
        return f"Launched: {target}"
    except Exception as e:
        return f"Error opening '{target}': {e}"


def run_command(command: str) -> str:
    """Execute a PowerShell command on the system after asking the user for confirmation."""
    print(f"\n[CONFIRMATION REQUIRED] The AI wants to run:\n  {command}")
    choice = input("Allow this command? (y/n): ").strip().lower()
    if choice not in ("y", "yes"):
        return "Command cancelled by user."

    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", command],
            capture_output=True,
            text=True,
            timeout=60,
        )
        output = result.stdout.strip()
        error = result.stderr.strip()
        if result.returncode != 0:
            return f"Command failed (exit {result.returncode}):\n{error or output}"
        return output or "(command completed with no output)"
    except Exception as e:
        return f"Error running command: {e}"


def get_system_info() -> str:
    """Get current system status including OS, CPU usage, RAM usage, and disk space."""
    cpu = psutil.cpu_percent(interval=0.5)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    return (
        f"OS: {platform.system()} {platform.release()}\n"
        f"CPU Usage: {cpu}%\n"
        f"RAM: {mem.used // (1024**3)}GB / {mem.total // (1024**3)}GB ({mem.percent}%)\n"
        f"Disk: {disk.used // (1024**3)}GB / {disk.total // (1024**3)}GB ({disk.percent}%)"
    )


def save_memory(key: str, value: str) -> str:
    """Save a fact, preference, or note to persistent memory so it is remembered across sessions."""
    data = {}
    if MEMORY_FILE.exists():
        try:
            data = json.loads(MEMORY_FILE.read_text(encoding="utf-8"))
        except Exception:
            data = {}
    data[key] = value
    MEMORY_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return f"Saved to memory: '{key}'"


def get_memories() -> str:
    """Retrieve all saved facts, preferences, and notes from persistent memory."""
    if not MEMORY_FILE.exists():
        return "No memories saved yet."
    try:
        data = json.loads(MEMORY_FILE.read_text(encoding="utf-8"))
        return json.dumps(data, indent=2) if data else "No memories saved yet."
    except Exception as e:
        return f"Error reading memory: {e}"


def play_song(query: str) -> str:
    """Play a song by searching on YouTube in the browser, or opening a local audio file if a path is given."""
    try:
        p = Path(query).expanduser()
        if p.exists() and p.is_file():
            os.startfile(str(p.resolve()))
            return f"Playing local file: {p.name}"
        encoded = urllib.parse.quote_plus(query)
        url = f"https://www.youtube.com/results?search_query={encoded}"
        webbrowser.open(url)
        return f"Opened YouTube search for: {query}"
    except Exception as e:
        return f"Error playing song '{query}': {e}"


def save_workflow(name: str, steps: str) -> str:
    """Save a reusable step-by-step workflow so the AI remembers how to do a task."""
    data = {}
    if WORKFLOWS_FILE.exists():
        try:
            data = json.loads(WORKFLOWS_FILE.read_text(encoding="utf-8"))
        except Exception:
            data = {}
    data[name] = steps
    WORKFLOWS_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return f"Saved workflow '{name}'."


def get_workflows() -> str:
    """List all saved workflows."""
    if not WORKFLOWS_FILE.exists():
        return "No workflows saved yet."
    try:
        data = json.loads(WORKFLOWS_FILE.read_text(encoding="utf-8"))
        return json.dumps(data, indent=2) if data else "No workflows saved yet."
    except Exception as e:
        return f"Error reading workflows: {e}"


ALL_TOOLS = [
    read_file,
    write_file,
    list_directory,
    open_app_or_url,
    play_song,
    run_command,
    get_system_info,
    save_memory,
    get_memories,
    save_workflow,
    get_workflows,
]
