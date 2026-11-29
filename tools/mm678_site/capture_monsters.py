#!/usr/bin/env python3
"""Portraits for the MM6, MM7 and MM8 guides' bestiaries: each monster alone in its continent's Arena pit (zarena,
7d05, d42: the same open pit in each, x 896..6784, y 3600..9792, floor at z 0), an AI arena that clears the map's
actors and spawns only it, not hostile, photographed from the front by a one-shot screenshot tour, the HUD cropped
away and the crosshair painted out (the MM9 guide's capture_monsters.py, sized from the 3D model like the Xeen guide's).
One isolated, minimised game boot per monster, each through tools/heavy.sh (a game run's 6 GB cap).

Run after build_site.py (reads output/<world>_site/data/guide.js for the monsters); writes
output/<world>_site_monsters/<id>.png. build_site.py then turns them into img/monsters/<id>.webp.

    python3 tools/mm678_site/capture_monsters.py --world mm7 [--ids 226,227] [--jobs 3] [--missing]
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import yaml
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
WORLDS = ROOT / "assets_dev/worlds"
TABLES = ROOT / "assets_dev/engine/data_tables"

_spec = importlib.util.spec_from_file_location("mm9_capture_monsters", ROOT / "tools/mm9_site/capture_monsters.py")
mm9 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mm9)

ARENA = {"mm6": "zarena.blv", "mm7": "7d05.blv", "mm8": "d42.blv"}
PIT_X = 3840.0
PARTY_Y = 3900.0   # just inside the pit's south edge, looking north (+Y) at the stands
PIT_NORTH = 9792.0
EYE = 160.0        # the indoor party's eye height
CROP = mm9.CROP
# The crop's middle lies 0.42 of the frame height down: the camera looks this much further down than at the monster's
# middle, which puts that middle in the crop's middle (60 degree vertical field of view).
CROP_AIM = math.atan((0.5 - (CROP[1] + CROP[3]) / 2) * 2 * math.tan(math.radians(30)))
# Models whose static bounds hold outspread wings or tails that the idle pose folds up: the camera comes closer.
CLOSER: dict[str, float] = {}
# Monsters drawn larger than their model's bounds (a tier's own scale): the camera stands this much further back.
FARTHER = {144: 1.7}  # Malevolent Boulder C
# Fliers spawned on the floor rise and wander out of the frame while the scene settles, and some keep climbing after
# a spawn at eye height: a flier spawns at eye height and is shot at every pitch of FLIER_PITCHES in quick succession;
# each shot is compared with the empty pit at the same pitch (one background tour per world), and the portrait is the
# shot whose difference (the monster) lies wholly inside the crop and nearest its middle.
FLIER_Z = 150.0
FLIER_BACK = 1.15
FLIER_PITCHES = [round(-0.6 + 0.1 * k, 1) for k in range(14)]  # -0.6 .. 0.7 radians


def read_scene(path: Path) -> dict:
    text = path.read_text()
    return json.loads(text) if text.lstrip().startswith("{") else yaml.load(text, Loader=yaml.CSafeLoader)


def monster_rows() -> dict[int, str]:
    """Monster id -> its picture (the descriptor's name), from the merged engine table."""
    rows = {}
    for line in (TABLES / "monster_data.txt").read_text(errors="replace").splitlines():
        row = line.split("\t")
        if row[0].isdigit() and len(row) > 2:
            rows[int(row[0])] = row[2]
    return rows


def model_sizes(world: str, pictures: dict[int, str]) -> dict[int, tuple[float, float, float, str]]:
    """Each monster's drawn size (half its widest horizontal side, height, depth) from its 3D model's static bounds at
    the binding's scale, and the model's file name. The book's own world's binding wins, then the other two."""
    sys.path.insert(0, str(ROOT / "tools"))
    from item_model_shapes import gltf_bounds
    by_descriptor: dict[str, dict] = {}
    for source in [world] + [w for w in ARENA if w != world]:
        for binding in yaml.load((WORLDS / source / "models/actors.yml").read_text(),
                                 Loader=yaml.CSafeLoader)["actors"]:
            by_descriptor.setdefault(binding["descriptor"], binding)
    bounds: dict[str, tuple[float, float, float]] = {}
    sizes = {}
    for monster_id, picture in pictures.items():
        binding = by_descriptor.get(picture)
        if binding is None:
            continue
        key = f"{binding['model']}@{binding.get('scale', 1.0)}"
        if key not in bounds:
            try:
                low, high = gltf_bounds(ROOT / "assets_dev" / binding["model"])
            except (OSError, ValueError):
                continue
            extent = (high - low) * float(binding.get("scale", 1.0))
            bounds[key] = (max(extent[0], extent[2]) / 2, float(extent[1]), max(extent[0], extent[2]))
        sizes[monster_id] = (*bounds[key], Path(binding["model"]).name)
    return sizes


def collision_sizes(world: str, pictures: dict[int, str]) -> dict[int, tuple[float, float]]:
    """Each monster's collision radius and height: its placed actors in the book's maps, else its descriptor row."""
    descriptors = {}
    for line in (TABLES / "monster_descriptors.txt").read_text(errors="replace").splitlines():
        row = line.split("\t")
        if len(row) > 3 and row[1] and row[2].replace(".", "").isdigit() and row[3].replace(".", "").isdigit():
            descriptors[row[1]] = (float(row[3]), float(row[2]))
    sizes = {m: descriptors[p] for m, p in pictures.items() if p in descriptors}
    placed: set[int] = set()
    for path in sorted((WORLDS / world / "maps").glob("*.scene.yml")):
        for actor in read_scene(path).get("initial_state", {}).get("actors") or []:
            monster = actor.get("monster_info_id")
            if monster and monster not in placed:
                placed.add(monster)
                sizes[monster] = (float(actor.get("radius", 40)), float(actor.get("height", 150)))
    return sizes


def run_arena(world: str, work: Path, name: str, monster: str, shots: list[tuple[str, float]],
              settle: float) -> list[Path]:
    """One isolated boot of the world's Arena with one monster (a YAML list item) and a tour from the party's spot at
    the given (name, pitch) shots, the first after `settle` seconds and the rest 0.25 s apart; the shots taken."""
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    arena = ARENA[world]
    (work / "arena.yml").write_text(
        f"name: {name}\nworld: {world}\nmap: {arena}\n"
        f"party:\n  position: [{PIT_X}, {PARTY_Y:.0f}, 1]\n  yaw_degrees: 90\n  invulnerable: true\n"
        f"monsters:\n{monster}")
    tour = [f"output_dir: {work}", f"settle_seconds: {settle}", "exit: true", "shots:"]
    for k, (shot, pitch) in enumerate(shots):
        tour += [f"  - name: {shot}", f"    position: [{PIT_X}, {PARTY_Y:.0f}, 1]", f"    yaw: {math.pi / 2:.4f}",
                 f"    pitch: {pitch:.4f}"]
        tour += ['    time: "12:00"'] if k == 0 else ["    settle_seconds: 0.25"]
    (work / "tour.yml").write_text("\n".join(tour) + "\n")
    env = dict(os.environ, SDL_AUDIODRIVER="dummy")
    command = [str(ROOT / "tools/heavy.sh"), "6", str(ROOT / "tools/run_game.sh"), "--isolated", name,
               "--world", world, "--map", arena, "--warmup", "2", "--seconds", "90",
               "--set", "gameplay.enemy_health_bars=off",
               "--set", f"debug.ai_arena_path={work / 'arena.yml'}",
               "--set", f"debug.screenshot_tour_path={work / 'tour.yml'}"]
    try:
        subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True, timeout=900)
    except subprocess.TimeoutExpired:
        return []
    return sorted(work.glob("*.png"))


