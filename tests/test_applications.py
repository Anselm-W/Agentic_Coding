import json
from pathlib import Path

from utils.applications import GROUPS, OTHER, PLANNED, SENT, group_by_status

TEST_DATA = Path(__file__).parent.parent / "test_data"


def write_info(base_path: Path, name: str, info: dict) -> None:
    # KOMMENTAR
    folder = base_path / name
    folder.mkdir()
    (folder / "info.json").write_text(json.dumps(info), encoding="utf-8")


def names_in(groups: dict[str, list[dict]], group: str) -> list[str]:
    # KOMMENTAR
    return [application["name"] for application in groups[group]]


def test_group_by_status_empty_folder_has_all_groups(tmp_path):
    # KOMMENTAR
    assert group_by_status(tmp_path) == {group: [] for group in GROUPS}


def test_group_by_status_planned_and_sent():
    # KOMMENTAR
    groups = group_by_status(TEST_DATA)
    assert names_in(groups, PLANNED) == ["Beispiel-GmbH"]
    assert names_in(groups, SENT) == ["Muster-AG"]


def test_group_by_status_sonstiges():
    # testet in group_by_status ob archiviert
    # und ein undefinierter status richtig landen
    assert sorted(
        [application["name"] for application in group_by_status(TEST_DATA)[OTHER]]
    ) == [
        "Fiktiv-Software-KG",
        "Platzhalter-Solutions",
    ]


def test_group_by_status_sorts_by_priority():
    # KOMMENTAR
    groups = group_by_status(TEST_DATA)
    assert names_in(groups, OTHER) == ["Platzhalter-Solutions", "Fiktiv-Software-KG"]


def test_group_by_status_entry_contains_name_and_info():
    # KOMMENTAR
    entry = group_by_status(TEST_DATA)[PLANNED][0]
    assert entry == {
        "name": "Beispiel-GmbH",
        "status": "geplant",
        "applied_on": "11.10.2026",
        "link": "dummy-link123.com",
        "priority": 2,
    }


def test_group_by_status_missing_priority_sorted_last(tmp_path):
    # KOMMENTAR
    write_info(tmp_path, "Ohne-Prio", {"status": "geplant"})
    write_info(tmp_path, "Prio-3", {"status": "geplant", "priority": 3})
    write_info(tmp_path, "Prio-1", {"status": "geplant", "priority": 1})
    groups = group_by_status(tmp_path)
    assert names_in(groups, PLANNED) == ["Prio-1", "Prio-3", "Ohne-Prio"]


def test_group_by_status_missing_status_goes_to_other(tmp_path):
    # KOMMENTAR
    write_info(tmp_path, "Ohne-Status", {"priority": 1})
    groups = group_by_status(tmp_path)
    assert names_in(groups, OTHER) == ["Ohne-Status"]
    assert groups[PLANNED] == []
    assert groups[SENT] == []
