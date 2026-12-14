# Bewerbungsverwaltung

Eine kleine, lokal laufende Dash-App zum Verwalten von Bewerbungen. Jede Bewerbung ist ein
eigener Ordner mit Lebenslauf, Anschreiben und einer `info.json`. Die App zeigt alle
Bewerbungen nach Status gruppiert an und legt auf Knopfdruck neue aus einer Vorlage an.

Das Projekt ist zugleich eine Übung in bewusstem Agentic Coding: Es entsteht in kleinen,
abgesprochenen Schritten mit Claude Code. Die Schritte stehen in [PLAN.md](PLAN.md), die
Regeln für die Zusammenarbeit in [CLAUDE.md](CLAUDE.md).

## Funktionen

- **Board mit drei Spalten:** geplant, versendet und archiviert/sonstige, innerhalb jeder
  Spalte nach Priorität sortiert
- **Aufklappbare Karten** mit Status, Datum und Link zur Stellenanzeige
- **Bestehende Ordner zuordnen:** Bewerbungen ohne `info.json` erscheinen grün und bekommen
  Status und Datum direkt in der App
- **Neue Bewerbung anlegen:** CV und Anschreiben werden aus der Vorlage für den gewählten
  Schwerpunkt (Physik oder Software) kopiert
- **Arbeitskopie:** Mit `--copy` bleibt der Originalordner unverändert

Als Nächstes geplant: Bewerbungen in der App bearbeiten und ihren Ordner im Dateimanager öffnen.

## Installation

Benötigt wird Python 3.14 oder neuer.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Unter Windows wird die Umgebung mit `.venv\Scripts\activate` aktiviert.

## Start

```bash
python launch_app.py <datenordner>
```

Zum Ausprobieren liegen fiktive Bewerbungen in `test_data/`:

```bash
python launch_app.py test_data --copy
```

Danach ist die App unter <http://127.0.0.1:8050> erreichbar. Mit `--copy` arbeitet sie auf einer
temporären Kopie, die beim Beenden (Strg+C) samt allen Änderungen gelöscht wird. Ohne `--copy`
schreibt sie direkt in den angegebenen Ordner.

Die Icons werden zur Laufzeit aus dem Internet geladen. Ohne Verbindung fehlen sie, die App
funktioniert trotzdem.

## Datenordner

Echte Bewerbungsdaten gehören nicht ins Repo, sondern in einen Ordner außerhalb:

```
datenordner/
├── _vorlagen/
│   ├── Physik/
│   │   ├── CV.tex
│   │   └── Anschreiben.tex
│   └── Software/
│       ├── CV.tex
│       └── Anschreiben.tex
└── Beispiel-GmbH/
    ├── info.json
    ├── CV.tex
    ├── CV.pdf
    ├── Anschreiben.tex
    ├── Anschreiben.pdf
    ├── foto_platzhalter.png
    └── notizen.md
```

- Ein Unterordner gilt als Bewerbung, sobald er eine `CV.tex` enthält. Alle anderen Dateien
  sind für die Anzeige optional.
- `_vorlagen/` wird nur zum Anlegen neuer Bewerbungen gebraucht.
- Die App kopiert beim Anlegen nur die `.tex`-Dateien. PDFs erzeugt sie nicht.

### info.json

```json
{
  "status": "geplant",
  "applied_on": "11.10.2026",
  "link": "dummy-link123.com",
  "priority": 2,
  "focus": "Physik"
}
```

| Feld | Bedeutung |
| --- | --- |
| `status` | `geplant`, `versendet` oder `archiviert`; eigene Werte landen unter archiviert/sonstige |
| `applied_on` | Datum als TT.MM.JJJJ; beim Anlegen in der App das aktuelle Datum |
| `link` | Link zur Stellenanzeige |
| `priority` | Zahl, 1 steht oben; ohne Angabe steht die Karte unten. Bisher nur direkt in der Datei änderbar |
| `focus` | Schwerpunkt der verwendeten Vorlage, wird beim Anlegen in der App gesetzt |

## Projektstruktur

| Pfad | Inhalt |
| --- | --- |
| `launch_app.py` | Startbefehl, Arbeitskopie, Aufbau der App |
| `layout.py` | Oberfläche |
| `callbacks.py` | Callbacks und Prüfung der Eingaben |
| `utils/storage.py` | Speicherschicht: alle Lese- und Schreibzugriffe auf Bewerbungsdaten |
| `utils/applications.py` | Gruppierung und Sortierung der Bewerbungen |
| `tests/` | Tests mit pytest |
| `test_data/` | Fiktive Bewerbungen und Vorlagen |

Layout und Callbacks greifen nur über die Speicherschicht auf Bewerbungsdaten zu. Das erleichtert
einen späteren Wechsel auf eine Datenbank.

## Entwicklung

```bash
pytest
ruff check .
ruff format .
```
