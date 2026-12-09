from pathlib import Path

import dash_mantine_components as dmc

APP_TITLE = "Bewerbungsverwaltung"


def create_layout(data_path: str | Path) -> dmc.MantineProvider:
    # Layout der App erstellen
    return dmc.MantineProvider(
        dmc.Container(
            [
                dmc.Title(APP_TITLE, order=1),
                dmc.Text(f"Datenordner: {data_path}", c="dimmed"),
            ],
            size="lg",
            py="md",
        )
    )
