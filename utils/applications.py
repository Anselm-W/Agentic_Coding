from pathlib import Path

from utils.storage import has_info, list_applications, load_info

PLANNED = "geplant"
SENT = "versendet"
OTHER = "archiviert/sonstige"
GROUPS = (PLANNED, SENT, OTHER)
ARCHIVED = "archiviert"
STATUS_OPTIONS = (PLANNED, SENT, ARCHIVED)
FOCUS_OPTIONS = ("Physik", "Software")


def group_by_status(base_path: str | Path) -> dict[str, list[dict]]:
    # Gruppiert die Bewerbungen nach Status
    groups = {group: [] for group in GROUPS}
    for name in list_applications(base_path):
        if not has_info(base_path, name):
            # KOMMENTAR
            groups[OTHER].append({"name": name, "unassigned": True})
            continue
        info = load_info(base_path, name)
        status = info.get("status")
        group = status if status in (PLANNED, SENT) else OTHER
        groups[group].append({"name": name, **info})
    # Sortiert die Gruppen nach Priority
    for applications in groups.values():
        applications.sort(key=lambda app: app.get("priority", float("inf")))
    return groups
