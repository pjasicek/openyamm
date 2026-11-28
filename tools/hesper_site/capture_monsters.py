#!/usr/bin/env python3
"""Portraits for the Hesper guide's bestiary: the MM6-MM8 guides' capture_monsters.py (each monster alone in MM6's
Arena pit, zarena.blv, an AI arena that clears the map's actors and spawns only it, not hostile, holding its post, shot
from the front by a one-shot screenshot tour, the HUD cropped away, the crosshair painted out, health bars off), run
with the Hesper build on the Hesper runtime root. Hesper has no Arena of its own; it mounts MM6-MM8 as dependencies, so
its monster rows and 3D bindings are live on MM6's Arena too. Sizes come from the Hesper tables: its placed actors'
collision size and its 3D models' static bounds (worlds/hesper/models/actors.yml).

One isolated, minimised game boot per monster, each through tools/heavy.sh (a game run's 6 GB cap). Reads the monsters
from output/hesper_site/data/guide.js when build_site.py has written it, else every row placed on a Hesper map (scene
actors and map_stats encounter slots, the retired Cinder Reach left out). Writes output/hesper_site_monsters/<id>.png
and output/hesper_site_monsters/load_failures.txt (each run's game.log "load failed" lines; empty when all loaded).

    python3 tools/hesper_site/capture_monsters.py [--ids 10010,10020] [--jobs 2] [--missing]
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
BINARY = ROOT / "build-hesper/game/openyamm"
ASSETS = ROOT / "output/hesper_hive/root"
HESPER = ASSETS / "worlds/hesper"
OUT = ROOT / "output/hesper_site_monsters"
GUIDE_JS = ROOT / "output/hesper_site/data/guide.js"
RETIRED_MAPS = {"hh_cinder"}
MAX_JOBS = 2  # the lane's limit on game runs at once

_spec = importlib.util.spec_from_file_location("mm678_capture_monsters", ROOT / "tools/mm678_site/capture_monsters.py")
mm678 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mm678)


class HesperRuns:
    """Stands in for the subprocess module of the MM6-MM8 capture scripts: their run_game.sh commands get the Hesper
    binary and asset root, and each run's game.log "load failed" lines are kept per run name."""

    TimeoutExpired = subprocess.TimeoutExpired

    def __init__(self) -> None:
        self.failures: dict[str, list[str] | None] = {}
        self.lock = threading.Lock()

    def run(self, command: list[str], **kwargs) -> subprocess.CompletedProcess:
        command = list(command)
        at = command.index("--isolated") + 2
        name = command[at - 1]
        command[at:at] = ["--binary", str(BINARY), "--assets", str(ASSETS)]
        result = subprocess.run(command, **kwargs)
        found = re.search(r"Isolated run: (\S+)", result.stdout or "")
        log = Path(found.group(1)) / "game.log" if found else None
        lines = None  # no game.log found: the run did not start
        if log is not None and log.exists():
            lines = [line.strip() for line in log.read_text(errors="replace").splitlines() if "load failed" in line]
        with self.lock:
            self.failures[name] = lines
        return result


RUNS = HesperRuns()
mm678.subprocess = RUNS


def read_table(path: Path) -> list[list[str]]:
    return [line.split("\t") for line in path.read_text(errors="replace").splitlines()
            if line.split("\t")[0].isdigit()]


def scenes() -> dict[str, dict]:
    return {path.name.split(".")[0]: mm678.read_scene(path) for path in sorted((HESPER / "maps").glob("*.scene.yml"))
            if path.name.split(".")[0] not in RETIRED_MAPS}


def placed_monsters(rows: list[list[str]]) -> list[int]:
    """Every row placed on a live Hesper map: scene actors, and the variants of each map_stats encounter slot."""
    ids = {actor["monster_info_id"] for scene in scenes().values()
           for actor in (scene.get("initial_state") or {}).get("actors") or [] if actor.get("monster_info_id")}
    slots = set()
    for row in read_table(HESPER / "data_tables/map_stats.txt"):
        if Path(row[2]).stem.lower() not in RETIRED_MAPS:
            slots |= {row[i].strip() for i in (15, 20, 25) if len(row) > i and row[i].strip() not in ("", "0")}
    for row in rows:
        if re.sub(r" [A-D]$", "", row[2]) in slots:
            ids.add(int(row[0]))
    return sorted(ids)


