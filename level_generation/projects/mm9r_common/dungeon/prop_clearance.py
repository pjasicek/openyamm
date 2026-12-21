#!/usr/bin/env python3
"""
Props clear of the faces they back on (F4 of the player's pins of 2026-12-17,
output/pins_fb/p11_20261217/mm9_geometry_findings.md; ruling Q18). A prop face lying in the plane of a drawn BLV face
over it, a bookcase's back on its wall, a brazier's foot ring on its floor, a lantern's plate on its pillar, flickers
against it. prop_pose.move_to_floor stands every prop CLEARANCE over its support; `settle` then moves each prop of
content.props whose mesh has a face within CLEARANCE of a drawn face's plane, over that face, out along the face's
normal to CLEARANCE (the BLV's integer positions and facings included, as content.entity writes them).

`contacts` is the measurement (scripts/propzf.py of the pin review): prop triangles parallel to a face, within the
window of its plane, at least a fifth of them over the face. `gate` runs it after the compile over every decoration of
the compiled BLV against its drawn faces (not portals, not Invisible ones) and stops the build when a prop still lies
within CLEARANCE of a face over PROPZF_AREA units² (the pin review's threshold), unless overrides.yml
`prop_clearance_gate` names its anchor with a reason. Findings: work/prop_clearance.json and build_report stats.

    python3 level_generation/projects/mm9r_common/dungeon/prop_clearance.py [stem ...]   # installed maps (assets_dev)
        [--assets ROOT] [--list N]
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from dungeon import prop_pose  # noqa: E402
from dungeon.source import ROOT, lt_vector_to_native  # noqa: E402

CLEARANCE = prop_pose.CLEARANCE
COPLANAR = 2e-3             # | |cos| - 1 |: a prop triangle this close to parallel lies in a face's direction
TRIANGLE_AREA = 0.5         # native units²: smaller prop triangles are left out (propzf.py)
OVER_SHARE = 0.2            # a triangle counts when this share of its samples lies over the face
PROPZF_AREA = 4.0           # native units²: the gate's threshold of a prop's area against faces (propzf.py)
SETTLE_ROUNDS = 4
# settle aims this much past CLEARANCE: it sees the converter's faces, the gate the BLV's, whose corners are rounded to
# whole units (Yorwick's pickaxe under a lintel: settled at 1.0, 0.23 in the BLV)
SETTLE_MARGIN = 0.5
INVISIBLE, UNTOUCHABLE = 0x2000, 0x20000000         # game/FaceEnums.h
_RNG = np.random.default_rng(2)
_SAMPLES = _RNG.random((16, 2))
_SAMPLES[_SAMPLES.sum(1) > 1] = 1 - _SAMPLES[_SAMPLES.sum(1) > 1]


class Faces:
    """Drawn faces in native units: rings, unit front normals, plane offsets, boxes and a 2D basis each."""
    def __init__(self, rings: list, ids: list | None = None):
        self.rings, normals, self.ids = [], [], []
        for k, ring in enumerate(rings):
            ring = np.asarray(ring, float)
            normal = np.cross(ring, np.roll(ring, -1, axis=0)).sum(axis=0)
            length = np.linalg.norm(normal)
            if len(ring) < 3 or length < 2.0:
                continue
            self.rings.append(ring)
            normals.append(normal / length)
            self.ids.append(k if ids is None else ids[k])       # the BLV face index, for the reports
        self.normals = np.array(normals).reshape(-1, 3)
        self.offsets = np.array([n @ r[0] for n, r in zip(self.normals, self.rings)])
        self.low = np.array([r.min(0) for r in self.rings]).reshape(-1, 3)
        self.high = np.array([r.max(0) for r in self.rings]).reshape(-1, 3)
        self._flat = {}

    @classmethod
    def from_polygons(cls, project, polygons) -> "Faces":
        """The build's drawn polygons (static, glass, non-solid) as the package writes them: integer native points,
        wound to the polygon's front."""
        rings = []
        for polygon in polygons:
            if polygon.role not in ("static", "glass", "nonsolid"):
                continue
            ring = np.round(project.native(polygon.points))
            front = lt_vector_to_native(polygon.normal)
            if np.cross(ring, np.roll(ring, -1, axis=0)).sum(axis=0) @ front < 0:
                ring = ring[::-1]
            rings.append(ring)
        return cls(rings)

    @classmethod
    def from_blv(cls, blv: dict) -> "Faces":
        """A parsed BLV's drawn faces: no portals, no Invisible faces, no Perception hint glows (untouchable faces with
        a hint cog, perception.py: translucent, drawn only for a party with the Perception for them, and placed by
        the build after the props; their flicker at a door jamb is pin 033's own item)."""
        from dungeon.perception import HINT_COG_BASE
        vertices = np.array([[v["x"], v["y"], v["z"]] for v in blv["vertices"]], float)
        drawn = [f for f in blv["faces"] if not f["is_portal"] and not f["attributes"] & INVISIBLE
                 and not (f["attributes"] & UNTOUCHABLE and f["face_param"]["cog_number"] >= HINT_COG_BASE)]
        return cls([vertices[[k & 0xFFFF for k in f["vertex_indices"]]] for f in drawn], [f["index"] for f in drawn])

    def near(self, low: np.ndarray, high: np.ndarray) -> np.ndarray:
        return np.flatnonzero(np.all(self.high >= low, axis=1) & np.all(self.low <= high, axis=1))

    def flat(self, index: int):
        """(u, v, ring in u v) of a face: its plane basis and its ring there."""
        if index not in self._flat:
            n = self.normals[index]
            a = np.array([1.0, 0, 0]) if abs(n[0]) < 0.9 else np.array([0, 1.0, 0])
            u = np.cross(n, a)
            u /= np.linalg.norm(u)
            v = np.cross(n, u)
            ring = self.rings[index]
            self._flat[index] = (u, v, np.stack([ring @ u, ring @ v], 1))
        return self._flat[index]


