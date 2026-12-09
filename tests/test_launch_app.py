from pathlib import Path

import pytest

from launch_app import create_app, parse_args

TEST_DATA = Path(__file__).parent.parent / "test_data"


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


def test_create_app_has_layout():
    # KOMMENTAR
    assert create_app(TEST_DATA).layout is not None
