from pathlib import Path

import dash_mantine_components as dmc

from utils.applications import GROUPS, OTHER, PLANNED, SENT

APP_TITLE = "Bewerbungsverwaltung"
GROUP_COLORS = {PLANNED: "blue", SENT: "yellow", OTHER: "gray"}


def create_application_card(application: dict) -> dmc.Card:
    # dmc.Card für eine Bewerbung erstellen
    return dmc.Card(
        dmc.Text(application["name"], fw=500),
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
        radius="md",
    )


def create_layout(
    data_path: str | Path, applications: dict[str, list[dict]]
) -> dmc.MantineProvider:
    # Layout der App erstellen
    return dmc.MantineProvider(
        dmc.Container(
            [
                dmc.Title(APP_TITLE, order=1),
                dmc.Text(f"Datenordner: {data_path}", c="dimmed", mb="md"),
                dmc.SimpleGrid(
                    [
                        create_group_column(group, applications.get(group, []))
                        for group in GROUPS
                    ],
                    cols=3,
                ),
            ],
            size="lg",
            py="md",
        )
    )
