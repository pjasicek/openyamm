#!/usr/bin/env python3
"""Arrival screenshots for the MM6, MM7 and MM8 guides: one view per map, where the party arrives, from one isolated,
minimised game boot per map with an engine screenshot tour (tools/RUN_GAME.md), each through tools/heavy.sh (a game
run's 6 GB cap). The HUD is switched off for the shot. The people the guides point to stand in houses, which have no
3D view, so these books get no person shots.

An outdoor map's arrival is its "Party Start" entity, else the first `evt.MoveToMap` into it; an indoor map's is the
first `evt.MoveToMap` into it, from an outdoor map first (the books' Entry storey), turned towards the longest clear
view when it looks at a wall, door or cave side close by, and stepped back in a small entry room. Every solid face cut
at eye height counts as a wall: caves are mostly sloped faces typed as floors and ceilings.

Many dungeon arrivals are dark (the maps' own light levels at the party's eye): a frame whose mean brightness is under
DARK_MEAN is lifted by a gamma curve towards it (at most MAX_LIFT), the untouched capture kept in <map>/raw/.

Run after build_site.py (reads output/<world>_site/data/guide.js for the maps); writes
output/<world>_site_shots/<map>/01-arrival.png. build_site.py then turns them into img/shots/<map>-arrival.webp.

    python3 tools/mm678_site/capture_shots.py --world mm6 [--maps outd3,6d01] [--jobs 2]
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import re
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
WORLDS = ROOT / "assets_dev/worlds"
YAW_UNITS = 2048.0
DARK_MEAN = 58.0   # target mean grey (0-255) of a dark frame after the lift
# Arrivals where the step back leaves the drawn part of the map (a black void behind the camera).
NO_STEP_BACK = {"mdt14.blv", "d24.blv"}
# Outdoor maps whose "Party Start" looks at open sky: their first scripted arrival instead.
SCRIPTED_ARRIVAL = {"out02.odm"}
MAX_LIFT = 0.6     # the smallest gamma exponent (out = in ** exponent): a near-black frame stays dark, not noise
MOVE_RE = re.compile(r'evt\.MoveToMap\(([^)"]*?)"([^"]+\.(?:blv|odm))"\)', re.I)

_spec = importlib.util.spec_from_file_location("xeen_capture_shots", ROOT / "tools/xeen_site/capture_shots.py")
xeen = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(xeen)
xeen.dungeon_plans.WORLD_IDS = ("mm6", "mm7", "mm8")  # the Xeen module points the shared plan reader at Xeen


def read_scene(path: Path) -> dict:
    text = path.read_text()
    return json.loads(text) if text.lstrip().startswith("{") else yaml.load(text, Loader=yaml.CSafeLoader)


def map_moves() -> dict[str, list[tuple[bool, list[float], float]]]:
    """Every scripted arrival: map file -> (from an outdoor map, position, yaw in radians), in script order."""
    moves: dict[str, list[tuple[bool, list[float], float]]] = defaultdict(list)
    sources = [ROOT / "assets_dev/engine/events/Global.lua"]
    for world in ("mm6", "mm7", "mm8"):
        sources += sorted((WORLDS / world / "events/maps").glob("*.lua"))
    for path in sources:
        source = path.read_text(encoding="utf-8", errors="replace")
        from_outdoor = (WORLDS / path.parent.parent.parent.name / "maps" /
                        f"{path.stem.split('_')[0]}.odm").exists()
        for move in MOVE_RE.finditer(source):
            args = [a.strip() for a in move.group(1).split(",") if a.strip()]
            if len(args) < 4 or not all(re.fullmatch(r"-?\d+", a) for a in args[:4]):
                continue
            x, y, z, direction = (int(a) for a in args[:4])
            if x == 0 and y == 0 and z == 0 or abs(x) > 32768 or abs(y) > 32768:
                continue
            moves[move.group(2).lower()].append((from_outdoor, [x, y, z], direction / YAW_UNITS * 2 * math.pi))
    return moves


def eye_walls(map_file: str, position: list[float]) -> list[tuple[float, float, float, float]]:
    """The 2D segments where the map's solid faces cross the party's eye height."""
    plans = xeen.dungeon_plans
    payload = plans.load(map_file)
    if payload is None:
        return []
    eye = position[2] + 150
    walls = []
    for face in payload["faces"]:
        if face["is_portal"] or face["attributes"] & (plans.PORTAL | plans.INVISIBLE):
            continue
        points = plans.face_points(payload, face)
        cuts = []
        for a, b in zip(points, points[1:] + points[:1]):
            if (a[2] - eye) * (b[2] - eye) < 0:
                t = (eye - a[2]) / (b[2] - a[2])
                cuts.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        if len(cuts) >= 2:
            a, b = max(((p, q) for p in cuts for q in cuts), key=lambda pq: (pq[0][0] - pq[1][0]) ** 2 +
                       (pq[0][1] - pq[1][1]) ** 2)
            walls.append((a[0], a[1], b[0], b[1]))
    return walls


def open_view(map_file: str, position: list[float], yaw: float) -> tuple[list[float], float]:
    """An indoor arrival's view: its own facing unless the view ends within 2,500 and another of sixteen facings sees
    a third further; in a small room (the view ends within 1,000) the camera steps back to the wall behind."""
    walls = eye_walls(map_file, position)
    if not walls:
        return position, yaw
    x, y, z = position
    own = xeen.sight(walls, x, y, yaw)
    if own < 2500:
        best = max((yaw + k * math.pi / 8 for k in range(16)), key=lambda c: xeen.sight(walls, x, y, c))
        if xeen.sight(walls, x, y, best) > own * 1.3:
            yaw = best
    if xeen.sight(walls, x, y, yaw) < 1000 and map_file not in NO_STEP_BACK:
        back = xeen.sight(walls, x, y, yaw + math.pi, cap=1200) - 96
        if back > 64:
            return [x - math.cos(yaw) * back, y - math.sin(yaw) * back, z], yaw
    return position, yaw


def arrival(world: str, file_name: str, moves: dict) -> tuple[list[float], float] | None:
    if file_name.endswith(".odm") and file_name not in SCRIPTED_ARRIVAL:
        scene = read_scene(WORLDS / world / "maps" / f"{file_name[:-4]}.scene.yml")
        for entity in scene.get("entities") or []:
            if str(entity.get("name", "")).lower() == "party start":
                pos = entity["position"]
                return [pos["x"], pos["y"], pos["z"]], entity.get("facing", 0) / YAW_UNITS * 2 * math.pi
    ways_in = sorted(moves.get(file_name, []), key=lambda m: not m[0])
    if not ways_in:
        return None
    _, position, yaw = ways_in[0]
    if file_name.endswith(".blv"):
        return open_view(file_name, position, yaw)
    return position, yaw


def brighten(png: Path) -> str:
    """Lift a dark frame (mean grey under DARK_MEAN) by a gamma curve; the capture as taken moves to raw/."""
    raw = png.parent / "raw" / png.name
    if not raw.exists():
        raw.parent.mkdir(exist_ok=True)
        png.replace(raw)
    image = Image.open(raw).convert("RGB")
    grey = image.convert("L").resize((160, 90))
    mean = max(float(np.asarray(grey).mean()), 1.0)
    if mean >= DARK_MEAN:
        image.save(png)
        return f"mean {mean:.0f}"
    exponent = max(math.log(DARK_MEAN / 255) / math.log(mean / 255), MAX_LIFT)
    table = [round(255 * (v / 255) ** exponent) for v in range(256)]
    image.point(table * 3).save(png)
    return f"mean {mean:.0f}, lifted (exponent {exponent:.2f})"


def capture(world: str, map_id: str, file_name: str, moves: dict) -> tuple[str, str]:
    out_dir = ROOT / f"output/{world}_site_shots" / map_id
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("*.png"):
        old.unlink()
    start = arrival(world, file_name, moves)
    if start is None:
        return map_id, "no arrival"
    (x, y, z), yaw = start
    tour = out_dir / "tour.yml"
    tour.write_text(f"output_dir: {out_dir}\nsettle_seconds: 4\nexit: true\nshots:\n  - name: arrival\n"
                    f"    position: [{x:.0f}, {y:.0f}, {z:.0f}]\n    yaw: {yaw:.4f}\n    pitch: -0.04\n"
                    f'    time: "11:00"\n    commands: ["render hud off"]\n')
    env = dict(os.environ, SDL_AUDIODRIVER="dummy")
    command = [str(ROOT / "tools/heavy.sh"), "6", str(ROOT / "tools/run_game.sh"), "--isolated",
               f"{world}guide_{map_id}", "--world", world, "--map", file_name, "--warmup", "3", "--seconds", "120",
               "--set", "gameplay.enemy_health_bars=off", "--set", f"debug.screenshot_tour_path={tour}"]
    try:
        result = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True, timeout=900)
    except subprocess.TimeoutExpired:
        return map_id, "timed out"
    shots = list(out_dir.glob("*.png"))
    if not shots and result.returncode != 0:
        return map_id, f"run exited {result.returncode}: {result.stderr[-400:]}"
    for raw in (out_dir / "raw").glob("*.png"):
        raw.unlink()  # a fresh capture replaces the old one
    return map_id, ", ".join(brighten(png) for png in shots) or "no shot"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--world", required=True, choices=("mm6", "mm7", "mm8"))
    parser.add_argument("--maps", help="comma-separated map ids (default: every map of the book)")
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--brighten-only", action="store_true", help="only lift the existing captures (no game runs)")
    args = parser.parse_args()
    guide_js = (ROOT / f"output/{args.world}_site/data/guide.js").read_text()
    guide = json.loads(guide_js[guide_js.index("{"):guide_js.rindex("}") + 1])
    map_ids = args.maps.split(",") if args.maps else [m["id"] for m in guide["maps"]]
    files = {}
    for map_id in map_ids:
        for suffix in (".odm", ".blv"):
            if (WORLDS / args.world / "maps" / f"{map_id}{suffix}").exists():
                files[map_id] = f"{map_id}{suffix}"
                break
        else:
            print(f"{args.world} {map_id}: no map file", file=sys.stderr)
    if args.brighten_only:
        for map_id in files:
            for png in sorted((ROOT / f"output/{args.world}_site_shots" / map_id).glob("*.png")):
                print(f"{args.world} {map_id}: {brighten(png)}", file=sys.stderr)
        return 0
    moves = map_moves()
    with ThreadPoolExecutor(max_workers=min(args.jobs, 3)) as pool:
        for map_id, status in pool.map(lambda m: capture(args.world, m, files[m], moves), list(files)):
            print(f"{args.world} {map_id}: {status}", file=sys.stderr, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
