from pathlib import Path

import dash_mantine_components as dmc
from dash import dcc, html
from dash_iconify import DashIconify

from utils.applications import (
    FOCUS_OPTIONS,
    GROUPS,
    OTHER,
    PLANNED,
    SENT,
    STATUS_OPTIONS,
)

APP_TITLE = "Bewerbungsverwaltung"
GROUP_COLORS = {PLANNED: "blue", SENT: "yellow", OTHER: "gray"}
UNASSIGNED_COLOR = "green"
UNASSIGNED_ICON = "fluent-mdl2:alert-settings"
ASSIGN_BUTTON_TYPE = "assign-button"
BOARD_ID = "board"
BOARD_REFRESH_ID = "board-refresh"
ASSIGN_MODAL_ID = "assign-modal"
ASSIGN_NAME_ID = "assign-name"
ASSIGN_STATUS_ID = "assign-status"
ASSIGN_DATE_ID = "assign-date"
ASSIGN_SAVE_ID = "assign-save"
NEW_BUTTON_ID = "new-button"
NEW_BUTTON_ICON = "tabler:plus"
NEW_MODAL_ID = "new-modal"
NEW_NAME_ID = "new-name"
NEW_LINK_ID = "new-link"
NEW_FOCUS_ID = "new-focus"
NEW_ERROR_ID = "new-error"
NEW_SAVE_ID = "new-save"
PAGE_BACKGROUND = "gray.2"
COPY_COLOR = "orange"
COPY_BADGE_ID = "copy-badge"
COPY_BADGE_TEXT = "Arbeitskopie"
COPY_NOTICE = (
    "Änderungen landen in einer temporären Kopie und werden beim Beenden verworfen."
)
MISSING_VALUE = "–"
LINK_SCHEMES = ("http://", "https://")
ACCORDION_STYLES = {
    "item": {"borderBottom": "none"},
    "control": {
        "paddingInline": 0,
        "minHeight": "calc(1.75rem * var(--mantine-scale))",
    },
    "label": {"paddingBlock": 0},
    "content": {"paddingInline": 0, "paddingBottom": 0},
}


def create_application_card(application: dict) -> dmc.Card:
    # dmc.Card für eine Bewerbung erstellen
    if application.get("unassigned"):
        return create_unassigned_card(application["name"])
    return create_assigned_card(application)


def create_assigned_card(application: dict) -> dmc.Card:
    # KOMMENTAR
    name = application["name"]
    return dmc.Card(
        dmc.Accordion(
            dmc.AccordionItem(
                [
                    dmc.AccordionControl(dmc.Text(name, fw=500)),
                    dmc.AccordionPanel(create_application_details(application)),
                ],
                value=name,
            ),
            styles=ACCORDION_STYLES,
        ),
        withBorder=True,
        shadow="sm",
        radius="md",
        padding="sm",
    )


def create_application_details(application: dict) -> dmc.Stack:
    # KOMMENTAR
    return dmc.Stack(
        [
            create_detail_row("Status", application.get("status") or MISSING_VALUE),
            create_detail_row("Datum", application.get("applied_on") or MISSING_VALUE),
            create_detail_row("Link", create_link(application.get("link"))),
        ],
        gap=4,
    )


def create_detail_row(label: str, value) -> dmc.Text:
    # KOMMENTAR
    return dmc.Text([f"{label}: ", value], size="sm")


def create_link(link: str | None) -> dmc.Anchor | str:
    # KOMMENTAR
    if not link:
        return MISSING_VALUE
    return dmc.Anchor(link, href=normalize_link(link), target="_blank", size="sm")


def normalize_link(link: str) -> str:
    # KOMMENTAR
    if link.lower().startswith(LINK_SCHEMES):
        return link
    return f"https://{link}"


def create_unassigned_card(name: str) -> dmc.Card:
    # KOMMENTAR
    return dmc.Card(
        dmc.Group(
            [
                dmc.Text(name, fw=500),
                dmc.ActionIcon(
                    DashIconify(icon=UNASSIGNED_ICON, width=20),
                    id={"type": ASSIGN_BUTTON_TYPE, "name": name},
                    color=UNASSIGNED_COLOR,
                    variant="filled",
                ),
            ],
            justify="space-between",
            wrap="nowrap",
        ),
        bg=f"{UNASSIGNED_COLOR}.2",
        withBorder=True,
        shadow="sm",
        radius="md",
        padding="sm",
    )


