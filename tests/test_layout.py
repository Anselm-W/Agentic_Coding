from pathlib import Path

import dash_mantine_components as dmc
import pytest
from dash import html
from dash_iconify import DashIconify

from layout import (
    APP_TITLE,
    ASSIGN_BUTTON_TYPE,
    ASSIGN_DATE_ID,
    ASSIGN_MODAL_ID,
    ASSIGN_STATUS_ID,
    BOARD_ID,
    COPY_BADGE_ID,
    COPY_BADGE_TEXT,
    COPY_NOTICE,
    MISSING_VALUE,
    NEW_BUTTON_ID,
    NEW_FOCUS_ID,
    NEW_LINK_ID,
    NEW_MODAL_ID,
    NEW_NAME_ID,
    UNASSIGNED_ICON,
    create_application_card,
    create_board,
    create_group_column,
    create_layout,
    normalize_link,
)
from utils.applications import (
    FOCUS_OPTIONS,
    GROUPS,
    PLANNED,
    SENT,
    STATUS_OPTIONS,
    group_by_status,
)

TEST_DATA = Path(__file__).parent.parent / "test_data"


def find_all(component, component_type) -> list:
    # KOMMENTAR
    found = [component] if isinstance(component, component_type) else []
    children = getattr(component, "children", None)
    if children is None or isinstance(children, str):
        return found
    if not isinstance(children, list):
        children = [children]
    for child in children:
        found += find_all(child, component_type)
    return found


def test_create_layout_returns_mantine_provider():
    # KOMMENTAR
    assert isinstance(create_layout(TEST_DATA), dmc.MantineProvider)


def test_create_layout_contains_title_and_path():
    # KOMMENTAR
    layout_text = str(create_layout(TEST_DATA))
    assert APP_TITLE in layout_text
    assert str(TEST_DATA) in layout_text


def test_create_layout_without_copy_has_no_copy_notice():
    # KOMMENTAR
    layout = create_layout(TEST_DATA)
    assert find_all(layout, dmc.Badge) == []
    assert COPY_NOTICE not in str(layout)


def test_create_layout_with_copy_shows_badge_notice_and_original_path():
    # KOMMENTAR
    layout = create_layout("/tmp/bewerbungen_kopie_xyz/test_data", copy_of=TEST_DATA)
    layout_text = str(layout)
    badges = find_all(layout, dmc.Badge)
    assert [badge.id for badge in badges] == [COPY_BADGE_ID]
    assert badges[0].children == COPY_BADGE_TEXT
    assert COPY_NOTICE in layout_text
    assert f"Datenordner: {TEST_DATA}" in layout_text
    assert "bewerbungen_kopie_xyz" not in layout_text


def test_create_application_card_shows_name():
    # KOMMENTAR
    card = create_application_card({"name": "Muster-AG", "status": "versendet"})
    assert isinstance(card, dmc.Card)
    assert find_all(card, dmc.Text)[0].children == "Muster-AG"


def test_create_group_column_has_title_and_one_card_per_application():
    # KOMMENTAR
    applications = [{"name": "Firma-A"}, {"name": "Firma-B"}]
    column = create_group_column(SENT, applications)
    titles = [title.children for title in find_all(column, dmc.Title)]
    cards = find_all(column, dmc.Card)
    assert titles == [SENT.title()]
    assert len(cards) == len(applications)


def test_create_group_column_without_applications_has_no_cards():
    # KOMMENTAR
    assert find_all(create_group_column(PLANNED, []), dmc.Card) == []


def test_create_board_shows_all_dummy_applications():
    # KOMMENTAR
    board = create_board(group_by_status(TEST_DATA))
    card_names = sorted(
        find_all(card, dmc.Text)[0].children for card in find_all(board, dmc.Card)
    )
    assert card_names == [
        "Beispiel-GmbH",
        "Fiktiv-Software-KG",
        "Muster-AG",
        "Neustart-Technik-UG",
        "Platzhalter-Solutions",
    ]


def test_create_board_has_three_columns_even_with_missing_groups():
    # KOMMENTAR
    board = create_board({SENT: [{"name": "Muster-AG"}]})
    assert isinstance(board, dmc.SimpleGrid)
    assert len(board.children) == len(GROUPS)
    titles = [title.children for title in find_all(board, dmc.Title)]
    assert titles == [group.title() for group in GROUPS]


def test_create_layout_has_empty_board_container():
    # KOMMENTAR
    layout = create_layout(TEST_DATA)
    boards = [div for div in find_all(layout, html.Div) if div.id == BOARD_ID]
    assert len(boards) == 1
    assert boards[0].children is None
    assert find_all(layout, dmc.Card) == []


def test_unassigned_card_is_green_with_action_icon():
    # KOMMENTAR
    card = create_application_card({"name": "Neu-GmbH", "unassigned": True})
    icons = find_all(card, dmc.ActionIcon)
    assert card.bg.startswith("green")
    assert [text.children for text in find_all(card, dmc.Text)] == ["Neu-GmbH"]
    assert len(icons) == 1
    assert icons[0].id == {"type": ASSIGN_BUTTON_TYPE, "name": "Neu-GmbH"}
    assert find_all(icons[0], DashIconify)[0].icon == UNASSIGNED_ICON


