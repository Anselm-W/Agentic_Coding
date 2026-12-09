from pathlib import Path

import dash_mantine_components as dmc

from layout import APP_TITLE, create_layout

TEST_DATA = Path(__file__).parent.parent / "test_data"


def test_create_layout_returns_mantine_provider():
    # KOMMENTAR
    assert isinstance(create_layout(TEST_DATA), dmc.MantineProvider)


def test_create_layout_contains_title_and_path():
    # KOMMENTAR
    layout_text = str(create_layout(TEST_DATA))
    assert APP_TITLE in layout_text
    assert str(TEST_DATA) in layout_text
