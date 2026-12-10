from datetime import date

from dash import no_update

from callbacks import (
    REQUIRED_MESSAGE,
    format_date,
    prepare_assignment,
    render_board,
    save_assignment,
)
from layout import UNASSIGNED_ICON
from utils.storage import CV_FILE, has_info, load_info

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
