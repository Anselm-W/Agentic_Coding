import argparse
import shutil
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from dash import Dash, _dash_renderer

from callbacks import register_callbacks
from layout import APP_TITLE, create_layout

TEMP_PREFIX = "bewerbungen_kopie_"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    # Parser um Dateipfad aus Startbefehl zu nehmen
    parser = argparse.ArgumentParser(description=APP_TITLE)
    parser.add_argument("data_path", type=Path, help="Ordner mit den Bewerbungen")
    parser.add_argument(
        "--copy",
        action="store_true",
        help="auf einer temporären Kopie arbeiten, das Original bleibt unverändert",
    )
    args = parser.parse_args(argv)
    if not args.data_path.is_dir():
        parser.error(f"Ordner nicht gefunden: {args.data_path}")
    return args


@contextmanager
def open_data_path(data_path: Path, copy: bool) -> Iterator[Path]:
    # KOMMENTAR
    if not copy:
        yield data_path
        return
    with tempfile.TemporaryDirectory(prefix=TEMP_PREFIX) as temp_dir:
        # KOMMENTAR
        copy_path = Path(temp_dir) / data_path.resolve().name
        shutil.copytree(data_path, copy_path)
        yield copy_path


def create_app(data_path: Path, copy_of: Path | None = None) -> Dash:
    # App erstellen
    app = Dash(__name__, title=APP_TITLE)
    _dash_renderer._set_react_version("19.2.4")
    app.layout = create_layout(data_path, copy_of)
    register_callbacks(app, data_path)
    return app


def main() -> None:
    args = parse_args()
    with open_data_path(args.data_path, args.copy) as data_path:
        # KOMMENTAR
        app = create_app(data_path, args.data_path if args.copy else None)
        app.run(debug=False, use_reloader=False)


if __name__ == "__main__":
    main()
