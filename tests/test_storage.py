from pathlib import Path

import pytest

from utils.storage import (
    CV_FILE,
    has_info,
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
