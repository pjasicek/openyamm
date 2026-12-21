#!/usr/bin/env python3
"""MM9 decorations that no 3D model binding draws (invisible in the game: these rows have no sprite).

A BLV binds its decorations' models from the indoor manifests only (engine/models/indoor_decorations.yml, then
worlds/mm9/models/indoor_decorations.yml). A region's converter appends the outdoor bindings its props need to its
review root's manifest (mm9r_common/outdoor_blv.py, bind_indoor_decorations); a promotion has to carry them into
assets_dev. The Isle of Ashes' ten were missed until 2026-12-19: 38 decorations, all its trees, were invisible.

    python3 tools/mm9_import_discovery/check_mm9_decoration_models.py    # exit 1 when a decoration has no model
"""
from __future__ import annotations

import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools.mm_export.map_export import parse_blv_file                      # noqa: E402

ASSETS = ROOT / "assets_dev"
MAPS = ASSETS / "worlds/mm9/maps"
TABLES = ("engine/data_tables/decoration_data.txt", "worlds/mm9/data_tables/decoration_data.txt")
MANIFESTS = ("engine/models/indoor_decorations.yml", "worlds/mm9/models/indoor_decorations.yml")


def decoration_names() -> dict[int, str]:
    """Decoration id -> name; the engine's id is the row's number less one (DecorationTable::loadRows)."""
    names = {}
    for table in TABLES:
        for line in (ASSETS / table).read_text(encoding="latin-1").splitlines():
            cells = line.split("\t")
            if len(cells) > 1 and cells[0].strip().isdigit():
                names[int(cells[0]) - 1] = cells[1].strip().lower()
    return names


def entities(path: Path) -> list[tuple[int, str]]:
    return [(e["decoration_list_id"], e["name"].strip().lower()) for e in parse_blv_file(path)["payload"]["entities"]]


def main() -> int:
    names = decoration_names()
    known = set(names.values())
    bindings = [entry for manifest in MANIFESTS
                for entry in yaml.safe_load((ASSETS / manifest).read_text())["decorations"]]
    paths = sorted(MAPS.glob("*.blv"))
    total = 0
    with ProcessPoolExecutor(8) as executor:
        for path, found in zip(paths, executor.map(entities, paths)):
            bound = {entry["name"].lower() for entry in bindings
                     if "maps" not in entry or path.name in {m.lower() for m in entry["maps"]}}
            # An entity named after a decoration is that decoration, whatever its id (resolveMapDecoration).
            drawn = [name if name in known else names.get(number, f"unknown id {number}") for number, name in found]
            missing = Counter(name for name in drawn if name not in bound)
            total += sum(missing.values())
            if missing:
                print(f"{path.stem}: " + ", ".join(f"{name} x{count}" for name, count in missing.most_common()))
    print(f"{len(paths)} maps, {total} decorations without a model")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
