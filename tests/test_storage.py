from pathlib import Path

import pytest

from utils.storage import list_applications, load_info, load_notes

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
        "Platzhalter-Solutions",
    ]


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