def flier_backgrounds(world: str, out: Path) -> dict[float, Path]:
    """The empty pit at every flier pitch (a monster stands behind the party, out of view), taken once per world."""
    work = out / "work" / "background"
    shots = sorted(work.glob("*.png"))
    if len(shots) != len(FLIER_PITCHES):
        behind = (f"  - monster_id: {next(iter(monster_rows()))}\n    position: [{PIT_X}, {PARTY_Y - 250:.0f}, 1]\n"
                  f"    yaw_degrees: 270\n    hostile: false\n")
        shots = run_arena(world, work, f"{world}guide_background", behind,
                          [(f"p{k}", p) for k, p in enumerate(FLIER_PITCHES)], 3)
    return {FLIER_PITCHES[int(path.stem.split("-p")[1])]: path for path in shots}


def crop_box(image: Image.Image) -> tuple[int, int, int, int]:
    w, h = image.size
    return int(w * CROP[0]), int(h * CROP[1]), int(w * CROP[2]), int(h * CROP[3])


def best_flier_shot(shots: list[Path], backgrounds: dict[float, Path]) -> Path | None:
    """The shot whose difference from the empty pit lies wholly inside the crop, nearest its middle (else nearest the
    middle at all). Sky pixels (blue, or the white and grey of the clouds, which drift between the shots) never
    count."""
    scored = []
    for path in shots:
        pitch = FLIER_PITCHES[int(path.stem.split("-p")[1])]
        if pitch not in backgrounds:
            continue
        image = Image.open(path).convert("RGB")
        box = crop_box(image)
        size = ((box[2] - box[0]) // 4, (box[3] - box[1]) // 4)
        shot = np.asarray(image.crop(box).resize(size), dtype=np.int16)
        empty = np.asarray(Image.open(backgrounds[pitch]).convert("RGB").crop(box).resize(size), dtype=np.int16)
        r, g, b = shot[..., 0], shot[..., 1], shot[..., 2]
        sky = ((b > r + 12) & (b >= g)) | ((np.abs(r - b) < 18) & (np.abs(g - b) < 18) & (b > 95))
        changed = (np.abs(shot - empty).max(axis=2) > 28) & ~sky
        mask = np.asarray(Image.fromarray((changed * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))) > 0
        rows = np.nonzero(mask)[0]
        if len(rows) < 25:
            continue
        top, bottom = np.percentile(rows, 1), np.percentile(rows, 99)
        inside = top > size[1] * 0.02 and bottom < size[1] * 0.98
        middle = abs((top + bottom) / 2 / size[1] - 0.5)
        scored.append((not inside, middle, path))
    return min(scored)[2] if scored else None


def capture(world: str, out: Path, monster_id: int, size: tuple[float, float, float], closer: float,
            fly: bool, backgrounds: dict[float, Path]) -> tuple[int, bool]:
    radius, height, depth = size
    flier = fly
    if flier:
        distance = (max(150.0, height * 1.5, radius * 2.4) + depth * 0.35) * closer * FLIER_BACK
    else:
        # Small monsters (a rat) come close and are seen a little from above: the camera cannot go lower than the
        # party's eye.
        distance = (max(150.0, height * 1.5, radius * 2.4, (EYE - height * 0.5) * 1.3) + depth * 0.35) * closer
    monster_y = min(PARTY_Y + distance, PIT_NORTH - depth / 2 - 100.0)
    distance = monster_y - PARTY_Y
    monster = (f"  - monster_id: {monster_id}\n    position: [{PIT_X}, {monster_y:.0f}, "
               f"{FLIER_Z if flier else 1.0:.0f}]\n    yaw_degrees: 270\n    hostile: false\n"
               f"    overrides: {{hold_post: \"true\", post_leash_radius: \"0\"}}\n")
    work = out / "work" / str(monster_id)
    if flier:
        shots = run_arena(world, work, f"{world}monster_{monster_id}", monster,
                          [(f"p{k}", p) for k, p in enumerate(FLIER_PITCHES)], 1)
        best = best_flier_shot(shots, backgrounds)
        if best is None and shots:
            # Nothing stands out from the empty pit (a pale or blue flier reads as sky): the shot nearest the aim at
            # a little above its spawn height.
            aim = math.atan2(FLIER_Z + height * 0.6 - EYE, distance) - CROP_AIM
            best = min(shots, key=lambda path: abs(FLIER_PITCHES[int(path.stem.split("-p")[1])] - aim))
    else:
        pitch = math.atan2(height * 0.5 - EYE, distance) - CROP_AIM
        shots = run_arena(world, work, f"{world}monster_{monster_id}", monster, [("portrait", pitch)], 3)
        best = shots[0] if shots else None
    if best is None:
        return monster_id, False
    image = Image.open(best).convert("RGB")
    mm9.remove_crosshair(image)
    image.crop(crop_box(image)).save(out / f"{monster_id}.png")
    return monster_id, True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--world", required=True, choices=sorted(ARENA))
    parser.add_argument("--ids", help="comma-separated monster ids (default: every bestiary monster)")
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--missing", action="store_true", help="only monsters without a portrait yet")
    parser.add_argument("--fliers", action="store_true", help="only the fliers")
    args = parser.parse_args()
    out = ROOT / f"output/{args.world}_site_monsters"
    guide_js = (ROOT / f"output/{args.world}_site/data/guide.js").read_text()
    guide = json.loads(guide_js[guide_js.index("{"):guide_js.rindex("}") + 1])
    ids = [int(i) for i in args.ids.split(",")] if args.ids else [m["id"] for m in guide["monsters"]]
    fliers = {m["id"] for m in guide["monsters"] if m.get("fly")}
    if args.missing:
        ids = [i for i in ids if not (out / f"{i}.png").exists()]
    pictures = monster_rows()
    placed = collision_sizes(args.world, pictures)
    drawn = model_sizes(args.world, pictures)
    sizes = {}
    for monster_id in ids:
        radius, height = placed.get(monster_id, (40.0, 150.0))
        model = drawn.get(monster_id, (0.0, 0.0, 0.0, ""))
        sizes[monster_id] = (max(radius, model[0]), max(height, model[1]), max(radius * 2, model[2]),
                             CLOSER.get(model[3], 1.0) * FARTHER.get(monster_id, 1.0))
    if args.fliers:
        ids = [i for i in ids if i in fliers]
    out.mkdir(parents=True, exist_ok=True)
    backgrounds = flier_backgrounds(args.world, out) if fliers & set(ids) else {}
    with ThreadPoolExecutor(max_workers=min(args.jobs, 3)) as pool:
        for monster_id, ok in pool.map(lambda i: capture(args.world, out, i, sizes[i][:3], sizes[i][3], i in fliers,
                                                         backgrounds), ids):
            print(f"{args.world} {monster_id}: {'ok' if ok else 'no capture'}", file=sys.stderr, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
