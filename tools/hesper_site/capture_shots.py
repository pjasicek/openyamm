#!/usr/bin/env python3
"""Arrival screenshots for the Hesper guide: one view per map where the party arrives, from one isolated, minimised
game boot per map with an engine screenshot tour (tools/RUN_GAME.md), with the Hesper build on the Hesper runtime root,
each through tools/heavy.sh (a game run's 6 GB cap). The HUD and health bars are off for the shots.

An outdoor map's arrival is its "party start" entity (the studio's `start` arrival); a dungeon's is its first party
start point, which every way in uses (`evt.MoveToMap(0, 0, 0, ...)` from Kreegfall's and Vharakesh's Lua), turned to the
longest clear view when it faces a wall close by and stepped back in a small entry room (the Xeen guide's arrival and
open_view). The two outdoor maps also get a view of each dungeon entrance: from the studio's `entrance:<dungeon>`
arrival (where the party comes out, facing away from the door) the camera walks ENTRANCE_BACK further out and turns
round to the door.

Reads the maps from output/hesper_site/data/guide.js when build_site.py has written it, else Kreegfall, Vharakesh and
D01-D14 (Cinder Reach is retired). Writes output/hesper_site_shots/<map>/01-arrival.png (and NN-entrance-<dungeon>.png
outdoors); the guide reads the name after the first hyphen. Load failures in each run's game.log go to
output/hesper_site_shots/load_failures.txt.

    python3 tools/hesper_site/capture_shots.py [--maps hh_kreegfall,hh_d01] [--jobs 2] [--no-landmarks]
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output/hesper_site_shots"
YAW_UNITS = 2048.0
DEFAULT_MAPS = ["hh_kreegfall", "hh_vharakesh"] + [f"hh_d{n:02d}" for n in range(1, 15)]
ENTRANCE_BACK = 900.0  # how far out from an entrance arrival the camera stands to look back at the door
# Entrances whose door stands in a large building (the Derelict's hull) or behind growths at the standard distance.
ENTRANCE_BACK_FOR = {"hh_kreegfall": {"d03": 1800.0}}
# Entrances without a clean view from the front: a monster in the camera's face (D07's tunnel), a crystal outcrop
# (D13) or a pillar (D14) in front of the door.
ENTRANCE_SKIP = {"hh_kreegfall": {"d07"}, "hh_vharakesh": {"d13", "d14"}}
# Arrivals where a monster stands in the camera's face (D13's shielded Heavy Lancer 100 from the start, D04's brood,
# D11's guards): an AI arena without monsters hides every actor of the map (its clear_actors, the Invisible bit) for
# the run. Neither `render actors off` nor a console `evt.SetMonsterBit` hides indoor 3D creatures. Elsewhere the
# monsters in view stay.
HIDE_ACTORS = {"hh_d04", "hh_d11", "hh_d13"}
EYE_LIFT = 120.0       # outdoors the tour stands at the given z: a little above the arrival keeps the eye clear
# Landmarks behind the arrival view (the Ancient Gate stands west of the Gate Mesa's arrival, which faces east): the
# camera steps AHEAD units forward from the arrival and turns round. The file is named by the landmark's point id in
# output/hesper_site/data/guide.js, so the guide shows it on that point.
LANDMARK_BEHIND = {"hh_kreegfall": {"The Ancient Gate": 500.0}}


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


monsters = _load("hesper_capture_monsters", ROOT / "tools/hesper_site/capture_monsters.py")
xeen = _load("xeen_capture_shots", ROOT / "tools/xeen_site/capture_shots.py")
xeen.dungeon_plans.WORLDS = monsters.ASSETS / "worlds"  # the Xeen module points the shared plan reader at Xeen
xeen.dungeon_plans.WORLD_IDS = ("hesper",)
MAPS = monsters.HESPER / "maps"


def map_file(map_id: str) -> str | None:
    for suffix in (".odm", ".blv"):
        if (MAPS / f"{map_id}{suffix}").exists():
            return f"{map_id}{suffix}"
    return None


def shots_for(map_id: str, file_name: str, landmarks: bool) -> list[tuple[str, list[float], float, float]]:
    """(name, position, yaw in radians, pitch) of each shot."""
    start = xeen.arrival(monsters.mm678.read_scene(MAPS / f"{map_id}.scene.yml"))
    if start is None:
        return []
    position, yaw = start
    if file_name.endswith(".blv"):
        position, yaw = xeen.open_view(file_name, position, yaw)
    shots = [("arrival", list(position), yaw, -0.04)]
    studio = MAPS / f"{map_id}.studio.yml"
    if landmarks and file_name.endswith(".odm") and studio.exists():
        for entry in yaml.safe_load(studio.read_text()).get("arrivals") or []:
            name = str(entry.get("name", ""))
            dungeon = name.split(":", 1)[1] if name.startswith("entrance:") else ""
            # The gate mesa and the Gap's mouth are the start, not a dungeon door.
            if not map_file(f"hh_{dungeon}") or dungeon in ENTRANCE_SKIP.get(map_id, set()):
                continue
            x, y, z = entry["at"]
            back = ENTRANCE_BACK_FOR.get(map_id, {}).get(dungeon, ENTRANCE_BACK)
            facing = entry.get("facing", 0) / YAW_UNITS * 2 * math.pi
            camera = [x + math.cos(facing) * back, y + math.sin(facing) * back, z + EYE_LIFT]
            shots.append((f"entrance-{dungeon}", camera, (facing + math.pi) % (2 * math.pi), -0.12))
    if landmarks:
        for landmark, ahead in LANDMARK_BEHIND.get(map_id, {}).items():
            point = landmark_point(map_id, landmark)
            if point:
                camera = [position[0] + math.cos(yaw) * ahead, position[1] + math.sin(yaw) * ahead, position[2]]
                shots.append((point, camera, (yaw + math.pi) % (2 * math.pi), 0.06))
    return shots


def landmark_point(map_id: str, name: str) -> str | None:
    """The point id the built guide gives a landmark of the map (None before the first build)."""
    if not monsters.GUIDE_JS.exists():
        return None
    text = monsters.GUIDE_JS.read_text()
    for map_data in json.loads(text[text.index("{"):text.rindex("}") + 1])["maps"]:
        if map_data["id"] == map_id:
            return next((p["id"] for p in map_data["pois"] if p.get("n") == name), None)
    return None


def capture(map_id: str, landmarks: bool) -> tuple[str, str]:
    file_name = map_file(map_id)
    if file_name is None:
        return map_id, "no map file"
    out_dir = OUT / map_id
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("*.png"):
        old.unlink()
    shots = shots_for(map_id, file_name, landmarks)
    if not shots:
        return map_id, "no arrival"
    lines = [f"output_dir: {out_dir}", "settle_seconds: 4", "exit: true", "shots:"]
    for name, (x, y, z), yaw, pitch in shots:
        lines += [f"  - name: {name}", f"    position: [{x:.0f}, {y:.0f}, {z:.0f}]", f"    yaw: {yaw:.4f}",
                  f"    pitch: {pitch}", '    time: "11:00"', '    commands: ["render hud off"]']
    tour = out_dir / "tour.yml"
    tour.write_text("\n".join(lines) + "\n")
    env = dict(os.environ, SDL_AUDIODRIVER="dummy")
    name = f"hesperguide_{map_id}"
    command = [str(ROOT / "tools/heavy.sh"), "6", str(ROOT / "tools/run_game.sh"), "--isolated", name,
               "--world", "hesper", "--map", file_name, "--warmup", "3", "--seconds", "150",
               "--set", "gameplay.enemy_health_bars=off", "--set", f"debug.screenshot_tour_path={tour}"]
    if map_id in HIDE_ACTORS:
        (x, y, z), yaw = shots[0][1], shots[0][2]
        arena = out_dir / "no_actors.yml"
        arena.write_text(f"name: {name}\nworld: hesper\nmap: {file_name}\nparty:\n"
                         f"  position: [{x:.0f}, {y:.0f}, {z:.0f}]\n  yaw: {yaw:.4f}\n  invulnerable: true\n"
                         "monsters: []\n")
        command += ["--set", f"debug.ai_arena_path={arena}"]
    try:
        result = monsters.RUNS.run(command, cwd=ROOT, env=env, capture_output=True, text=True, timeout=900)
    except monsters.RUNS.TimeoutExpired:
        return map_id, "timed out"
    taken = len(list(out_dir.glob("*.png")))
    failed = monsters.RUNS.failures.get(name)
    status = f"{taken}/{len(shots)} shots" + (", no game.log" if failed is None else
                                               f", {len(failed)} load failed" if failed else "")
    if not taken and result.returncode != 0:
        status += f", run exited {result.returncode}: {result.stdout[-300:]}"
    return map_id, status


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--maps", help="comma-separated map ids (default: every map of the book)")
    parser.add_argument("--jobs", type=int, default=monsters.MAX_JOBS)
    parser.add_argument("--no-landmarks", action="store_true", help="arrivals only, no entrance views outdoors")
    args = parser.parse_args()
    if args.maps:
        map_ids = args.maps.split(",")
    elif monsters.GUIDE_JS.exists():
        text = monsters.GUIDE_JS.read_text()
        map_ids = [m["id"] for m in json.loads(text[text.index("{"):text.rindex("}") + 1])["maps"]]
    else:
        map_ids = DEFAULT_MAPS
    map_ids = [m for m in map_ids if m not in monsters.RETIRED_MAPS]
    with ThreadPoolExecutor(max_workers=max(1, min(args.jobs, monsters.MAX_JOBS))) as pool:
        for map_id, status in pool.map(lambda m: capture(m, not args.no_landmarks), map_ids):
            print(f"hesper {map_id}: {status}", file=sys.stderr, flush=True)
    report = OUT / "load_failures.txt"
    report.write_text("".join(f"{run}\t{line}\n" for run, lines in sorted(monsters.RUNS.failures.items())
                              for line in lines or []))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