def _inside(points: np.ndarray, ring: np.ndarray) -> np.ndarray:
    x, y = points[:, 0], points[:, 1]
    result = np.zeros(len(points), bool)
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i]
        xj, yj = ring[j]
        result ^= ((yi > y) != (yj > y)) & (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi)
        j = i
    return result


def _triangles(points: np.ndarray, triangles: np.ndarray):
    t = points[triangles]
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    area = np.linalg.norm(n, axis=1) / 2
    keep = area > TRIANGLE_AREA
    return t[keep], n[keep] / (2 * area[keep])[:, None], area[keep]


def contacts(points: np.ndarray, triangles: np.ndarray, faces: Faces, below: float = -CLEARANCE,
             above: float = CLEARANCE - 0.01) -> list[dict]:
    """The faces a placed prop mesh (native points, triangles) lies on: per face, the prop triangles parallel to it
    whose plane distance (along the face's front normal) is in (below, above) and which lie over it. Returns
    [{face, distance (the lowest of those triangles), area (their area over the face, units²)}]."""
    if not len(faces.rings):
        return []
    tris, normals, areas = _triangles(points, triangles)
    if not len(tris):
        return []
    found = []
    for index in faces.near(points.min(0) - CLEARANCE, points.max(0) + CLEARANCE):
        n = faces.normals[index]
        distance = tris.mean(axis=1) @ n - faces.offsets[index]
        mask = (np.abs(np.abs(normals @ n) - 1.0) < COPLANAR) & (distance > below) & (distance < above)
        if not mask.any():
            continue
        u, v, ring = faces.flat(index)
        t = tris[mask]
        samples = t[:, :1] + _SAMPLES[None, :, :1] * (t[:, 1:2] - t[:, :1]) + _SAMPLES[None, :, 1:] * (t[:, 2:] - t[:, :1])
        flat = np.stack([samples @ u, samples @ v], -1).reshape(-1, 2)
        share = _inside(flat, ring).reshape(len(t), -1).mean(axis=1)
        over = share > OVER_SHARE
        if over.any():
            found.append({"face": int(index), "distance": float(distance[mask][over].min()),
                          "area": float((share * areas[mask])[over].sum())})
    return found


def push(found: list, faces: Faces, clearance: float = CLEARANCE) -> np.ndarray:
    """The move that takes a prop `clearance` off every face it lies on: per face direction (parallel faces of one
    wall split in pieces count once) the largest move along it, summed over the directions."""
    by_direction = []
    for contact in found:
        n = faces.normals[contact["face"]]
        amount = clearance - contact["distance"]
        for entry in by_direction:
            if entry[0] @ n > 1 - COPLANAR:
                entry[1] = max(entry[1], amount)
                break
        else:
            by_direction.append([n, amount])
    return sum((n * amount for n, amount in by_direction), np.zeros(3))


def quantize(position, move: np.ndarray) -> np.ndarray:
    """A moved entity position in whole units as the BLV stores it: each coordinate rounded on along the move (a 0.4
    rounding back would undo it), a coordinate the move leaves as content.entity rounds it (plan to the nearest, height
    up)."""
    target = np.asarray(position, float) + move
    result = np.array([round(target[0]), round(target[1]), math.ceil(target[2] - 0.05)], float)
    for axis in range(3):
        if move[axis] > 1e-6:
            result[axis] = math.ceil(target[axis] - 1e-6)
        elif move[axis] < -1e-6:
            result[axis] = math.floor(target[axis] + 1e-6)
    return result