def create_group_column(group: str, applications: list[dict]) -> dmc.Paper:
    # Spalten für Geplant, Versendet und Sonstige erstellen und mit Karten füllen
    color = GROUP_COLORS[group]
    return dmc.Paper(
        dmc.Stack(
            [dmc.Title(group.title(), order=3, c=f"{color}.8")]
            + [create_application_card(app) for app in applications],
            gap="sm",
        ),
        bg=f"{color}.1",
        p="md",
        radius=0,
        withBorder=True,
    )


def create_board(applications: dict[str, list[dict]]) -> dmc.SimpleGrid:
    # KOMMENTAR
    return dmc.SimpleGrid(
        [create_group_column(group, applications.get(group, [])) for group in GROUPS],
        cols=3,
    )


def create_assign_modal() -> dmc.Modal:
    # KOMMENTAR
    return dmc.Modal(
        dmc.Stack(
            [
                dmc.Autocomplete(
                    id=ASSIGN_STATUS_ID,
                    label="Status",
                    data=list(STATUS_OPTIONS),
                    required=True,
                ),
                dmc.DatePickerInput(
                    id=ASSIGN_DATE_ID,
                    label="Datum",
                    valueFormat="DD.MM.YYYY",
                    required=True,
                ),
                dmc.Button("Speichern", id=ASSIGN_SAVE_ID),
            ],
            gap="md",
        ),
        id=ASSIGN_MODAL_ID,
        title="Bewerbung zuordnen",
        opened=False,
    )


def create_new_modal() -> dmc.Modal:
    # KOMMENTAR
    return dmc.Modal(
        dmc.Stack(
            [
                dmc.TextInput(id=NEW_NAME_ID, label="Name", required=True),
                dmc.TextInput(
                    id=NEW_LINK_ID, label="Link zur Stellenanzeige", required=True
                ),
                dmc.Stack(
                    [
                        dmc.Text("Schwerpunkt", size="sm", fw=500),
                        dmc.SegmentedControl(
                            id=NEW_FOCUS_ID,
                            data=list(FOCUS_OPTIONS),
                            value=FOCUS_OPTIONS[0],
                            fullWidth=True,
                        ),
                    ],
                    gap=4,
                ),
                dmc.Text(id=NEW_ERROR_ID, c="red", size="sm"),
                dmc.Button("Speichern", id=NEW_SAVE_ID),
            ],
            gap="md",
        ),
        id=NEW_MODAL_ID,
        title="Neue Bewerbung",
        opened=False,
    )


def create_header(data_path: str | Path, copy_of: str | Path | None) -> dmc.Group:
    # KOMMENTAR
    title_row = [dmc.Title(APP_TITLE, order=1)]
    lines = [dmc.Text(f"Datenordner: {copy_of or data_path}", c="dimmed")]
    if copy_of is not None:
        title_row.append(
            dmc.Badge(COPY_BADGE_TEXT, id=COPY_BADGE_ID, color=COPY_COLOR, size="lg")
        )
        lines.append(dmc.Text(COPY_NOTICE, c=f"{COPY_COLOR}.8", size="sm"))
    return dmc.Group(
        [
            dmc.Stack([dmc.Group(title_row, gap="md"), *lines], gap=4),
            dmc.Button(
                "Neue Bewerbung",
                id=NEW_BUTTON_ID,
                leftSection=DashIconify(icon=NEW_BUTTON_ICON, width=18),
            ),
        ],
        justify="space-between",
        align="flex-start",
        wrap="nowrap",
    )


def create_layout(
    data_path: str | Path, copy_of: str | Path | None = None
) -> dmc.MantineProvider:
    # Layout der App erstellen
    return dmc.MantineProvider(
        dmc.Box(
            dmc.Container(
                dmc.Paper(
                    [
                        create_header(data_path, copy_of),
                        dmc.Divider(my="md"),
                        html.Div(id=BOARD_ID),
                        create_assign_modal(),
                        create_new_modal(),
                        dcc.Store(id=BOARD_REFRESH_ID, data=0),
                        dcc.Store(id=ASSIGN_NAME_ID),
                    ],
                    withBorder=True,
                    shadow="md",
                    radius=0,
                    p="xl",
                ),
                size="lg",
            ),
            bg=PAGE_BACKGROUND,
            mih="100vh",
            py="xl",
        )
    )
