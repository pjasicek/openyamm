#!/usr/bin/env python3
"""
Box colliders for long MM9 furniture (F5 of the player's pins of 2026-12-17,
output/pins_fb/p11_20261217/mm9_geometry_findings.md; ruling Q15). The engine collides with an indoor decoration as
one cylinder of its table radius and height (IndoorWorldRuntime::decorationMovementColliders), and an MM9 row's
radius is half the smaller side of its prop (the props projects' tables.py): the party walked into the ends of
bookcases, cabinets, benches and beds. Converter only, no engine change:

- `add` (Build.run, after the population, before the package is written): every solid MM9 prop (an `mm9_`
  decoration whose row has a radius and a height and is not MoveThrough or DontDraw) whose footprint reaches more than
  OVERREACH times its radius from its position, along its own axes, gets the four sides of its footprint box as
  Invisible (not Untouchable) faces in its room (node TRIGGER_propbox_<room>), so the party, monsters and missiles
  stop at them. The box is the prop's GLB as the engine draws it (binding height, facing), its plan extent over the
  lowest FOOTPRINT_HEIGHT of it, inset INSET; the sides run from its base up to SIDE_HEIGHT over it at most. No top face.
  The cylinder stays (a per-placement radius needs an engine change: the radius is the decoration row's). Props with
  an event or a SetSprite key (evt.SetSprite, MoveDecoration, AimDecoration) keep their cylinder alone: the faces would
  stay where the prop was hidden or moved. A destructible prop's box faces carry its key as their cog and its scene
  entry names them (destructibles.scene_entries), so they go when it breaks (flower boxes, pin 106 of 2026-12-17).
  The lamp posts without a radius (POSTS) get the box of their post. Pickups are world items, not decorations.
- `gate` (after the compile): every such prop of the compiled BLV whose footprint reaches past OVERREACH times its
  radius must have Invisible, collidable faces along all four sides of its box; the build stops on one that has not,
  unless overrides.yml `prop_collider_gate` names its anchor with a reason. work/prop_colliders.json lists the boxes,
  the skipped props and the props whose cylinder sticks out of their box by more than OVERHANG.

    python3 level_generation/projects/mm9r_common/dungeon/prop_colliders.py [stem ...]   # installed maps (assets_dev)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from dungeon import prop_pose  # noqa: E402
from dungeon.prop_clearance import INVISIBLE, UNTOUCHABLE, bindings, decoration_rows  # noqa: E402
from dungeon.source import ROOT  # noqa: E402

OVERREACH = 1.2             # a footprint reaching past this times the radius gets a box (ruling Q15: more than 20 %)
INSET = 2.0                 # native units: the box sides stand this far inside the drawn footprint
SIDE_HEIGHT = 256.0         # native units: the sides' height at most
FOOTPRINT_HEIGHT = 96.0     # native units: the footprint is the plan extent of the lowest this of a prop (the body the
                            # party walks into, not a lamp post's arms or a training dummy's)
OVERHANG = 16.0             # native units: a cylinder sticking out of its box past this is listed (not fixed)
SIDE_REACH = 1.5            # native units: the gate finds a side's face within this of its plane
MOVE_THROUGH, DONT_DRAW = 0x0001, 0x0002
NODE = "TRIGGER_propbox_"
# Lamp posts whose row has no radius: their origin is the middle of their footprint, under the arm, so a cylinder would
# stop the party in the air beside the post. The box of the lowest FOOTPRINT_HEIGHT is the post itself (Thjorgard's lamp
# posts, pin 134 of 2026-12-17).
POSTS = ("mm9_lamppost1", "mm9_lamppost2")

_box_cache: dict = {}


def footprint_box(binding: dict):
    """(low xy, high xy, base z, top z) of a decoration's GLB placed at facing 0 at the origin (prop_pose
    .decoration_mesh): the plan extent of its triangles between its lowest point and FOOTPRINT_HEIGHT over it, and the
    height the sides run to (its top, SIDE_HEIGHT over its base at most)."""
    key = (binding["model"], float(binding["height"]), float(binding.get("z_offset", 0)))
    if key not in _box_cache:
        points, triangles = prop_pose.decoration_mesh(binding, 0.0)
        bottom = float(points[:, 2].min())
        top = min(float(points[:, 2].max()), bottom + SIDE_HEIGHT)
        slab = min(top, bottom + FOOTPRINT_HEIGHT)
        t = points[triangles]
        pieces = [t[(t[:, :, 2] >= bottom) & (t[:, :, 2] <= slab)][:, :2]]
        for a, b in ((0, 1), (1, 2), (2, 0)):
            p, q = t[:, a], t[:, b]
            dz = q[:, 2] - p[:, 2]
            for level in (bottom, slab):
                with np.errstate(divide="ignore", invalid="ignore"):
                    s = (level - p[:, 2]) / dz
                keep = (np.abs(dz) > 1e-9) & (s >= 0) & (s <= 1)
                pieces.append((p[keep] + s[keep, None] * (q[keep] - p[keep]))[:, :2])
        plan = np.concatenate(pieces)
        _box_cache[key] = (plan.min(0), plan.max(0), bottom, top)
    return _box_cache[key]


def post(name: str) -> bool:
    """A lamp post of POSTS, at any scale (mm9_lamppost2_x140)."""
    return name in POSTS or name.rsplit("_x", 1)[0] in POSTS


def solid(name: str, row, event: int, cog: int, breakable=()) -> str | None:
    """Why a decoration gets no box ("not mm9", "not solid", "event"), or None when it is a candidate. breakable: the
    SetSprite keys of the destructible props, whose box faces carry the key and go with the prop."""
    if row is None or not name.startswith("mm9_"):
        return "not mm9"
    _, radius, height, flags = row
    if flags & (MOVE_THROUGH | DONT_DRAW) or not post(name) and (radius <= 0 or height <= 0):
        return "not solid"
    if event or cog and cog not in breakable:
        return "event"
    return None


def breakable_keys(build) -> set[int]:
    """The SetSprite keys of the build's destructible props (destructibles.py)."""
    return {int(cog) for cog, _ in getattr(build.content, "destructible_props", {}).values()}


