import json
from pathlib import Path

SESSION_FILE = Path(__file__).resolve().parent.parent / "session.json"


def save_remembered_user(username: str) -> None:
    SESSION_FILE.write_text(json.dumps({"remembered_user": username}), encoding="utf-8")


def load_remembered_user() -> str | None:
    if not SESSION_FILE.exists():
        return None
    try:
        data = json.loads(SESSION_FILE.read_text(encoding="utf-8"))
        return data.get("remembered_user")
    except (ValueError, TypeError):
        return None


def clear_remembered_user() -> None:
    if SESSION_FILE.exists():
        SESSION_FILE.unlink()
