import shutil
from pathlib import Path

import pytest

from utils.storage import (
    CV_FILE,
    TEMPLATE_FILES,
    TEMPLATES_DIR,
    application_exists,
    create_application,
    has_info,
    has_template,
    list_applications,
    load_info,
    load_notes,
    save_info,
)

TEST_DATA = Path(__file__).parent.parent / "test_data"
TEST_GMBH = "Beispiel-GmbH"
TEST_INFO = {
    "status": "geplant",
    "applied_on": "11.10.2026",
    "link": "dummy-link123.com",
    "priority": 2,
}


def test_list_applications_finds_dummy():
    # testet list_applications mit der dummy datei
    assert list_applications(TEST_DATA) == [
        "Beispiel-GmbH",
        "Fiktiv-Software-KG",
        "Muster-AG",
        "Neustart-Technik-UG",
        "Platzhalter-Solutions",
    ]


def test_list_applications_ignores_folder_without_cv(tmp_path):
    # KOMMENTAR
    (tmp_path / "Bewerbung").mkdir()
    (tmp_path / "Bewerbung" / CV_FILE).touch()
    (tmp_path / "Vorlagen").mkdir()
    (tmp_path / "Vorlagen" / "notizen.md").touch()
    assert list_applications(tmp_path) == ["Bewerbung"]


def test_list_applications_ignores_files(tmp_path):
    # KOMMENTAR
    (tmp_path / CV_FILE).touch()
    (tmp_path / "liste.txt").touch()
    assert list_applications(tmp_path) == []


def test_load_dummy_info():
    # testet load_info mit der dummy datei
    assert load_info(TEST_DATA, TEST_GMBH) == TEST_INFO


def test_load_info_missing_application_raises():
    # testet falsche Pfade
    with pytest.raises(FileNotFoundError):
        load_info(TEST_DATA, "Gibt-Es-Nicht-GmbH")


def test_load_dummy_notes():
    # testet load_notes mit dummy datei
    assert load_notes(TEST_DATA, TEST_GMBH).startswith("# Notizen Beispiel-GmbH")


def test_has_info_true_for_dummy_with_info():
    # KOMMENTAR
    assert has_info(TEST_DATA, TEST_GMBH)


def test_has_info_false_for_dummy_without_info():
    # KOMMENTAR
    assert not has_info(TEST_DATA, "Neustart-Technik-UG")


def test_has_info_false_for_missing_application():
    # KOMMENTAR
    assert not has_info(TEST_DATA, "Gibt-Es-Nicht-GmbH")


def test_save_info_roundtrip(tmp_path):
    # KOMMENTAR
    (tmp_path / "Neu-GmbH").mkdir()
    info = {"status": "versendet", "applied_on": "10.12.2026"}
    save_info(tmp_path, "Neu-GmbH", info)
    assert has_info(tmp_path, "Neu-GmbH")
    assert load_info(tmp_path, "Neu-GmbH") == info


def test_save_info_overwrites_existing(tmp_path):
    # KOMMENTAR
    (tmp_path / "Neu-GmbH").mkdir()
    save_info(tmp_path, "Neu-GmbH", {"status": "geplant"})
    save_info(tmp_path, "Neu-GmbH", {"status": "archiviert"})
    assert load_info(tmp_path, "Neu-GmbH") == {"status": "archiviert"}


def test_save_info_keeps_umlauts_readable(tmp_path):
    # KOMMENTAR
    (tmp_path / "Neu-GmbH").mkdir()
    save_info(
        tmp_path, "Neu-GmbH", {"status": "geplant", "note": "Bewerbung für München"}
    )
    assert "München" in (tmp_path / "Neu-GmbH" / "info.json").read_text(
        encoding="utf-8"
    )


def make_data_path(tmp_path):
    # KOMMENTAR
    shutil.copytree(TEST_DATA / TEMPLATES_DIR, tmp_path / TEMPLATES_DIR)
    return tmp_path


def test_list_applications_ignores_templates_folder():
    # KOMMENTAR
    assert (TEST_DATA / TEMPLATES_DIR).is_dir()
    assert TEMPLATES_DIR not in list_applications(TEST_DATA)


@pytest.mark.parametrize("template", ["Physik", "Software"])
def test_has_template_true_for_dummy_templates(template):
    # KOMMENTAR
    assert has_template(TEST_DATA, template)


def test_has_template_false_for_missing_template():
    # KOMMENTAR
    assert not has_template(TEST_DATA, "Chemie")


def test_has_template_false_if_a_file_is_missing(tmp_path):
    # KOMMENTAR
    (tmp_path / TEMPLATES_DIR / "Physik").mkdir(parents=True)
    (tmp_path / TEMPLATES_DIR / "Physik" / CV_FILE).touch()
    assert not has_template(tmp_path, "Physik")


def test_application_exists():
    # KOMMENTAR
    assert application_exists(TEST_DATA, TEST_GMBH)
    assert application_exists(TEST_DATA, TEMPLATES_DIR)
    assert not application_exists(TEST_DATA, "Gibt-Es-Nicht-GmbH")


def test_create_application_copies_template_and_saves_info(tmp_path):
    # KOMMENTAR
    data_path = make_data_path(tmp_path)
    info = {"status": "geplant", "focus": "Software"}
    create_application(data_path, "Neu-GmbH", info, "Software")
    template_path = data_path / TEMPLATES_DIR / "Software"
    for file_name in TEMPLATE_FILES:
        copied = (data_path / "Neu-GmbH" / file_name).read_text(encoding="utf-8")
        assert copied == (template_path / file_name).read_text(encoding="utf-8")
    assert load_info(data_path, "Neu-GmbH") == info
    assert list_applications(data_path) == ["Neu-GmbH"]


def test_create_application_without_template_creates_nothing(tmp_path):
    # KOMMENTAR
    with pytest.raises(FileNotFoundError):
        create_application(tmp_path, "Neu-GmbH", {"status": "geplant"}, "Physik")
    assert not application_exists(tmp_path, "Neu-GmbH")


def test_create_application_existing_name_raises_and_keeps_folder(tmp_path):
    # KOMMENTAR
    data_path = make_data_path(tmp_path)
    existing_dir = data_path / "Neu-GmbH"
    existing_dir.mkdir()
    (existing_dir / "notizen.md").write_text("bleibt", encoding="utf-8")
    with pytest.raises(FileExistsError):
        create_application(data_path, "Neu-GmbH", {"status": "geplant"}, "Physik")
    assert [path.name for path in existing_dir.iterdir()] == ["notizen.md"]