def reach(box) -> float:
    """How far the footprint reaches from the position along the prop's own axes."""
    low, high = box[0], box[1]
    return float(max(np.abs(low).max(), np.abs(high).max()))


def overhang(box, radius: float) -> float:
    """How far the cylinder sticks out of the box past its nearest side."""
    low, high = box[0], box[1]
    return float(max(radius + low[0], radius - high[0], radius + low[1], radius - high[1], 0.0))


def corners(box, facing: int, position) -> np.ndarray:
    """The box's plan corners, inset, counter-clockwise, turned by facing about the position (native)."""
    low, high = np.array(box[0], float), np.array(box[1], float)
    for axis in range(2):
        if high[axis] - low[axis] > 2 * INSET + 2:
            low[axis] += INSET
            high[axis] -= INSET
    local = np.array([[low[0], low[1], 0], [high[0], low[1], 0], [high[0], high[1], 0], [low[0], high[1], 0]])
    return (local @ prop_pose._rotation(float(facing)).T)[:, :2] + np.asarray(position, float)[:2]


def sides(box, facing: int, position) -> list[np.ndarray]:
    """The four side quads (native, whole units), wound so their front faces out of the box."""
    plan = np.round(corners(box, facing, position))
    z = float(position[2])
    low, high = round(z + box[2]), round(z + box[3])
    quads = []
    for k in range(4):
        a, b = plan[k], plan[(k + 1) % 4]
        quads.append(np.array([[a[0], a[1], low], [b[0], b[1], low], [b[0], b[1], high], [a[0], a[1], high]]))
    return quads


