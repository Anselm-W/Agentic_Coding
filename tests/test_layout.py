from pathlib import Path

import dash_mantine_components as dmc

from layout import (
    APP_TITLE,
    create_application_card,
    create_group_column,
    create_layout,
)
from utils.applications import GROUPS, PLANNED, SENT, group_by_status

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
    assert isinstance(create_layout(TEST_DATA, {}), dmc.MantineProvider)


def test_create_layout_contains_title_and_path():
    # KOMMENTAR
    layout_text = str(create_layout(TEST_DATA, {}))
    assert APP_TITLE in layout_text
    assert str(TEST_DATA) in layout_text


def test_create_application_card_shows_name():
    # KOMMENTAR
    card = create_application_card({"name": "Muster-AG", "status": "versendet"})
    assert isinstance(card, dmc.Card)
    assert [text.children for text in find_all(card, dmc.Text)] == ["Muster-AG"]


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


def test_create_layout_shows_all_dummy_applications():
    # KOMMENTAR
    layout = create_layout(TEST_DATA, group_by_status(TEST_DATA))
    card_names = sorted(
        text.children
        for card in find_all(layout, dmc.Card)
        for text in find_all(card, dmc.Text)
    )
    assert card_names == [
        "Beispiel-GmbH",
        "Fiktiv-Software-KG",
        "Muster-AG",
        "Platzhalter-Solutions",
    ]


def test_create_layout_has_three_columns_even_with_missing_groups():
    # KOMMENTAR
    layout = create_layout(TEST_DATA, {SENT: [{"name": "Muster-AG"}]})
    grids = find_all(layout, dmc.SimpleGrid)
    assert len(grids) == 1
    assert len(grids[0].children) == len(GROUPS)
    titles = [title.children for title in find_all(grids[0], dmc.Title)]
    assert titles == [group.title() for group in GROUPS]