def test_assigned_card_has_no_action_icon():
    # KOMMENTAR
    card = create_application_card({"name": "Muster-AG", "status": "versendet"})
    assert find_all(card, dmc.ActionIcon) == []


def test_create_layout_has_closed_modal_with_required_fields():
    # KOMMENTAR
    layout = create_layout(TEST_DATA)
    modals = find_all(layout, dmc.Modal)
    status_inputs = find_all(layout, dmc.Autocomplete)
    date_inputs = find_all(layout, dmc.DatePickerInput)
    assert [modal.id for modal in modals] == [ASSIGN_MODAL_ID, NEW_MODAL_ID]
    assert all(modal.opened is False for modal in modals)
    assert [status.id for status in status_inputs] == [ASSIGN_STATUS_ID]
    assert status_inputs[0].required is True
    assert status_inputs[0].data == list(STATUS_OPTIONS)
    assert [date_input.id for date_input in date_inputs] == [ASSIGN_DATE_ID]
    assert date_inputs[0].required is True


def detail_rows(card) -> list:
    # KOMMENTAR
    panel = find_all(card, dmc.AccordionPanel)[0]
    return [row.children for row in find_all(panel, dmc.Text)]


def test_assigned_card_has_accordion_with_one_item():
    # KOMMENTAR
    card = create_application_card({"name": "Muster-AG", "status": "versendet"})
    items = find_all(card, dmc.AccordionItem)
    controls = find_all(card, dmc.AccordionControl)
    assert len(find_all(card, dmc.Accordion)) == 1
    assert len(items) == 1
    assert items[0].value == "Muster-AG"
    assert find_all(controls[0], dmc.Text)[0].children == "Muster-AG"


def test_assigned_card_panel_shows_status_date_and_link():
    # KOMMENTAR
    card = create_application_card(
        {
            "name": "Muster-AG",
            "status": "versendet",
            "applied_on": "02.11.2026",
            "link": "muster-ag-jobs.example",
        }
    )
    rows = detail_rows(card)
    anchors = find_all(card, dmc.Anchor)
    assert rows[0] == ["Status: ", "versendet"]
    assert rows[1] == ["Datum: ", "02.11.2026"]
    assert rows[2][0] == "Link: "
    assert len(anchors) == 1
    assert anchors[0].children == "muster-ag-jobs.example"
    assert anchors[0].href == "https://muster-ag-jobs.example"
    assert anchors[0].target == "_blank"


@pytest.mark.parametrize(
    ("link", "expected"),
    [
        ("muster.example", "https://muster.example"),
        ("www.muster.example/job?id=1", "https://www.muster.example/job?id=1"),
        ("http://muster.example", "http://muster.example"),
        ("https://muster.example", "https://muster.example"),
        ("HTTPS://muster.example", "HTTPS://muster.example"),
    ],
)
def test_normalize_link(link, expected):
    # KOMMENTAR
    assert normalize_link(link) == expected


def test_assigned_card_without_link_shows_dash():
    # KOMMENTAR
    card = create_application_card(
        {"name": "Neustart-Technik-UG", "status": "geplant", "applied_on": "14.12.2026"}
    )
    assert detail_rows(card)[2] == ["Link: ", MISSING_VALUE]
    assert find_all(card, dmc.Anchor) == []


def test_assigned_card_without_any_fields_shows_dashes():
    # KOMMENTAR
    card = create_application_card({"name": "Leer-GmbH", "link": ""})
    assert detail_rows(card) == [
        ["Status: ", MISSING_VALUE],
        ["Datum: ", MISSING_VALUE],
        ["Link: ", MISSING_VALUE],
    ]


def test_unassigned_card_has_no_accordion():
    # KOMMENTAR
    card = create_application_card({"name": "Neu-GmbH", "unassigned": True})
    assert find_all(card, dmc.Accordion) == []
    assert find_all(card, dmc.AccordionItem) == []


def test_create_layout_has_new_application_button():
    # KOMMENTAR
    buttons = find_all(create_layout(TEST_DATA), dmc.Button)
    assert NEW_BUTTON_ID in [button.id for button in buttons]


def test_new_modal_has_required_name_and_link():
    # KOMMENTAR
    inputs = {
        text_input.id: text_input
        for text_input in find_all(create_layout(TEST_DATA), dmc.TextInput)
    }
    assert set(inputs) == {NEW_NAME_ID, NEW_LINK_ID}
    assert all(text_input.required is True for text_input in inputs.values())


def test_new_modal_focus_defaults_to_first_option():
    # KOMMENTAR
    controls = find_all(create_layout(TEST_DATA), dmc.SegmentedControl)
    assert [control.id for control in controls] == [NEW_FOCUS_ID]
    assert controls[0].data == list(FOCUS_OPTIONS)
    assert controls[0].value == FOCUS_OPTIONS[0]
