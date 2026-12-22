"""Local JSON storage. No database or account is required."""
import json
from pathlib import Path

DATA_FILE = Path(__file__).with_name("focus_data.json")


def load_data():
    if not DATA_FILE.exists():
        return {"sessions": [], "tasks": [], "goal": 60}
    with DATA_FILE.open(encoding="utf-8") as file:
        data = json.load(file)
    return data


def save_data(data):
    # Write a temporary file first, so an interrupted save is less risky.
    temporary = DATA_FILE.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    temporary.replace(DATA_FILE)
