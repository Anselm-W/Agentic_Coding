import shutil
from pathlib import Path

import pytest

from launch_app import create_app, open_data_path, parse_args
from layout import COPY_BADGE_TEXT
from utils.storage import save_info

TEST_DATA = Path(__file__).parent.parent / "test_data"


def snapshot(folder: Path) -> dict[str, bytes]:
    # KOMMENTAR
    return {
        str(path.relative_to(folder)): path.read_bytes()
        for path in sorted(folder.rglob("*"))
        if path.is_file()
    }


def test_parse_args_accepts_existing_folder():
    # KOMMENTAR
    assert parse_args([str(TEST_DATA)]).data_path == TEST_DATA


def test_parse_args_rejects_missing_folder():
    # KOMMENTAR
    with pytest.raises(SystemExit):
        parse_args([str(TEST_DATA / "Gibt-Es-Nicht")])


def test_parse_args_requires_path():
    # KOMMENTAR
    with pytest.raises(SystemExit):
        parse_args([])


def test_parse_args_copy_defaults_to_false():
    # KOMMENTAR
    assert parse_args([str(TEST_DATA)]).copy is False


def test_parse_args_accepts_copy_flag():
    # KOMMENTAR
    assert parse_args([str(TEST_DATA), "--copy"]).copy is True


def test_create_app_has_layout():
    # KOMMENTAR
    assert create_app(TEST_DATA).layout is not None


def test_create_app_with_copy_shows_badge():
    # KOMMENTAR
    assert COPY_BADGE_TEXT in str(create_app(TEST_DATA, copy_of=TEST_DATA).layout)


def test_open_data_path_without_copy_returns_original():
    # KOMMENTAR
    with open_data_path(TEST_DATA, copy=False) as data_path:
        assert data_path == TEST_DATA


def test_open_data_path_copy_is_complete():
    # KOMMENTAR
    with open_data_path(TEST_DATA, copy=True) as data_path:
        assert data_path != TEST_DATA
        assert snapshot(data_path) == snapshot(TEST_DATA)


def test_open_data_path_copy_is_deleted_afterwards():
    # KOMMENTAR
    with open_data_path(TEST_DATA, copy=True) as data_path:
        assert data_path.is_dir()
    assert not data_path.exists()
    assert not data_path.parent.exists()


def test_open_data_path_copy_is_deleted_after_error():
    # KOMMENTAR
    with (
        pytest.raises(KeyboardInterrupt),
        open_data_path(TEST_DATA, copy=True) as data_path,
    ):
        raise KeyboardInterrupt
    assert not data_path.parent.exists()


def test_changes_to_copy_leave_original_unchanged(tmp_path):
    # KOMMENTAR
    original = tmp_path / "bewerbungen"
    shutil.copytree(TEST_DATA, original)
    before = snapshot(original)
    with open_data_path(original, copy=True) as data_path:
        save_info(data_path, "Neustart-Technik-UG", {"status": "geplant"})
        (data_path / "Muster-AG" / "notizen.md").write_text("geändert")
        shutil.rmtree(data_path / "Beispiel-GmbH")
    assert snapshot(original) == before