def add(build) -> None:
    """The box sides of every long solid MM9 prop of the build's population (the module's rule), as Invisible faces in
    its room's TRIGGER_propbox_ node. Summary in content.report["prop_colliders"]."""
    import review_root
    rows = {row[0]: row for row in decoration_rows(review_root.mirror_path).values()}
    package, content = build.package, build.content
    report = content.report.setdefault("prop_colliders", {"boxes": [], "skipped": [], "no_room": [],
                                                           "overhang": []})
    breakable = breakable_keys(build)
    for entry in content.report["decorations"]:
        name, cog = entry["decoration"], int(entry.get("cog", 0) or 0)
        why = solid(name, rows.get(name), entry.get("event", 0), cog, breakable)
        binding = content.binding(name)
        if why == "not mm9" or why == "not solid" or binding is None:
            continue
        box = footprint_box(binding)
        radius = rows[name][1]
        if reach(box) <= OVERREACH * radius:
            continue
        if why:
            report["skipped"].append({"anchor": entry["anchor"], "decoration": name, "why": why})
            continue
        rid = entry["room"]
        if rid not in build.present:
            report["no_room"].append({"anchor": entry["anchor"], "decoration": name, "room": rid})
            continue
        node = NODE + (f"cog{cog}_" if cog else "") + rid[5:]
        if node not in package.room_nodes[rid]:
            package.room_nodes[rid].append(node)
            package.metadata["surfaces"].append(dict({"id": node[8:], "source_node": node, "flags": ["invisible"]},
                                                     **({"cog_number": cog} if cog else {})))
        if cog:
            report.setdefault("breakable", []).append(cog)
        material = package.marker_material()
        for quad in sides(box, int(entry.get("facing", 0)), entry["position"]):
            package.add_raw(node, quad, material)
        build.stats["prop_collider_faces"] += 4
        report["boxes"].append({"anchor": entry["anchor"], "decoration": name, "room": rid, "radius": radius,
                                "reach": round(reach(box), 1)})
        if radius > 0 and overhang(box, radius) > OVERHANG:
            report["overhang"].append({"anchor": entry["anchor"], "decoration": name, "radius": radius,
                                       "overhang": round(overhang(box, radius), 1)})
    build.stats["prop_collider_boxes"] = len(report["boxes"])


# --- The gate --------------------------------------------------------------------------------------------------------
class Colliders:
    """A BLV's Invisible faces the party collides with (not Untouchable, not portals)."""
    def __init__(self, blv: dict):
        vertices = np.array([[v["x"], v["y"], v["z"]] for v in blv["vertices"]], float)
        self.rings, self.normals = [], []
        for face in blv["faces"]:
            if face["is_portal"] or not face["attributes"] & INVISIBLE or face["attributes"] & UNTOUCHABLE:
                continue
            ring = vertices[[k & 0xFFFF for k in face["vertex_indices"]]]
            normal = np.cross(ring, np.roll(ring, -1, axis=0)).sum(axis=0)
            if np.linalg.norm(normal) < 1.0:
                continue
            self.rings.append(ring)
            self.normals.append(normal / np.linalg.norm(normal))
        self.low = np.array([r.min(0) for r in self.rings]).reshape(-1, 3)
        self.high = np.array([r.max(0) for r in self.rings]).reshape(-1, 3)

    def covers(self, point: np.ndarray) -> bool:
        """Whether a collidable invisible face passes within SIDE_REACH of a point, the point over it."""
        near = np.flatnonzero(np.all(self.high >= point - SIDE_REACH, axis=1)
                              & np.all(self.low <= point + SIDE_REACH, axis=1))
        for index in near:
            ring, n = self.rings[index], self.normals[index]
            if abs((point - ring[0]) @ n) > SIDE_REACH:
                continue
            flat = point - ((point - ring[0]) @ n) * n
            # inside the convex ring: the flat point on the inner side of every edge
            edges = np.roll(ring, -1, axis=0) - ring
            if np.all(np.cross(edges, flat - ring) @ n >= -0.5 * np.linalg.norm(edges, axis=1)):
                return True
        return False


