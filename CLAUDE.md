# Bewerbungsverwaltung (Dash)

## Ziel
Bewusstes Agentic Coding einer kleinen Python-Dash-App zum Verwalten von Bewerbungen.
Der aktuelle Plan steht in PLAN.md und wird zu Beginn jeder Session gelesen.

## Stack
- Python, Dash mit Dash-Mantine-Components
- Abhängigkeiten in requirements.txt, virtuelle Umgebung in .venv
- Tests: pytest
- Linting und Formatierung: ruff
- Später evtl. Wechsel der Datenhaltung auf SQL/MongoDB

## Datenhaltung
- Die Bewerbungsdaten liegen in einem Ordner außerhalb dieses Repos. Der Pfad wird bei
  jedem Start der App ausgewählt. Niemals echte Bewerbungsdaten ins Repo legen, es liegt eine Dummy-Bewerbung drin.
- Pro Bewerbung ein Unterordner mit:
  info.json (Randinfos wie Bewerbungsstatus), Cv.tex, Anschreiben.tex, Cv.pdf,
  Anschreiben.pdf, foto_platzhalter.png, notizen.md
- Alle Lese- und Schreibzugriffe laufen über eine eigene Speicherschicht. Layout und
  Callbacks greifen nie direkt auf Dateien zu (erleichtert den späteren Wechsel auf eine DB).

## Code
- Funktionen thematisch auf mehrere .py-Dateien aufteilen (z. B. Speicherschicht, Layout, Callbacks).
- Start: python launch_app.py <datenordner> (z. B. python launch_app.py test_data)
- Sprache: Oberfläche, Doku und Antworten auf Deutsch. Variablen- und Funktionsnamen: Englisch

## Arbeitsweise
- PLAN.md Schritt für Schritt abarbeiten. Erst zum nächsten Schritt, wenn der aktuelle
  abgeschlossen und abgesprochen ist.
- Kleine Schritte, nichts unabgesprochen entwickeln, keine neuen Abhängigkeiten ohne Rückfrage.
- Keine Kommentare in den Code schreiben. Stattdessen an passenden Stellen den Platzhalter
  `# KOMMENTAR` setzen (mit Leerzeichen, damit ruff format nichts ändert), der User trägt die Kommentare selbst ein.
- Git macht ausschließlich der User: Claude führt keine git-Befehle aus.

## Vorwissen des Users
- Python, Dash und CSS: sehr vertraut, Grundlagen nicht erklären.
- Testing (pytest) und ruff: neu. Hier erklären, was getestet wird und warum.