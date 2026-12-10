import argparse
from pathlib import Path

from dash import Dash, _dash_renderer

from callbacks import register_callbacks
from layout import APP_TITLE, create_layout


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    # Parser um Dateipfad aus Startbefehl zu nehmen
    parser = argparse.ArgumentParser(description=APP_TITLE)
    parser.add_argument("data_path", type=Path, help="Ordner mit den Bewerbungen")
    args = parser.parse_args(argv)
    if not args.data_path.is_dir():
        parser.error(f"Ordner nicht gefunden: {args.data_path}")
    return args


def create_app(data_path: Path) -> Dash:
    # App erstellen
    app = Dash(__name__, title=APP_TITLE)
    _dash_renderer._set_react_version("19.2.4")
    app.layout = create_layout(data_path)
    register_callbacks(app, data_path)
    return app


def main() -> None:
    args = parse_args()
    app = create_app(args.data_path)
    app.run(debug=False, use_reloader=False)


if __name__ == "__main__":
    main()
