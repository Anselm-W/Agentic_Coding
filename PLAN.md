## Step 1
Dummy-Bewerbung in test_data/ anlegen, die auf Git landen kann zum testen.
info.json mit : {"status": "geplant", "applied_on": "11.10.2026", "link": "dummy-link123.com", "priority": 2}
requirements.txt zusammen mit user anlegen
gitignore pflegen
git repo anlegen und erste Schritte committen - user macht das

## Step 2
unterordner "utils" für hilfs skripe anlegen, storage.py anlegen
storage.py mit list_applications, load_info, load_notes
tests unterordner anlegen und test_storage.py reinpacken
zusammen test_storage.py schreiben


## Step 3
launch_app.py im Root anlegen: Datenpfad per argparse einlesen, Dash-App bauen und starten
App läuft mit debug=False und use_reloader=False
layout.py im Root anlegen mit create_layout(): MantineProvider mit Titel "Bewerbungsverwaltung" und Anzeige des gewählten Datenordners
noch keine Callbacks, kein Laden von Bewerbungsdaten
tests/test_layout.py: Smoke-Test für create_layout()
tests/test_launch_app.py: Tests für das Einlesen der Argumente
ruff check und ruff format über alle Dateien laufen lassen
App manuell starten und im Browser prüfen (User)
