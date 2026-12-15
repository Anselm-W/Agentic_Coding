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
    NEW_BUTTON_ID,
    NEW_ERROR_ID,
    NEW_FOCUS_ID,
    NEW_LINK_ID,
    NEW_MODAL_ID,
    NEW_NAME_ID,
    NEW_SAVE_ID,
    create_board,
)
from utils.applications import FOCUS_OPTIONS, PLANNED, group_by_status
from utils.storage import (
    COVER_LETTER_FILE,
    CV_FILE,
    TEMPLATES_DIR,
    application_exists,
    create_application,
    has_template,
    save_info,
)

REQUIRED_MESSAGE = "Pflichtfeld"
DATE_FORMAT = "%d.%m.%Y"
FORBIDDEN_NAME_CHARS = ("/", "\\")
FORBIDDEN_CHARS_MESSAGE = "Name darf kein / oder \\ enthalten"
LEADING_DOT_MESSAGE = "Name darf nicht mit einem Punkt beginnen"
NAME_EXISTS_MESSAGE = "Eine Bewerbung mit diesem Namen gibt es schon"


def format_date(iso_date: str) -> str:
    # Datum in festet Format dd.mm.yyyy bringen.
    return date.fromisoformat(iso_date[:10]).strftime(DATE_FORMAT)


def render_board(data_path: str | Path):
    # Wrapper Funktion für create_board und group_by_status
    return create_board(group_by_status(data_path))


def prepare_assignment(name: str, today: date) -> tuple:
    # Bereitet das Zuordnungsmodal für eine neue Bewerbung vor und öffnet es im Callback
    return True, f"Bewerbung zuordnen: {name}", name, "", today.isoformat(), None, None


def save_assignment(
    data_path: str | Path,
    name: str,
    status: str | None,
    applied_on: str | None,
    refresh: int,
) -> tuple:
    # Speichert die Infos aus dem Modal in eine info.json
    status = (status or "").strip()
    status_error = None if status else REQUIRED_MESSAGE
    date_error = None if applied_on else REQUIRED_MESSAGE
    if status_error or date_error:
        return no_update, no_update, status_error, date_error
    save_info(
        data_path, name, {"status": status, "applied_on": format_date(applied_on)}
    )
    return False, refresh + 1, None, None


def normalize_name(name: str | None) -> str:
    # Normalisiert Namen mit "-"
    return "-".join((name or "").split())


def check_name(data_path: str | Path, name: str) -> str | None:
    # Checkt ob verbotene Zeichen in Namen sind
    if not name:
        return REQUIRED_MESSAGE
    if any(char in name for char in FORBIDDEN_NAME_CHARS):
        return FORBIDDEN_CHARS_MESSAGE
    if name.startswith("."):
        return LEADING_DOT_MESSAGE
    if application_exists(data_path, name):
        return NAME_EXISTS_MESSAGE
    return None


def template_missing_message(focus: str) -> str:
    # Nachricht bei fehlender Vorlage
    return (
        f"Vorlage fehlt: {TEMPLATES_DIR}/{focus}/ "
        f"mit {CV_FILE} und {COVER_LETTER_FILE} im Datenordner anlegen"
    )


def prepare_new_application() -> tuple:
    # Bereitet ein Modal für einen neuen Bewerbungsordner vor
    return True, "", "", FOCUS_OPTIONS[0], None, None, None


def save_new_application(
    data_path: str | Path,
    name: str | None,
    link: str | None,
    focus: str,
    refresh: int,
    today: date,
) -> tuple:
    # Speichert eine neue Bewerbung in einem neuen Ordner ab
    # mit einer info.json
    name = normalize_name(name)
    link = (link or "").strip()
    name_error = check_name(data_path, name)
    link_error = None if link else REQUIRED_MESSAGE
    if name_error or link_error:
        return no_update, no_update, name_error, link_error, None
    if not has_template(data_path, focus):
        return no_update, no_update, None, None, template_missing_message(focus)
    info = {
        "status": PLANNED,
        "applied_on": today.strftime(DATE_FORMAT),
        "link": link,
        "focus": focus,
    }
    create_application(data_path, name, info, focus)
    return False, refresh + 1, None, None, None


def register_callbacks(app: Dash, data_path: str | Path) -> None:
    # Registriert die Callbacks am Anfang von launch_app.py
    @app.callback(
        Output(BOARD_ID, "children"),
        Input(BOARD_REFRESH_ID, "data"),
    )
    def update_board(_refresh):
        # Updated das Kanban Board, einmal zu Anfang und nach Änderungen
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
        # Öffnet das Modal zum Bewerbungen zuordnen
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
        # Speichert die zugeordnete Bewerbung mit einer info.json
        if not n_clicks or not name:
            raise PreventUpdate
        return save_assignment(data_path, name, status, applied_on, refresh)

    @app.callback(
        Output(NEW_MODAL_ID, "opened"),
        Output(NEW_NAME_ID, "value"),
        Output(NEW_LINK_ID, "value"),
        Output(NEW_FOCUS_ID, "value"),
        Output(NEW_NAME_ID, "error"),
        Output(NEW_LINK_ID, "error"),
        Output(NEW_ERROR_ID, "children"),
        Input(NEW_BUTTON_ID, "n_clicks"),
        prevent_initial_call=True,
    )
    def open_new_modal(_n_clicks):
        # Öffnet ein Modal für eine neue Bewerbung
        return prepare_new_application()

    @app.callback(
        Output(NEW_MODAL_ID, "opened", allow_duplicate=True),
        Output(BOARD_REFRESH_ID, "data", allow_duplicate=True),
        Output(NEW_NAME_ID, "error", allow_duplicate=True),
        Output(NEW_LINK_ID, "error", allow_duplicate=True),
        Output(NEW_ERROR_ID, "children", allow_duplicate=True),
        Input(NEW_SAVE_ID, "n_clicks"),
        State(NEW_NAME_ID, "value"),
        State(NEW_LINK_ID, "value"),
        State(NEW_FOCUS_ID, "value"),
        State(BOARD_REFRESH_ID, "data"),
        prevent_initial_call=True,
    )
    def save_new_modal(n_clicks, name, link, focus, refresh):
        # Speichert einen neuen Bewerbungsordner mit Eingaben aus dem Modal
        if not n_clicks:
            raise PreventUpdate
        return save_new_application(data_path, name, link, focus, refresh, date.today())