_mesh_cache: dict = {}


def placed_mesh(binding: dict, facing: int, position) -> tuple[np.ndarray, np.ndarray]:
    key = (binding["name"], binding["model"], float(binding["height"]), float(binding.get("z_offset", 0)), facing)
    if key not in _mesh_cache:
        _mesh_cache[key] = prop_pose.decoration_mesh(binding, float(facing))
    points, triangles = _mesh_cache[key]
    return points + np.asarray(position, float), triangles


def settle_one(content, binding: dict, facing: int, start, tree: bool = False) -> tuple[np.ndarray, list]:
    """(position, contacts left) of one placed decoration moved off the drawn faces it lies on (settle's rule)."""
    faces = getattr(content, "_drawn_faces", None)
    if faces is None:
        # the rooms' polygons and the movers' as MM9 placed them (Lich Lab's cage fires stood in the cage fronts)
        movers = [polygon for name in content.build.plan["movers"] for polygon in content.source.polygons(name)]
        faces = content._drawn_faces = Faces.from_polygons(content.project, list(content.polygons) + movers)
    position = quantize(np.array(start, float), np.zeros(3))
    found = []
    for _ in range(SETTLE_ROUNDS):
        points, triangles = placed_mesh(binding, facing, position)
        found = contacts(points, triangles, faces, above=CLEARANCE + SETTLE_MARGIN)
        if not found:
            break
        move = push(found, faces, CLEARANCE + SETTLE_MARGIN)
        if tree:
            move = np.array([0.0, 0.0, max(float(move[2]), 0.0)])
        if np.linalg.norm(move) < 1e-6:
            break
        position = quantize(position, move)
    return position, found


def settle(content, placed: list) -> None:
    """content.props' placed props (after move_to_floor) moved off the drawn faces they lie on (the module's rule), in
    whole units with whole-degree facings as content.entity writes them. Trees only rise (a flat root disc a unit over
    the ground: the outdoor regions' mm9v_6tree18, 2026-12-17), pickups and props without a binding stay. A prop
    that cannot be cleared in SETTLE_ROUNDS moves (pressed between two faces) is reported
    (`prop_clearance_unsettled`) and left for the gate. content.entity settles the maps' own entities the same way."""
    report = content.report.setdefault("prop_clearance", {"moved": [], "unsettled": []})
    for item in placed:
        binding = content.binding(item["decoration"])
        if binding is None or content.pickup(item["entry"]) is not None:
            continue
        facing = int(round(item["yaw"])) % 360
        start = np.array(item["position"], float)
        position, found = settle_one(content, binding, facing, start, item["tree"])
        if found:
            report["unsettled"].append({"anchor": item["entry"]["source_name"], "decoration": item["decoration"],
                                        "position": position.astype(int).tolist(),
                                        "contacts": len(found), "area": round(sum(c["area"] for c in found), 1)})
        rounded = quantize(start, np.zeros(3))
        if np.abs(position - rounded).max() > 0:
            report["moved"].append({"anchor": item["entry"]["source_name"], "decoration": item["decoration"],
                                    "move": (position - rounded).tolist()})
        item["position"] = tuple(float(v) for v in position)


# --- The gate --------------------------------------------------------------------------------------------------------
def decoration_rows(mirror) -> dict:
    """decoration list id -> (name, radius, height, flags) from the tables as the engine merges them (engine rows, then
    the MM9 world's contribution; content.decoration_ids). mirror(relative) -> path."""
    world = yaml.safe_load(mirror("worlds/mm9/world.yml").read_text())
    tables = ["engine/data_tables/decoration_data.txt"] + [
        "worlds/mm9/" + c["path"] for c in world.get("tableContributions", []) if c.get("table") == "decorations"]
    rows = {}
    for table in tables:
        for cells in (line.split("\t") for line in mirror(table).read_text(encoding="latin-1").splitlines()):
            if len(cells) > 11 and cells[0].strip().isdigit():
                def number(text):
                    try:
                        return int(text.strip() or 0)
                    except ValueError:
                        return 0
                rows[int(cells[0]) - 1] = (cells[1].strip().lower(), number(cells[4]), number(cells[5]),
                                           number(cells[11]))
    return rows


