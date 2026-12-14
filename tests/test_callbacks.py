import shutil
from datetime import date
from pathlib import Path

import pytest
from dash import no_update

from callbacks import (
    FORBIDDEN_CHARS_MESSAGE,
    LEADING_DOT_MESSAGE,
    NAME_EXISTS_MESSAGE,
    REQUIRED_MESSAGE,
    check_name,
    format_date,
    normalize_name,
    prepare_assignment,
    prepare_new_application,
    render_board,
    save_assignment,
    save_new_application,
)
from layout import UNASSIGNED_ICON
from utils.applications import FOCUS_OPTIONS, group_by_status
from utils.storage import (
    CV_FILE,
    TEMPLATES_DIR,
    application_exists,
    has_info,
    list_applications,
    load_info,
)

TEST_DATA = Path(__file__).parent.parent / "test_data"
TODAY = date(2026, 12, 14)

NAME = "Neu-GmbH"


def make_application(base_path):
    # KOMMENTAR
    (base_path / NAME).mkdir()
    (base_path / NAME / CV_FILE).touch()
    return base_path


def test_format_date_converts_iso_to_german():
    # KOMMENTAR
    assert format_date("2026-12-10") == "10.12.2026"


def test_prepare_assignment_opens_modal_with_today_preset():
    # KOMMENTAR
    opened, title, name, status, applied_on, status_error, date_error = (
        prepare_assignment(NAME, date(2026, 12, 10))
    )
    assert opened is True
    assert NAME in title
    assert name == NAME
    assert status == ""
    assert applied_on == "2026-12-10"
    assert status_error is None
    assert date_error is None


def test_prepared_date_is_saved_in_german_format(tmp_path):
    # KOMMENTAR
    data_path = make_application(tmp_path)
    applied_on = prepare_assignment(NAME, date(2026, 12, 10))[4]
    save_assignment(data_path, NAME, "geplant", applied_on, 0)
    assert load_info(data_path, NAME)["applied_on"] == "10.12.2026"


def test_save_assignment_writes_info_and_closes_modal(tmp_path):
    # KOMMENTAR
    data_path = make_application(tmp_path)
    result = save_assignment(data_path, NAME, "versendet", "2026-12-10", 3)
    assert result == (False, 4, None, None)
    assert load_info(data_path, NAME) == {
        "status": "versendet",
        "applied_on": "10.12.2026",
    }


def test_save_assignment_missing_status_saves_nothing(tmp_path):
    # KOMMENTAR
    data_path = make_application(tmp_path)
    result = save_assignment(data_path, NAME, None, "2026-12-10", 0)
    assert result == (no_update, no_update, REQUIRED_MESSAGE, None)
    assert not has_info(data_path, NAME)


def test_save_assignment_missing_date_saves_nothing(tmp_path):
    # KOMMENTAR
    data_path = make_application(tmp_path)
    result = save_assignment(data_path, NAME, "geplant", None, 0)
    assert result == (no_update, no_update, None, REQUIRED_MESSAGE)
    assert not has_info(data_path, NAME)


def test_save_assignment_missing_both_marks_both(tmp_path):
    # KOMMENTAR
    data_path = make_application(tmp_path)
    result = save_assignment(data_path, NAME, None, None, 0)
    assert result == (no_update, no_update, REQUIRED_MESSAGE, REQUIRED_MESSAGE)


def test_save_assignment_accepts_custom_status(tmp_path):
    # KOMMENTAR
    data_path = make_application(tmp_path)
    save_assignment(data_path, NAME, "  Absage  ", "2026-12-10", 0)
    assert load_info(data_path, NAME)["status"] == "Absage"


def test_save_assignment_whitespace_status_counts_as_missing(tmp_path):
    # KOMMENTAR
    data_path = make_application(tmp_path)
    result = save_assignment(data_path, NAME, "   ", "2026-12-10", 0)
    assert result == (no_update, no_update, REQUIRED_MESSAGE, None)
    assert not has_info(data_path, NAME)


def test_render_board_moves_card_after_save(tmp_path):
    # KOMMENTAR
    data_path = make_application(tmp_path)
    assert UNASSIGNED_ICON in str(render_board(data_path))
    save_assignment(data_path, NAME, "geplant", "2026-12-10", 0)
    assert UNASSIGNED_ICON not in str(render_board(data_path))


