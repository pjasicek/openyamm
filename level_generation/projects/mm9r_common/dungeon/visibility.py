#!/usr/bin/env python3
"""
The portal visibility check (F1 of the player's pins, 2026-12-17: output/pins_fb/p11_20261217/mm9_geometry_findings.md).
The engine draws a face only when its sector (or the room behind it, for a face two rooms share) is visible through
the portals from the party's sector and the face lies inside those portals' view. The converter divides the air into
rooms on a voxel grid (16-32 LT), so an opening narrower than a voxel (gaps between floor boards, a slit under a wall,
the gaps between bars) is solid there: two rooms that see each other only through it get no portal, and the faces
behind it are never drawn from the other side. The view shows the clear colour or the sky there: white strips at
thresholds and wall bases, Drangheim City's cage corridor (a room with no portal at all), and Beethoven's black screen
where a floor's room saw its neighbour only past the edge of their portal.

The check stands a party (eye 160 over the floor) on the floors, casts rays all round (a cube map) and walks each ray
through the portal faces it crosses before its first drawn face, as the portal traversal does; a hit on a face of
another sector than the walk ends in is a miss. Translucent and liquid faces are seen through, faces whose texture is
a cut-out (alpha) are checked and seen through. It runs in Blender (BVH rays, visibility_blender.py).

Two uses:
- `Build.visibility_pass` (build.py), on the converter's own rooms before the package is written: each face another
  room sees without a portal takes that room as its room behind (the engine draws it when either is visible), or,
  where a room sees many faces of another (MERGE_FACES) or the other has no portal at all, the two rooms become one.
  Then the check again: `stats["faces_seen_without_portal"]`; and on the compiled BLV (`check_blv`), which fails the
  build over GATE_RAYS rays (`gate_rays`: in sector pairs of GATE_PAIR_RAYS or more).
- The command line, on installed maps:
    python3 level_generation/projects/mm9r_common/dungeon/visibility.py [stem ...] [--assets ROOT] [--spacing N]
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))

EYE_HEIGHT = 160.0          # native: the party's eye over its floor
MAX_DISTANCE = 3000.0       # native: how far a ray looks (holes are seen near their openings)
GRID = 24                   # rays per cube side: GRID² x 6 per origin
SPACING = 160.0             # native: origin grid over the floors
ORIGINS_PER_SECTOR = 48     # at most, spread over the sector's floors (stable choice)
# The converter's pass looks from twice as many eyes a room: the lowest hashes of its own floors' grid cells, which
# hold the compiled map's 48 (the gate's) wherever the two floor sets agree (Chasm of the Dead's shaft, seen from a
# gate eye the pass had not used, 2026-12-17)
PASS_ORIGINS_PER_SECTOR = 2 * ORIGINS_PER_SECTOR
# Both also look from every point of a coarser grid over the floors, uncapped: a big room's 48 or 96 eyes left whole
# stretches of it unwatched, where a hole was seen from (Beethoven's canal halls, rooms 1 and 2, 11 by 12 thousand
# units: pin 144's walkway saw the other hall without a portal, 6 443 rays from a 160 grid, none from the capped
# eyes; a 320 grid over the installed maps found such holes on 8 of the first 18, 2026-12-17). The pass and the gate
# share this grid, so what the gate sees the pass has fixed.
DENSE_SPACING = 320.0
NEAR_PORTAL_REACH = 96.0    # build.PORTAL_NEAR_REACH: portals of the eye's sector this close open the whole view
FLOOR_NORMAL_Z = 0.7
MERGE_FACES = 40            # a room seeing more of another room's faces than this without a portal: one room
GATE_RAYS = 0               # rays on faces seen without a portal that the build accepts (after its fixes)
# A sector pair under this many rays is not counted by the gate (reported in the json): a ray grazing through the
# shared edge of two faces (a T-junction the BVH leaks at) or past a door leaf's edge, not a missing portal (pin 144's
# Beethoven hole was 282 rays, Sturmford City's square over its street 576 a view)
GATE_PAIR_RAYS = 24


def gate_rays(pairs: list) -> int:
    """The rays the gate counts: those of the sector pairs with GATE_PAIR_RAYS or more."""
    return sum(p["rays"] for p in pairs if p["rays"] >= GATE_PAIR_RAYS)


GATE_EYES = "visibility_gate_eyes.json"     # in a project's work: the eyes of the gate's counted misses, kept


def remember_gate_eyes(work: Path, report: dict) -> int:
    """The eyes of the misses in the sector pairs the gate counts, added to work/GATE_EYES (kept across builds): the
    converter's pass looks from them too on the next build (the compiled sectors' floors are not the rooms' floors
    the pass samples: Training Hall's west hall seen from a gate eye the pass had no floor point near). Returns how
    many are new."""
    counted = {(p["seen_from"], p["face_sector"]) for p in report["pairs"] if p["rays"] >= GATE_PAIR_RAYS}
    path = work / GATE_EYES
    eyes = {tuple(eye) for eye in (json.loads(path.read_text()) if path.exists() else [])}
    new = {tuple(m["eye"]) for m in report["misses"]
           if m.get("eye") and (m["walk_sector"], m["face_room"]) in counted} - eyes
    if new:
        path.write_text(json.dumps(sorted(eyes | new)) + "\n")
    # and each miss itself (eye, point on the face): the next build shares that face with the eye's room, or merges
    # the two rooms (apply_gate_misses), as the converter's rays may not find what the compiled map shows
    path = work / GATE_MISSES
    seen = {(tuple(m[0]), tuple(m[1])) for m in (json.loads(path.read_text()) if path.exists() else [])}
    misses = {(tuple(m["eye"]), tuple(m["point"])) for m in report["misses"]
              if m.get("eye") and (m["walk_sector"], m["face_room"]) in counted} - seen
    if misses:
        path.write_text(json.dumps(sorted(seen | misses)) + "\n")
    return len(new) + len(misses)


GATE_MISSES = "visibility_gate_misses.json"   # in a project's work: [[eye, point]] of the gate's counted misses


def _holds(polygon, target: np.ndarray) -> bool:
    """A polygon (LT) whose plane and outline hold a point (LT), within a unit."""
    low, high = polygon.points.min(0) - 2.0, polygon.points.max(0) + 2.0
    if (target < low).any() or (target > high).any():
        return False
    if abs(float(polygon.normal @ (target - polygon.points[0]))) > 1.0:
        return False
    axis = int(np.argmax(np.abs(polygon.normal)))
    keep = [k for k in range(3) if k != axis]
    return _inside(polygon.points[:, keep], *target[keep])


def apply_gate_misses(build) -> None:
    """The misses an earlier build's gate kept (remember_gate_eyes): the face at each point (the build polygon whose
    plane and outline hold it) takes the eye's room as its room behind; a face no polygon holds (a mover's) or one
    with another room behind merges the two rooms (Training Hall's cog face across its doorway, Drangheim Prison's
    door 5, Chasm of the Dead's shaft). Stats `visibility_gate_misses_shared`, `_merged`."""
    path = build.project.work / GATE_MISSES
    if not path.exists():
        return
    project, grid, labels, stats = build.project, build.grid, build.labels, build.stats

    def room_at(native) -> int:
        cell = grid.index(project.lt_from_native(np.asarray(native, float))[None])[0]
        return int(labels[cell[0], cell[1], cell[2]])

    merges = {}
    for eye, point in json.loads(path.read_text()):
        viewer = room_at(eye)
        if viewer <= 0:
            continue
        target = project.lt_from_native(np.asarray(point, float))
        holders = [polygon for polygon in build.polygons if _holds(polygon, target)]   # a cog face on its wall too
        others = [int(h.label) for h in holders if h.label > 0 and h.label != viewer]
        if not others:          # a mover's face (a leaf's cut side, a door flush with the viewer's wall): its room
            for name in build.plan["movers"]:
                owner, _, polygons = mover_rooms(build, name)
                if owner <= 0 or owner == viewer or not polygons:
                    continue
                points = np.concatenate([polygon.points for polygon in polygons])
                if (target >= points.min(0) - 2.0).all() and (target <= points.max(0) + 2.0).all():
                    others.append(owner)
                    break
        for holder in holders:
            if holder.label > 0 and holder.label != viewer and holder.role == "static" \
                    and holder.notes.get("back_label", viewer) == viewer:
                if holder.notes.get("back_label") != viewer:
                    holder.notes["back_label"] = viewer
                    stats["visibility_gate_misses_shared"] += 1
                others.remove(int(holder.label))
        for other in others:
            x, y = viewer, int(other)
            while x in merges:
                x = merges[x]
            while y in merges:
                y = merges[y]
            if y > 0 and x != y:
                merges[max(x, y)] = min(x, y)
                stats["visibility_gate_misses_merged"] += 1
    if merges:
        merge_rooms(build, merges)
INVISIBLE, UNTOUCHABLE, INDOOR_SKY = 0x2000, 0x20000000, 0x00400000


def blender() -> str:
    return os.environ.get("BLENDER", "blender")


def _inside(ring: np.ndarray, x: float, y: float) -> bool:
    hit = False
    for (x1, y1), (x2, y2) in zip(ring, np.roll(ring, -1, axis=0)):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            hit = not hit
    return hit


def floor_origins(floors: list, spacing: float, per_sector: int, accept=None) -> tuple[np.ndarray, np.ndarray]:
    """Feet points on a grid over the floors [(points (n, 3) native, sector)], at most `per_sector` per sector (a
    stable spread), each passing `accept(eye)` (reachable air) when given."""
    by_sector = defaultdict(list)
    seen = set()
    for points, sector in floors:
        normal = np.cross(points - points.mean(0), np.roll(points, -1, 0) - points.mean(0)).sum(0)
        length = np.linalg.norm(normal)
        if length < 1e-6 or normal[2] / length < FLOOR_NORMAL_Z:
            continue
        normal = normal / length
        flat = points[:, :2]
        low, high = flat.min(0), flat.max(0)
        xs = np.arange(np.ceil(low[0] / spacing) * spacing, high[0], spacing)
        ys = np.arange(np.ceil(low[1] / spacing) * spacing, high[1], spacing)
        candidates = [(x, y) for x in xs for y in ys if _inside(flat, x, y)] or [tuple(flat.mean(0))]
        for x, y in candidates:
            z = points[0, 2] - (normal[0] * (x - points[0, 0]) + normal[1] * (y - points[0, 1])) / normal[2]
            key = (round(x / spacing * 2), round(y / spacing * 2), round(z / 96.0))
            if key in seen:
                continue
            seen.add(key)
            if accept is not None and not accept(np.array([x, y, z + EYE_HEIGHT])):
                continue
            by_sector[int(sector)].append((x, y, z))
    feet, sectors = [], []
    for sector, points in sorted(by_sector.items()):
        if len(points) > per_sector:
            # a spread fixed by the points' places alone (a hash of their grid cells), so the converter's rooms and
            # the compiled map's sectors (the same air, other face lists) are looked from at the same eyes
            def spread(point):
                ix, iy, iz = (int(round(v)) for v in (point[0] / spacing, point[1] / spacing, point[2] / 96.0))
                return ((ix * 73856093) ^ (iy * 19349663) ^ (iz * 83492791)) & 0xFFFFFFFF
            points = sorted(points, key=spread)[:per_sector]
        feet += points
        sectors += [sector] * len(points)
    return np.array(feet, float).reshape(-1, 3), np.array(sectors, np.int32)


def gate_origins(floors: list, spacing: float, per_sector: int, accept=None,
                 dense: float | None = DENSE_SPACING) -> tuple[np.ndarray, np.ndarray]:
    """The capped spread of floor_origins plus every point of the uncapped `dense` grid (DENSE_SPACING)."""
    feet, sectors = floor_origins(floors, spacing, per_sector, accept)
    if dense:
        more, more_sectors = floor_origins(floors, dense, 1 << 30, accept)
        feet, sectors = np.concatenate([feet, more]), np.concatenate([sectors, more_sectors])
    return feet, sectors


def near_open(feet: np.ndarray, sectors: np.ndarray, portals: list) -> np.ndarray:
    """Per origin, up to four sectors the near-portal rule opens: the other side of each portal of the eye's sector
    within NEAR_PORTAL_REACH of the eye. portals: [(points native, front, back)]."""
    result = -np.ones((len(feet), 4), np.int32)
    if not len(feet):
        return result
    eyes = feet + np.array([0.0, 0.0, EYE_HEIGHT])
    for points, front, back in portals:
        low, high = points.min(0) - NEAR_PORTAL_REACH, points.max(0) + NEAR_PORTAL_REACH
        near = np.flatnonzero((eyes >= low).all(1) & (eyes <= high).all(1) & np.isin(sectors, (front, back)))
        for k in near:
            other = back if sectors[k] == front else front
            row = result[k]
            if other not in row:
                free = np.flatnonzero(row < 0)
                if len(free):
                    row[free[0]] = other
    return result


def run_blender(faces: list, feet: np.ndarray, sectors: np.ndarray, opened: np.ndarray, work: Path,
                grid: int = GRID) -> dict:
    """faces: [(points native, room, back, kind)] (kind 0 opaque, 1 portal, 2 cut-out, 3 ignored, 4 occluder only).
    Returns the
    Blender script's report."""
    tris, tri_face = [], []
    rooms, backs, kinds = [], [], []
    for index, (points, room, back, kind) in enumerate(faces):
        rooms.append(room)
        backs.append(back)
        kinds.append(kind)
        if kind == 3:
            continue
        for k in range(1, len(points) - 1):
            tris.append((points[0], points[k], points[k + 1]))
            tri_face.append(index)
    work.mkdir(parents=True, exist_ok=True)
    data = work / "visibility_in.npz"
    out = work / "visibility_out.json"
    np.savez(data, tris=np.array(tris, float).reshape(-1, 3, 3), tri_face=np.array(tri_face, np.int64),
             face_room=np.array(rooms, np.int64), face_back=np.array(backs, np.int64),
             face_kind=np.array(kinds, np.int64), origins=feet, origin_sector=sectors, near_open=opened,
             eye_height=EYE_HEIGHT, max_distance=MAX_DISTANCE, grid=grid)
    result = subprocess.run([blender(), "-b", "--factory-startup", "--python-exit-code", "1", "--python",
                             str(HERE / "visibility_blender.py"), "--", str(data), str(out)],
                            capture_output=True, text=True)
    if result.returncode != 0 or not out.exists():
        raise SystemExit("visibility check failed in Blender:\n" + result.stdout[-3000:] + result.stderr[-3000:])
    for line in result.stdout.splitlines():
        if line.startswith("visibility:"):
            print(line, flush=True)
    report = json.loads(out.read_text())
    data.unlink()
    return report


# --- Cut-out textures -------------------------------------------------------------------------------------------------

_CUTOUT = {}


def cutout_texture(alias: str) -> bool:
    """A texture with alpha holes (bars, grilles, fences): its x2 PNG has alpha under 128 on 2 % of its texels."""
    key = alias.lower()
    if key not in _CUTOUT:
        _CUTOUT[key] = False
        from PIL import Image
        for folder in ("assets_source/worlds/mm9/textures_x2", "assets_dev/worlds/mm9/textures_x2"):
            path = ROOT / folder / f"{key}.png"
            if path.exists():
                image = Image.open(path)
                if image.mode in ("RGBA", "LA"):
                    alpha = np.asarray(image)[..., -1]
                    _CUTOUT[key] = bool((alpha < 128).mean() >= 0.02)
                break
    return _CUTOUT[key]


# --- Installed / compiled BLVs ------------------------------------------------------------------------------------

class AirFilter:
    """Reachable air of a conversion (work/air_voxels.npz, LT voxels) for native points."""
    def __init__(self, path: Path):
        data = np.load(path)
        shape = tuple(int(v) for v in data["shape"])
        self.air = np.unpackbits(data["air"])[:int(np.prod(shape))].reshape(shape).astype(bool)
        self.origin, self.size = np.asarray(data["origin"], float), float(data["size"])
        self.offset, self.scale = np.asarray(data["offset"], float), float(data["scale"])

    def __call__(self, point: np.ndarray) -> bool:
        x, y, z = point
        lt = np.array([(x + self.offset[0]) / self.scale, (z + self.offset[2]) / self.scale,
                       (y + self.offset[1]) / self.scale])
        cell = np.floor((lt - self.origin) / self.size).astype(int)
        if (cell < 0).any() or (cell >= np.array(self.air.shape)).any():
            return False
        return bool(self.air[tuple(cell)])


def blv_faces(blv: dict, scene: dict) -> tuple[list, list, list]:
    """(faces for run_blender, floors [(points, sector)], portals [(points, front, back)]) of a BLV and its scene."""
    sys.path.insert(0, str(HERE.parent))
    import liquids
    liquid_names = liquids.mm9_liquid_textures()
    retextured = {entry["face_index"]: entry["texture_name"].lower()
                  for entry in (scene.get("initial_state") or {}).get("face_attribute_overrides") or []
                  if entry.get("texture_name")}
    translucent = {face for entry in scene.get("translucent_faces") or [] for face in entry.get("faces", [])}
    # an open sky's faces (IndoorSky, city/hooks.py) are not drawn: the sky shows where they are, seen or not
    sky = set()
    if (scene.get("sky") or {}).get("mode") == "open":
        sky = {entry["face_index"] for entry in (scene.get("initial_state") or {}).get("face_attribute_overrides") or []
               if int(entry.get("legacy_attributes", 0)) & INDOOR_SKY}
    vertices = np.array([[v["x"], v["y"], v["z"]] for v in blv["vertices"]], float)
    faces, floors, portals = [], [], []
    for face in blv["faces"]:
        points = vertices[[k & 0xFFFF for k in face["vertex_indices"]]]
        room, back = int(face["room_number"]), int(face["room_behind_number"])
        texture = retextured.get(face["index"], face["texture_name"].lower())
        if len(points) < 3:
            kind = 3
        elif face["is_portal"]:
            kind = 1
            portals.append((points, room, back))
        elif face["attributes"] & INVISIBLE or face["index"] in translucent or texture in liquid_names:
            kind = 3
        elif face["index"] in sky or face["attributes"] & INDOOR_SKY:
            kind = 4
        else:
            kind = 2 if cutout_texture(face["texture_name"]) else 0
        faces.append((points, room, back, kind))
        if kind != 1 and len(points) >= 3 and not face["attributes"] & UNTOUCHABLE and room > 0 \
                and texture not in liquid_names:
            floors.append((points, room))
    return faces, floors, portals


def project_work(stem: str) -> Path | None:
    for name in (f"mm9r_{stem}", f"mm9r_{stem}_blv"):
        work = ROOT / "level_generation/projects" / name / "work"
        if (work / "air_voxels.npz").exists():
            return work
    return None


def check_blv(blv_path: Path, scene: dict, work: Path, air: Path | None = None, spacing: float = SPACING,
              per_sector: int = ORIGINS_PER_SECTOR, grid: int = GRID, dense: float | None = DENSE_SPACING) -> dict:
    from tools.mm_export.map_export import parse_blv_file
    blv = parse_blv_file(blv_path)["payload"]
    faces, floors, portals = blv_faces(blv, scene)
    accept = AirFilter(air) if air is not None and air.exists() else None
    feet, sectors = gate_origins(floors, spacing, per_sector, accept, dense)
    report = run_blender(faces, feet, sectors, near_open(feet, sectors, portals), work, grid)
    report["pairs"] = summarise(report["misses"])
    return report


def summarise(misses: list) -> list:
    """Misses per (sector the ray was in, sector of the face it hit): rays, faces, an example."""
    pairs = defaultdict(lambda: {"rays": 0, "faces": set(), "origins": set(), "example": None})
    for miss in misses:
        entry = pairs[(miss["walk_sector"], miss["face_room"])]
        entry["rays"] += miss["rays"]
        entry["faces"].add(miss["face"])
        entry["origins"].add(miss["origin_sector"])
        if entry["example"] is None:
            entry["example"] = {"eye": miss.get("eye"), "point": miss["point"], "face": miss["face"]}
    return [{"seen_from": key[0], "face_sector": key[1], "rays": value["rays"], "faces": len(value["faces"]),
             "origin_sectors": sorted(value["origins"])[:8], "example": value["example"]}
            for key, value in sorted(pairs.items(), key=lambda kv: -kv[1]["rays"])]


# --- The converter's pass ---------------------------------------------------------------------------------------------

def mover_rooms(build, name: str) -> tuple[int, int, list]:
    """(owner label, label across, drawn polygons) of a mover as movers.py and destructibles.py place it: the room at
    its middle (or `owner_lt`), a door whose middle lies in a third room the rooms on its two sides (side_rooms)."""
    from .movers import side_rooms
    from .water import liquid_texture
    polygons = [polygon for polygon in build.source.polygons(name)
                if polygon.role == "static" and not liquid_texture(polygon.texture)]
    if not polygons:
        return 0, 0, []
    rooms, rule = build.rooms, build.plan["movers"][name]
    points = np.concatenate([polygon.points for polygon in polygons])
    owner = int(rooms.owner(rule.get("owner_lt", (points.min(0) + points.max(0)) / 2)))
    sides = [int(room[len("room_r"):]) for room in side_rooms(points, rooms)]
    if owner not in sides and sides[0] != sides[1] and rule.get("motion") != "break" and "owner_lt" not in rule:
        owner = sides[0]
    across = next((room for room in sides if room != owner), owner)
    return owner, across, polygons


def _build_faces(build) -> tuple[list, list, list]:
    """(faces, floors, portals) of a build's rooms in native units: run_blender's input from build.polygons (their
    labels, rooms behind and roles) and build.portals (their face rings and rooms)."""
    from .rooms import portal_face_ring
    from .water import liquid_texture
    project = build.project
    faces, floors, portals = [], [], []
    for polygon in build.polygons:
        points = project.native(polygon.points)
        room = int(polygon.label)
        back = int(polygon.notes.get("back_label", room))
        # a liquid's surface is seen through (its bed under it is a floor, often of a liquid-named texture: slime_0000)
        surface = liquid_texture(polygon.texture) and (polygon.role == "nonsolid"
                                                       or polygon.texture.lower().endswith(".spr"))
        if polygon.role in ("glass", "invisible", "barrier") or room <= 0 or surface:
            kind = 3
        else:
            alias = build.source.aliases.get(polygon.texture.lower(), {}).get("alias", "")
            kind = 2 if alias and cutout_texture(alias) else 0
        faces.append((points, room, back, kind))
        if polygon.role == "static" and room > 0 and polygon.normal[1] >= FLOOR_NORMAL_Z:
            floors.append((points[::-1], room))         # native is mirrored (y and z swap): wound up again
    # the movers (doors, hatches, lifts) are built after the rooms: their DAT polygons as they stand in the source,
    # in the rooms movers.py will give them (the room at the middle of the mover, or the two on its sides when that
    # is a third: side_rooms) and checked as the gate checks the compiled doors (Drangheim Prison's door 5, its side
    # in the cell block's corridor); a door's doorway is a portal either way. A mover face seen without a portal
    # merges the two rooms (visibility_pass): the mover is no polygon of the rooms to share.
    for name in build.plan["movers"]:
        owner, across, polygons = mover_rooms(build, name)
        kind = 0 if owner > 0 and across > 0 else 4
        for polygon in polygons:
            faces.append((project.native(polygon.points), owner, across, kind))
    for portal in build.portals:
        front, back = (int(v) for v in portal.get("rooms", (0, 0))[:2])
        if not front or not back or front == back:
            continue
        points = project.native(portal_face_ring(portal))
        faces.append((points, front, back, 1))
        portals.append((points, front, back))
    return faces, floors, portals


def _check_build(build, work: Path) -> dict:
    faces, floors, portals = _build_faces(build)
    grid, labels, project = build.grid, build.labels, build.project

    def accept(eye: np.ndarray) -> bool:
        cell = grid.index(project.lt_from_native(eye)[None])[0]
        return bool(labels[cell[0], cell[1], cell[2]] > 0)

    feet, sectors = gate_origins(floors, SPACING, PASS_ORIGINS_PER_SECTOR, accept)
    remembered = project.work / GATE_EYES
    if remembered.exists():                     # the eyes an earlier build's gate saw holes from (remember_gate_eyes)
        extra, rooms = [], []
        for eye in json.loads(remembered.read_text()):
            eye = np.array(eye, float)
            cell = grid.index(project.lt_from_native(eye)[None])[0]
            room = int(labels[cell[0], cell[1], cell[2]])
            if room > 0:
                extra.append(eye - [0.0, 0.0, EYE_HEIGHT])
                rooms.append(room)
        if extra:
            feet = np.concatenate([feet, np.array(extra)])
            sectors = np.concatenate([sectors, np.array(rooms, np.int32)])
            build.stats["visibility_gate_eyes_used"] = len(extra)
    report = run_blender(faces, feet, sectors, near_open(feet, sectors, portals), work)
    report["pairs"] = summarise(report["misses"])
    return report


def merge_rooms(build, merges: dict) -> None:
    """Rooms merged into others ({room: into}, chains resolved): the voxel labels, the polygons' rooms and rooms
    behind, the glass rooms and the portals' rooms."""
    def find(room: int) -> int:
        while room in merges:
            room = merges[room]
        return room
    lookup = np.arange(int(build.labels.max()) + 1, dtype=build.labels.dtype)
    for room in merges:
        if room < len(lookup):
            lookup[room] = find(room)
    build.labels[...] = lookup[build.labels]
    for polygon in build.polygons + build.dropped_polygons:
        if polygon.label > 0:
            polygon.label = find(int(polygon.label))
        if "back_label" in polygon.notes:
            polygon.notes["back_label"] = find(int(polygon.notes["back_label"]))
            if polygon.notes["back_label"] == polygon.label:
                del polygon.notes["back_label"]
        if "glass_room" in polygon.notes:
            polygon.notes["glass_room"] = find(int(polygon.notes["glass_room"]))
    for portal in build.portals:
        if "rooms" in portal:
            portal["rooms"] = tuple(find(int(v)) if v else v for v in portal["rooms"])


def visibility_pass(build, rounds: int = 3) -> dict:
    """The converter's fix (module note): faces seen without a portal take the viewer's room as their room behind, or
    the two rooms merge; then the check again, up to `rounds` times. Returns the last check's summary."""
    work = build.project.work / "visibility"
    stats, log = build.stats, {"rounds": []}
    apply_gate_misses(build)
    for round_index in range(rounds):
        report = _check_build(build, work)
        misses = report["misses"]
        rays = sum(m["rays"] for m in misses)
        log["rounds"].append({"rays": rays, "pairs": report["pairs"][:20]})
        if round_index == 0:
            stats["faces_seen_without_portal_rays_before"] = rays
        if not misses or round_index == rounds - 1:
            break
        with_portal = Counter()
        for portal in build.portals:
            front, back = (int(v) for v in portal.get("rooms", (0, 0))[:2])
            if front and back and front != back:
                with_portal[front] += 1
                with_portal[back] += 1
        seen = defaultdict(set)                     # (viewer room, face room) -> polygon indices
        for miss in misses:
            seen[(int(miss["origin_sector"]), int(miss["face_room"]))].add(int(miss["face"]))
        merges = {}
        for (viewer, room), indices in sorted(seen.items(), key=lambda kv: -len(kv[1])):
            if room <= 0 or viewer <= 0 or viewer == room:
                continue
            polygons = [build.polygons[i] for i in indices if i < len(build.polygons)]
            conflict = any(p.notes.get("back_label", viewer) != viewer for p in polygons)
            mover = len(polygons) < len(indices)            # a mover's face (_build_faces): the rooms merge
            if not with_portal[room] or len(polygons) > MERGE_FACES or conflict or mover:
                a, b = viewer, room
                while a in merges:
                    a = merges[a]
                while b in merges:
                    b = merges[b]
                if a != b:
                    merges[max(a, b)] = min(a, b)
                    stats["rooms_merged_seen_without_portal"] += 1
                continue
            for polygon in polygons:
                if polygon.notes.get("back_label") != viewer:
                    polygon.notes["back_label"] = viewer
                    stats["faces_shared_seen_without_portal"] += 1
        if merges:
            merge_rooms(build, merges)
            log.setdefault("merges", []).append({str(k): v for k, v in merges.items()})
    stats["faces_seen_without_portal_rays"] = rays
    (build.project.work / "visibility.json").write_text(json.dumps(log, indent=1) + "\n")
    print(f"visibility: {stats['faces_seen_without_portal_rays_before']} rays on faces seen without a portal before, "
          f"{rays} after ({stats['faces_shared_seen_without_portal']} faces shared, "
          f"{stats['rooms_merged_seen_without_portal']} room merges)", flush=True)
    return log


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="portal visibility check on installed MM9 BLVs")
    parser.add_argument("stems", nargs="*")
    parser.add_argument("--assets", type=Path, default=ROOT / "assets_dev")
    parser.add_argument("--spacing", type=float, default=SPACING)
    parser.add_argument("--per-sector", type=int, default=ORIGINS_PER_SECTOR)
    parser.add_argument("--grid", type=int, default=GRID)
    parser.add_argument("--dense", type=float, default=DENSE_SPACING, help="uncapped grid spacing (0: none)")
    parser.add_argument("--out", type=Path, default=None, help="folder for <stem>.json reports")
    arguments = parser.parse_args(argv)
    maps = arguments.assets / "worlds/mm9/maps"
    stems = arguments.stems or sorted(p.stem for p in maps.glob("*.blv"))
    failed = 0
    with tempfile.TemporaryDirectory() as scratch:
        for stem in stems:
            scene = json.loads((maps / f"{stem}.scene.yml").read_text())
            work = project_work(stem)
            report = check_blv(maps / f"{stem}.blv", scene, Path(scratch),
                               work / "air_voxels.npz" if work else None, arguments.spacing, arguments.per_sector,
                               arguments.grid, arguments.dense or None)
            rays = sum(p["rays"] for p in report["pairs"])
            failed += gate_rays(report["pairs"]) > GATE_RAYS
            print(f"{stem}: {rays} rays on faces seen without a portal ({gate_rays(report['pairs'])} counted), "
                  f"{len(report['pairs'])} sector pairs"
                  + ("" if work else " (no air voxels: every floor is an origin)"), flush=True)
            for pair in report["pairs"][:6]:
                print(f"    {pair}")
            if arguments.out:
                arguments.out.mkdir(parents=True, exist_ok=True)
                (arguments.out / f"{stem}.json").write_text(json.dumps(report, indent=1) + "\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
