from datetime import date
from pathlib import Path

from dash import ALL, Dash, Input, Output, State, ctx, no_update
from dash.exceptions import PreventUpdate

from layout import (
    ASSIGN_BUTTON_TYPE,
    ASSIGN_DATE_ID,
    ASSIGN_MODAL_ID,
    ASSIGN_NAME_ID,
    ASSIGN_SAVE_ID,
    ASSIGN_STATUS_ID,
    BOARD_ID,
    BOARD_REFRESH_ID,
    create_board,
)
from utils.applications import group_by_status
from utils.storage import save_info

REQUIRED_MESSAGE = "Pflichtfeld"


def format_date(iso_date: str) -> str:
    # KOMMENTAR
    return date.fromisoformat(iso_date[:10]).strftime("%d.%m.%Y")


def render_board(data_path: str | Path):
    # KOMMENTAR
    return create_board(group_by_status(data_path))


def prepare_assignment(name: str, today: date) -> tuple:
    # KOMMENTAR
    return True, f"Bewerbung zuordnen: {name}", name, "", today.isoformat(), None, None


def save_assignment(
    data_path: str | Path,
    name: str,
    status: str | None,
    applied_on: str | None,
    refresh: int,
) -> tuple:
    # KOMMENTAR
    status = (status or "").strip()
    status_error = None if status else REQUIRED_MESSAGE
    date_error = None if applied_on else REQUIRED_MESSAGE
    if status_error or date_error:
        return no_update, no_update, status_error, date_error
    save_info(
        data_path, name, {"status": status, "applied_on": format_date(applied_on)}
    )
    return False, refresh + 1, None, None


def register_callbacks(app: Dash, data_path: str | Path) -> None:
    # KOMMENTAR
    @app.callback(
        Output(BOARD_ID, "children"),
        Input(BOARD_REFRESH_ID, "data"),
    )
    def update_board(_refresh):
        # KOMMENTAR
        return render_board(data_path)

    @app.callback(
        Output(ASSIGN_MODAL_ID, "opened"),
        Output(ASSIGN_MODAL_ID, "title"),
        Output(ASSIGN_NAME_ID, "data"),
        Output(ASSIGN_STATUS_ID, "value"),
        Output(ASSIGN_DATE_ID, "value"),
        Output(ASSIGN_STATUS_ID, "error"),
        Output(ASSIGN_DATE_ID, "error"),
        Input({"type": ASSIGN_BUTTON_TYPE, "name": ALL}, "n_clicks"),
        prevent_initial_call=True,
    )
    def open_assign_modal(n_clicks):
        # KOMMENTAR
        if not any(n_clicks):
            raise PreventUpdate
        return prepare_assignment(ctx.triggered_id["name"], date.today())

    @app.callback(
        Output(ASSIGN_MODAL_ID, "opened", allow_duplicate=True),
        Output(BOARD_REFRESH_ID, "data"),
        Output(ASSIGN_STATUS_ID, "error", allow_duplicate=True),
        Output(ASSIGN_DATE_ID, "error", allow_duplicate=True),
        Input(ASSIGN_SAVE_ID, "n_clicks"),
        State(ASSIGN_NAME_ID, "data"),
        State(ASSIGN_STATUS_ID, "value"),
        State(ASSIGN_DATE_ID, "value"),
        State(BOARD_REFRESH_ID, "data"),
        prevent_initial_call=True,
    )
    def save_assign_modal(n_clicks, name, status, applied_on, refresh):
        # KOMMENTAR
        if not n_clicks or not name:
            raise PreventUpdate
        return save_assignment(data_path, name, status, applied_on, refresh)
