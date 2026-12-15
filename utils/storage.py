import json
import shutil
from pathlib import Path

INFO_FILE = "info.json"
NOTES_FILE = "notizen.md"
CV_FILE = "CV.tex"
COVER_LETTER_FILE = "Anschreiben.tex"
TEMPLATES_DIR = "_vorlagen"
TEMPLATE_FILES = (CV_FILE, COVER_LETTER_FILE)


def list_applications(base_path: str | Path) -> list[str]:
    # Gibt Liste aller verfügbaren Bewerbungen
    base = Path(base_path)
    return sorted(
        entry.name
        for entry in base.iterdir()
        if entry.is_dir() and (entry / CV_FILE).is_file()
    )


def load_info(base_path: str | Path, name: str) -> dict:
    # Gibt Info einer Bewerbung
    info_path = Path(base_path) / name / INFO_FILE
    with info_path.open(encoding="utf-8") as file:
        return json.load(file)


def has_info(base_path: str | Path, name: str) -> bool:
    # Checkt ob eine Bewerbung info.json enthält
    return (Path(base_path) / name / INFO_FILE).is_file()


def save_info(base_path: str | Path, name: str, info: dict) -> None:
    # Legt info.json mit Inhalt an
    info_path = Path(base_path) / name / INFO_FILE
    with info_path.open("w", encoding="utf-8") as file:
        json.dump(info, file, ensure_ascii=False, indent=2)
        file.write("\n")


def load_notes(base_path: str | Path, name: str) -> str:
    # Lädt notes.md als String
    notes_path = Path(base_path) / name / NOTES_FILE
    return notes_path.read_text(encoding="utf-8")


def application_exists(base_path: str | Path, name: str) -> bool:
    # Checkt ob ein Bewerbungsordner existiert
    return (Path(base_path) / name).exists()


def get_template_path(base_path: str | Path, template: str) -> Path:
    # Gibt den Pfad zum Template
    return Path(base_path) / TEMPLATES_DIR / template


def has_template(base_path: str | Path, template: str) -> bool:
    # Checkt ob alle Templates vorhanden sind
    template_path = get_template_path(base_path, template)
    return all((template_path / file_name).is_file() for file_name in TEMPLATE_FILES)


def create_application(
    base_path: str | Path, name: str, info: dict, template: str
) -> None:
    # Erstellt ein Bewerbungsordner mit einer Vorlage
    if not has_template(base_path, template):
        raise FileNotFoundError(f"Vorlage nicht gefunden: {template}")
    application_path = Path(base_path) / name
    application_path.mkdir()
    template_path = get_template_path(base_path, template)
    for file_name in TEMPLATE_FILES:
        shutil.copyfile(template_path / file_name, application_path / file_name)
    save_info(base_path, name, info)
