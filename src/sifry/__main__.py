"""Entry point: ``sifry`` or ``python -m sifry``.

Besides launching the app, progress can be exported to or imported from
a JSON file (``sifry --export zaloha.json`` / ``sifry --import zaloha.json``).
"""

import argparse
import json
import shutil
import sys
from pathlib import Path

from sifry.progress import default_path


def export_progress(target: Path) -> None:
    source = default_path()
    if not source.exists():
        sys.exit(f"Žádný postup k exportu ({source} neexistuje).")
    shutil.copyfile(source, target)
    print(f"Postup exportován do {target}.")


def import_progress(source: Path) -> None:
    try:
        raw = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        sys.exit(f"Soubor {source} nelze načíst jako JSON: {error}")
    if not isinstance(raw, dict) or "principles" not in raw:
        sys.exit(f"Soubor {source} nevypadá jako export postupu (chybí 'principles').")
    target = default_path()
    if target.exists():
        backup = target.with_suffix(".json.bak")
        shutil.copyfile(target, backup)
        print(f"Původní postup zálohován do {backup}.")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    print(f"Postup importován z {source}.")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="sifry", description="Trenažér šifrovacích principů."
    )
    parser.add_argument(
        "--export", metavar="SOUBOR", type=Path, help="exportovat postup do souboru"
    )
    parser.add_argument(
        "--import", dest="import_", metavar="SOUBOR", type=Path,
        help="importovat postup ze souboru (původní se zálohuje)",
    )
    args = parser.parse_args()
    if args.export:
        export_progress(args.export)
        return
    if args.import_:
        import_progress(args.import_)
        return

    from sifry.app import SifryApp

    SifryApp().run()


if __name__ == "__main__":
    main()