def sizes(rows: list[list[str]], ids: list[int]) -> dict[int, tuple[float, float, float, float]]:
    """(radius, height, depth, closer) per monster: the larger of its collision size (a placed actor, else its
    descriptor) and its 3D model's static bounds at the binding's scale."""
    sys.path.insert(0, str(ROOT / "tools"))
    from item_model_shapes import gltf_bounds
    pictures = {int(row[0]): row[2] for row in rows}
    collision = {}  # the descriptor table, keyed by name: height in column 2, radius in column 3
    for line in (HESPER / "data_tables/monster_descriptors.txt").read_text(errors="replace").splitlines():
        row = line.split("\t")
        if len(row) > 3 and row[1] and row[2].replace(".", "").isdigit() and row[3].replace(".", "").isdigit():
            collision[row[1]] = (float(row[3]), float(row[2]))
    placed = {}
    for scene in scenes().values():
        for actor in (scene.get("initial_state") or {}).get("actors") or []:
            placed.setdefault(actor.get("monster_info_id"), (float(actor.get("radius", 40)),
                                                              float(actor.get("height", 150))))
    bindings = {binding["descriptor"]: binding for binding in
                yaml.load((HESPER / "models/actors.yml").read_text(), Loader=yaml.CSafeLoader)["actors"]}
    result = {}
    for monster_id in ids:
        picture = pictures.get(monster_id, "")
        radius, height = placed.get(monster_id) or collision.get(picture) or (40.0, 150.0)
        model = (0.0, 0.0, 0.0)
        binding = bindings.get(picture)
        if binding is not None:
            try:
                low, high = gltf_bounds(ASSETS / binding["model"])
                extent = (high - low) * float(binding.get("scale", 1.0))
                model = (max(extent[0], extent[2]) / 2, float(extent[1]), max(extent[0], extent[2]))
            except (OSError, ValueError):
                pass
        result[monster_id] = (max(radius, model[0]), max(height, model[1]), max(radius * 2, model[2]),
                              CLOSER.get(Path(binding["model"]).name if binding else "", 1.0))
    return result


# Models whose static bounds hold outspread wings, tails or long bodies seen end-on: the camera comes this much closer
# (the hounds filled about a third of the portrait's height, the hellwyrms' bind-pose wings about a quarter).
CLOSER: dict[str, float] = {"hh_hound.glb": 0.72, "hh_cerberus.glb": 0.7, "hh_hellwyrm.glb": 0.55,
                            "hh_cinderling.glb": 0.8, "hh_ashkite.glb": 0.6}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--ids", help="comma-separated monster ids (default: every bestiary monster)")
    parser.add_argument("--jobs", type=int, default=MAX_JOBS)
    parser.add_argument("--missing", action="store_true", help="only monsters without a portrait yet")
    args = parser.parse_args()
    rows = read_table(HESPER / "data_tables/monster_data.txt")
    fliers = {int(row[0]) for row in rows if len(row) > 9 and row[9].strip().upper() == "Y"}
    if GUIDE_JS.exists():
        text = GUIDE_JS.read_text()
        guide = json.loads(text[text.index("{"):text.rindex("}") + 1])
        ids = [m["id"] for m in guide["monsters"]]
        fliers = {m["id"] for m in guide["monsters"] if m.get("fly")}
    else:
        ids = placed_monsters(rows)
    if args.ids:
        ids = [int(i) for i in args.ids.split(",")]
    if args.missing:
        ids = [i for i in ids if not (OUT / f"{i}.png").exists()]
    size = sizes(rows, ids)
    OUT.mkdir(parents=True, exist_ok=True)
    # Fliers spawn at eye height and are shot at a sweep of pitches; the shot that frames the monster wholly against
    # the empty pit (shot once into work/background) wins.
    backgrounds = mm678.flier_backgrounds("mm6", OUT) if fliers & set(ids) else {}
    with ThreadPoolExecutor(max_workers=max(1, min(args.jobs, MAX_JOBS))) as pool:
        for monster_id, ok in pool.map(lambda i: mm678.capture("mm6", OUT, i, size[i][:3], size[i][3],
                                                         i in fliers, backgrounds),
                                       ids):
            failed = RUNS.failures.get(f"mm6monster_{monster_id}")
            print(f"hesper {monster_id}: {'ok' if ok else 'no capture'}"
                  + (", no game.log" if failed is None else f", {len(failed)} load failed" if failed else ""),
                  file=sys.stderr, flush=True)
    report = OUT / "load_failures.txt"
    old = {}
    if report.exists():
        for line in report.read_text().splitlines():
            run, _, text = line.partition("\t")
            old.setdefault(run, []).append(text)
    old.update({run: lines or [] for run, lines in RUNS.failures.items()})
    report.write_text("".join(f"{run}\t{line}\n" for run, lines in sorted(old.items()) for line in lines if line))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