def make_data_path(tmp_path):
    # KOMMENTAR
    shutil.copytree(TEST_DATA / TEMPLATES_DIR, tmp_path / TEMPLATES_DIR)
    return tmp_path


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("Muster-AG", "Muster-AG"),
        ("  Muster-AG  ", "Muster-AG"),
        ("Muster AG", "Muster-AG"),
        ("Muster   Software  KG", "Muster-Software-KG"),
        ("   ", ""),
        (None, ""),
    ],
)
def test_normalize_name(name, expected):
    # KOMMENTAR
    assert normalize_name(name) == expected


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("Neu-GmbH", None),
        ("", REQUIRED_MESSAGE),
        ("Neu/GmbH", FORBIDDEN_CHARS_MESSAGE),
        ("Neu\\GmbH", FORBIDDEN_CHARS_MESSAGE),
        (".Neu-GmbH", LEADING_DOT_MESSAGE),
        ("..", LEADING_DOT_MESSAGE),
        ("Beispiel-GmbH", NAME_EXISTS_MESSAGE),
        (TEMPLATES_DIR, NAME_EXISTS_MESSAGE),
    ],
)
def test_check_name(name, expected):
    # KOMMENTAR
    assert check_name(TEST_DATA, name) == expected


def test_prepare_new_application_opens_empty_modal():
    # KOMMENTAR
    assert prepare_new_application() == (
        True,
        "",
        "",
        FOCUS_OPTIONS[0],
        None,
        None,
        None,
    )


def test_save_new_application_creates_planned_application(tmp_path):
    # KOMMENTAR
    data_path = make_data_path(tmp_path)
    result = save_new_application(
        data_path, " Neu GmbH ", " neu.example/job ", "Software", 3, TODAY
    )
    assert result == (False, 4, None, None, None)
    assert list_applications(data_path) == ["Neu-GmbH"]
    assert load_info(data_path, "Neu-GmbH") == {
        "status": "geplant",
        "applied_on": "14.12.2026",
        "link": "neu.example/job",
        "focus": "Software",
    }


def test_save_new_application_missing_name_and_link_saves_nothing(tmp_path):
    # KOMMENTAR
    data_path = make_data_path(tmp_path)
    result = save_new_application(data_path, "  ", None, "Physik", 0, TODAY)
    assert result == (no_update, no_update, REQUIRED_MESSAGE, REQUIRED_MESSAGE, None)
    assert list_applications(data_path) == []


def test_save_new_application_missing_link_saves_nothing(tmp_path):
    # KOMMENTAR
    data_path = make_data_path(tmp_path)
    result = save_new_application(data_path, "Neu-GmbH", "  ", "Physik", 0, TODAY)
    assert result == (no_update, no_update, None, REQUIRED_MESSAGE, None)
    assert not application_exists(data_path, "Neu-GmbH")


def test_save_new_application_existing_name_keeps_old_info(tmp_path):
    # KOMMENTAR
    data_path = make_data_path(tmp_path)
    save_new_application(data_path, "Neu-GmbH", "alt.example", "Physik", 0, TODAY)
    result = save_new_application(
        data_path, "Neu GmbH", "neu.example", "Software", 1, TODAY
    )
    assert result == (no_update, no_update, NAME_EXISTS_MESSAGE, None, None)
    assert load_info(data_path, "Neu-GmbH")["link"] == "alt.example"


def test_save_new_application_without_template_shows_error(tmp_path):
    # KOMMENTAR
    result = save_new_application(
        tmp_path, "Neu-GmbH", "neu.example", "Physik", 0, TODAY
    )
    assert result[:4] == (no_update, no_update, None, None)
    assert TEMPLATES_DIR in result[4]
    assert "Physik" in result[4]
    assert not application_exists(tmp_path, "Neu-GmbH")


def test_new_application_appears_in_planned_column(tmp_path):
    # KOMMENTAR
    data_path = make_data_path(tmp_path)
    save_new_application(data_path, "Neu-GmbH", "neu.example", "Physik", 0, TODAY)
    planned = group_by_status(data_path)["geplant"]
    assert [application["name"] for application in planned] == ["Neu-GmbH"]
    assert "Neu-GmbH" in str(render_board(data_path))