def measure(blv: dict, rows: dict, binds: dict, breakable=()) -> dict:
    """The gate's measurement over a parsed BLV: per candidate prop whose footprint reaches past OVERREACH times its
    radius, whether a collidable invisible face covers the middle of each box side (a quarter, half and three quarters
    along it, at a third of its height). Returns {boxes, failing, skipped, overhang}."""
    colliders = Colliders(blv)
    result = {"boxes": 0, "failing": [], "skipped": [], "overhang": []}
    for entity in blv["entities"]:
        row = rows.get(entity["decoration_list_id"])
        name = row[0] if row else ""
        why = solid(name, row, entity["event_id_secondary"], entity["event_id_primary"], breakable)
        binding = binds.get(name)
        if why in ("not mm9", "not solid") or binding is None:
            continue
        if not (ROOT / "assets_source" / binding["model"]).is_file():
            continue
        box = footprint_box(binding)
        if reach(box) <= OVERREACH * row[1]:
            continue
        p = entity["position"]
        position = np.array([p["x"], p["y"], p["z"]], float)
        if why:
            result["skipped"].append({"anchor": entity["name"], "decoration": name, "why": why})
            continue
        result["boxes"] += 1
        if row[1] > 0 and overhang(box, row[1]) > OVERHANG:
            result["overhang"].append({"anchor": entity["name"], "decoration": name, "radius": row[1],
                                       "overhang": round(overhang(box, row[1]), 1)})
        plan = corners(box, int(entity["facing"]) % 360, position)
        z = position[2] + box[2] + (box[3] - box[2]) / 3
        missing = 0
        for k in range(4):
            a, b = plan[k], plan[(k + 1) % 4]
            for s in (0.25, 0.5, 0.75):
                point = np.append(a + s * (b - a), z)
                if not colliders.covers(point):
                    missing += 1
        if missing:
            result["failing"].append({"anchor": entity["name"], "decoration": name, "radius": row[1],
                                      "reach": round(reach(box), 1), "uncovered_samples": missing,
                                      "position": [p["x"], p["y"], p["z"]]})
    return result


def gate(build) -> None:
    """The measurement over the compiled BLV of a build: work/prop_colliders.json, stats `prop_collider_*`; stops
    the build on an uncovered prop not named in overrides.yml `prop_collider_gate` (anchor: reason)."""
    import review_root
    sys.path.insert(0, str(ROOT))
    from tools.mm_export.map_export import parse_blv_file
    blv = parse_blv_file(build.runtime / build.project.map)["payload"]
    result = measure(blv, decoration_rows(review_root.mirror_path), bindings(review_root.mirror_path),
                     breakable_keys(build))
    excused = build.project.overrides.get("prop_collider_gate") or {}
    failing = [f for f in result["failing"] if f["anchor"] not in excused]
    invisible = sum(1 for f in blv["faces"] if not f["is_portal"] and f["attributes"] & INVISIBLE)
    build.stats["prop_collider_gate_boxes"] = result["boxes"]
    build.stats["prop_collider_gate_failing"] = len(failing)
    added = build.content.report.get("prop_colliders", {})
    (build.project.work / "prop_colliders.json").write_text(json.dumps(dict(
        result, excused=excused, added=added, blv_invisible_faces=invisible), indent=1) + "\n")
    print(f"prop colliders: {len(added.get('boxes', []))} boxes added; gate: {result['boxes']} long solid props, "
          f"{len(result['failing'])} uncovered ({len(failing)} not excused), {len(result['skipped'])} skipped "
          f"(events), {len(result['overhang'])} cylinders over their box by >{OVERHANG:.0f}", flush=True)
    if failing:
        raise SystemExit("prop collider gate (dungeon/prop_colliders.py, work/prop_colliders.json): long solid props "
                         "without box colliders: " + ", ".join(f"{f['anchor']} ({f['decoration']})"
                                                               for f in failing[:12]))


def main() -> int:
    parser = argparse.ArgumentParser(description="Long solid MM9 props without box colliders (F5)")
    parser.add_argument("stems", nargs="*")
    parser.add_argument("--assets", type=Path, default=ROOT / "assets_dev")
    parser.add_argument("--list", type=int, default=6)
    arguments = parser.parse_args()
    sys.path.insert(0, str(ROOT))
    from tools.mm_export.map_export import parse_blv_file

    def mirror(relative):
        return arguments.assets / relative

    rows, binds = decoration_rows(mirror), bindings(mirror)
    maps = arguments.assets / "worlds/mm9/maps"
    total = 0
    for stem in arguments.stems or sorted(p.stem for p in maps.glob("*.blv")):
        result = measure(parse_blv_file(maps / f"{stem}.blv")["payload"], rows, binds)
        total += len(result["failing"])
        print(f"{stem}: {result['boxes']} long solid props, {len(result['failing'])} uncovered, "
              f"{len(result['skipped'])} skipped (events), {len(result['overhang'])} cylinders over their box",
              flush=True)
        for f in result["failing"][:arguments.list]:
            print("   ", f)
    print(f"total uncovered {total}")
    return 1 if total else 0


if __name__ == "__main__":
    raise SystemExit(main())
