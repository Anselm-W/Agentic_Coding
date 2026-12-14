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

## Step 5
Tests für group_by_status und das neue Layout
drei weitere Dummy-Bewerbungen in test_data/ anlegen (Status versendet und archiviert)
test_list_applications_finds_dummy an die neuen Dummys anpassen

## Step 6
Bewerbungen ohne info.json erkennen und über die App zuordnen
dash-iconify in requirements.txt aufnehmen (mit gepinnter Version) und in .venv installieren (User)
storage.py: has_info(base_path, name) und save_info(base_path, name, info), erster Schreibzugriff
group_by_status: Ordner ohne info.json stürzen nicht mehr ab, sondern landen in "archiviert/sonstige"
und werden als nicht zugeordnet markiert, z. B. mit {"name": ..., "unassigned": True}
layout.py: nicht zugeordnete Bewerbungen als grüne dmc.Card mit dmc.ActionIcon
und DashIconify-Icon "fluent-mdl2:alert-settings"
Klick auf das ActionIcon öffnet ein dmc.Modal mit Status (dmc.Autocomplete) und Datum (dmc.DatePickerInput)
Status: Vorschläge geplant, versendet, archiviert, eigene Werte erlaubt (landen in "archiviert/sonstige"),
Leerzeichen am Rand werden entfernt
(dmc.Select mit creatable gibt es seit dmc 0.14 nicht mehr)
Datum ist beim Öffnen mit dem heutigen Datum vorbelegt
Status und Datum sind Pflichtfelder, Datum wird als TT.MM.JJJJ gespeichert
Speichern schreibt die info.json über save_info
list_applications: nur Unterordner mit CV.tex gelten als Bewerbung, alle anderen Ordner werden ignoriert
Cv.tex und Cv.pdf in test_data/ und CLAUDE.md auf CV.tex und CV.pdf umbenannt
Board wird nicht mehr nur beim Start gebaut: create_layout liefert das Gerüst mit leerem Board-Container,
ein Callback rendert das Board, beim Start und nach jedem Speichern
callbacks.py im Root für alle Callbacks
test_data/: weitere Dummy-Bewerbung ohne info.json anlegen
Tests: has_info und save_info (mit tmp_path), nicht zugeordnete Bewerbungen in group_by_status,
grüne Karte im Layout, Speicher-Callback, eigener Status, vorbelegtes Datum,
Ordner ohne CV.tex werden ignoriert
bestehende Tests an den neuen Dummy anpassen
ruff check und ruff format
App im Browser prüfen (User)

## Step 7
Karten aufklappbar machen, nur lesend, über dmc.Accordion statt eigenem Klick-Callback
layout.py: jede zugeordnete Bewerbung bleibt eine dmc.Card, darin ein dmc.Accordion mit genau einem
dmc.AccordionItem (value=name), jede Karte klappt unabhängig auf
dmc.AccordionControl zeigt den Namen, dmc.AccordionPanel zeigt Status, Datum und einen klickbaren Link
zur Stellenanzeige (dmc.Anchor, öffnet in neuem Tab)
Abstände und Trennlinie des Accordions so anpassen, dass zugeordnete und grüne Karten gleich hoch sind
Links ohne http:// oder https:// bekommen https:// vorangestellt, sonst wären sie relativ zur App
fehlende Felder (z. B. kein Link nach dem Zuordnen in Step 6) werden als "–" angezeigt, kein Absturz
nicht zugeordnete Karten bleiben wie in Step 6 (grüne dmc.Card mit ActionIcon, ohne Accordion)
create_group_column und create_board bleiben unverändert
keine neuen Callbacks: Auf- und Zuklappen übernimmt Mantine, aufgeklappt bleibt beim Neu-Rendern
des Boards nicht erhalten
Tests: Karte enthält ein Accordion mit genau einem Item, Inhalt des Panels (Status, Datum, Link mit Ziel
und neuem Tab), https:// wird ergänzt, fehlende Felder, nicht zugeordnete Karten ohne Accordion
bestehende Layout-Tests nur anpassen, wo sie am neuen Karteninhalt scheitern
ruff check und ruff format
App im Browser prüfen (User)

## Step 8
Startoption --copy: App arbeitet auf einer temporären Kopie des Datenordners, das Original bleibt unverändert
launch_app.py: --copy per argparse (store_true), Kopie über tempfile.TemporaryDirectory und shutil.copytree,
keine neuen Abhängigkeiten
temporärer Ordner wird beim normalen Beenden automatisch gelöscht
optisch: Hintergrund und Rahmen damit die App etwas professioneller wirkt
Oberfläche zeigt an, dass auf einer Kopie gearbeitet wird
Tests: Einlesen von --copy, Kopie ist vollständig, Änderungen an der Kopie lassen das Original unverändert
ruff check und ruff format
App im Browser prüfen (User)

## Step 9 (vorgemerkt)
Status einer Bewerbung über die Karte ändern, Karte wandert danach in die passende Spalte
Modal und save_info aus Step 6 wiederverwenden