def bindings(mirror) -> dict:
    """Decoration name -> indoor binding: the MM9 world's (assets_dev's first, as content.binding), then the engine's."""
    found = {}
    for path in (ROOT / "assets_dev/worlds/mm9/models/indoor_decorations.yml",
                 mirror("worlds/mm9/models/indoor_decorations.yml"), mirror("engine/models/indoor_decorations.yml")):
        if path.is_file():
            for b in yaml.safe_load(path.read_text())["decorations"]:
                found.setdefault(b["name"].lower(), b)
    return found


def measure(blv: dict, rows: dict, binds: dict) -> tuple[list, int]:
    """(findings, decorations measured): every decoration of a parsed BLV with a GLB binding whose placed mesh lies
    within CLEARANCE of a drawn face's plane (|distance| < CLEARANCE) over more than PROPZF_AREA units²."""
    faces = Faces.from_blv(blv)
    findings, measured = [], 0
    for entity in blv["entities"]:
        row = rows.get(entity["decoration_list_id"])
        binding = binds.get(row[0]) if row else None
        if binding is None:
            continue
        p = entity["position"]
        if not (ROOT / "assets_source" / binding["model"]).is_file():
            continue
        measured += 1
        points, triangles = placed_mesh(binding, int(entity["facing"]) % 360, (p["x"], p["y"], p["z"]))
        found = contacts(points, triangles, faces, below=-CLEARANCE + 0.01)
        area = sum(c["area"] for c in found)
        if area > PROPZF_AREA:
            findings.append({"anchor": entity["name"], "decoration": row[0], "position": [p["x"], p["y"], p["z"]],
                             "z_offset": binding.get("z_offset", 0), "area": round(area, 1),
                             "closest": round(min(c["distance"] for c in found), 2),
                             "faces": sorted({faces.ids[c["face"]] for c in found})[:6]})
    return findings, measured


def gate(build) -> None:
    """The measurement over the compiled BLV of a build: work/prop_clearance.json, stats `prop_clearance_*`; stops
    the build on a prop not named in overrides.yml `prop_clearance_gate` (anchor: reason)."""
    import review_root
    sys.path.insert(0, str(ROOT))
    from tools.mm_export.map_export import parse_blv_file
    blv = parse_blv_file(build.runtime / build.project.map)["payload"]
    findings, measured = measure(blv, decoration_rows(review_root.mirror_path), bindings(review_root.mirror_path))
    excused = build.project.overrides.get("prop_clearance_gate") or {}
    failing = [f for f in findings if f["anchor"] not in excused]
    build.stats["prop_clearance_measured"] = measured
    build.stats["prop_clearance_findings"] = len(findings)
    build.stats["prop_clearance_failing"] = len(failing)
    settled = build.content.report.get("prop_clearance", {})
    (build.project.work / "prop_clearance.json").write_text(json.dumps(
        {"clearance": CLEARANCE, "measured": measured, "findings": findings, "excused": excused,
         "moved": settled.get("moved", []), "unsettled": settled.get("unsettled", [])}, indent=1) + "\n")
    print(f"prop clearance: {measured} props, {len(settled.get('moved', []))} moved off faces, "
          f"{len(findings)} within {CLEARANCE} of a drawn face ({len(failing)} not excused)", flush=True)
    if failing:
        raise SystemExit("prop clearance gate (dungeon/prop_clearance.py, work/prop_clearance.json): props within "
                         f"{CLEARANCE} of a drawn face: " + ", ".join(f"{f['anchor']} ({f['decoration']}, "
                                                                     f"{f['area']} units²)" for f in failing[:12]))


def main() -> int:
    parser = argparse.ArgumentParser(description="MM9 props within CLEARANCE of a drawn BLV face (F4)")
    parser.add_argument("stems", nargs="*")
    parser.add_argument("--assets", type=Path, default=ROOT / "assets_dev")
    parser.add_argument("--list", type=int, default=8)
    arguments = parser.parse_args()
    sys.path.insert(0, str(ROOT))
    from tools.mm_export.map_export import parse_blv_file

    def mirror(relative):
        return arguments.assets / relative

    rows, binds = decoration_rows(mirror), bindings(mirror)
    maps = arguments.assets / "worlds/mm9/maps"
    stems = arguments.stems or sorted(p.stem for p in maps.glob("*.blv"))
    total = 0
    for stem in stems:
        findings, measured = measure(parse_blv_file(maps / f"{stem}.blv")["payload"], rows, binds)
        total += len(findings)
        print(f"{stem}: {measured} props, {len(findings)} within {CLEARANCE} of a drawn face", flush=True)
        for f in sorted(findings, key=lambda f: -f["area"])[:arguments.list]:
            print("   ", f)
    print(f"total {total}")
    return 1 if total else 0


if __name__ == "__main__":
    raise SystemExit(main())
