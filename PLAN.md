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

## Step 4
utils/applications.py anlegen mit group_by_status(base_path): lädt alle Bewerbungen über storage.py
und gibt sie gruppiert zurück, {"geplant": [...], "versendet": [...], "archiviert/sonstige": [...]}
"archiviert/sonstige" enthält den Status "archiviert" und alle unbekannten Status
innerhalb jeder Gruppe nach priority aufsteigend sortieren (1 oben)
create_layout(data_path, applications) bekommt zusätzlich die gruppierten Bewerbungen, launch_app.py lädt sie beim Start
bestehende Tests aus Step 3 nur an die neue Signatur anpassen, damit sie wieder laufen
layout.py: dmc.SimpleGrid mit 3 Spalten, links geplant (blau), Mitte versendet (gelb), rechts archiviert/sonstige (grau)
pro Bewerbung eine dmc.Card nur mit dem Namen als Titel (Aufklappen kommt später)
bewusst keine Tests, die kommen in Step 5
ruff check und ruff format
App im Browser prüfen (User)

## Step 5 (vorgemerkt)
Tests für group_by_status und das neue Layout
zwei weitere Dummy-Bewerbungen in test_data/ anlegen (Status versendet und archiviert)
test_list_applications_finds_dummy an die neuen Dummys anpassen
