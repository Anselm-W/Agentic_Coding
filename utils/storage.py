import json
from pathlib import Path

INFO_FILE = "info.json"
NOTES_FILE = "notizen.md"


def list_applications(base_path: str | Path) -> list[str]:
    # Gibt Liste aller verfügbaren Bewerbungen
    base = Path(base_path)
    return sorted(entry.name for entry in base.iterdir() if entry.is_dir())


def load_info(base_path: str | Path, name: str) -> dict:
    # Gibt Info einer Bewerbung
    info_path = Path(base_path) / name / INFO_FILE
    with info_path.open(encoding="utf-8") as file:
        return json.load(file)


def load_notes(base_path: str | Path, name: str) -> str:
    # Lädt notes.md als String
    notes_path = Path(base_path) / name / NOTES_FILE
    return notes_path.read_text(encoding="utf-8")
