#!/usr/bin/env python3
"""
Checks on a compiled MM9 BLV and its scene (the player's pins of 2026-12-17, output/pins_fb/p11_20261217/
mm9_geometry_findings.md). Build.run runs them on every conversion before anything is installed and stops the build
on a failure (`gate`); the command line runs them over installed maps.

- `liquid_overlaps` (F2): liquid faces (the scene's liquid texture names, worlds/mm9 entries of the liquid table and
  the faces the scene retextures to them) in one plane that overlap: the liquid shader draws both, and they flicker
  against each other (Beethoven's slime channels: 50 pairs, every surface grown past its bed on all sides).
- `needle_faces` (F6): solid faces under NEEDLE_WIDTH wide over NEEDLE_LENGTH or more: no visible size, but the party
  collides with them (Sturmford's 0.6 x 1 131 terrain sliver, an invisible wall across a grass alley).
- `orphan_rooms` (F1): sectors with drawn faces and no portal: the engine draws a sector only through a portal from
  the party's, so such a room is never drawn from anywhere else (Drangheim City's cage corridor, room 26: white).
  One whose floor goes on into another room's fails the build (visibility.sealed_floor_pairs).

    python3 level_generation/projects/mm9r_common/dungeon/blv_checks.py [stem ...]     # default: every MM9 map
        [--assets ROOT]     (default assets_dev)
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

INVISIBLE, UNTOUCHABLE = 0x2000, 0x20000000          # game/FaceEnums.h
NEEDLE_WIDTH = 1.0          # native units: twice the area over the longest edge
NEEDLE_LENGTH = 50.0
LIQUID_OVERLAP_MIN = 4.0    # native units²: overlap of two liquid faces that counts (rounding leaves slivers)
LIQUID_OVERLAP_WIDTH = 1.0  # native units: the narrowest overlap that counts
LIQUID_PLANE = 1.0          # native units: faces this close in plane distance are one plane


def _faces(blv: dict) -> tuple[np.ndarray, list]:
    vertices = np.array([[v["x"], v["y"], v["z"]] for v in blv["vertices"]], float)
    return vertices, [vertices[[k & 0xFFFF for k in face["vertex_indices"]]] for face in blv["faces"]]


def _newell(points: np.ndarray) -> np.ndarray:
    return np.cross(points, np.roll(points, -1, axis=0)).sum(axis=0) / 2.0


def _clip2(subject: np.ndarray, a: np.ndarray, b: np.ndarray, sign: float) -> np.ndarray:
    """The part of a 2D ring on the inner side of the line a->b (sign: the clip ring's winding)."""
    out = []
    count = len(subject)
    edge = b - a
    side = sign * (edge[0] * (subject[:, 1] - a[1]) - edge[1] * (subject[:, 0] - a[0]))
    for i in range(count):
        j = (i + 1) % count
        if side[i] >= 0:
            out.append(subject[i])
        if (side[i] >= 0) != (side[j] >= 0):
            t = side[i] / (side[i] - side[j])
            out.append(subject[i] + (subject[j] - subject[i]) * t)
    return np.array(out) if out else np.zeros((0, 2))


def convex_overlap(ring_a: np.ndarray, ring_b: np.ndarray) -> tuple[float, float]:
    """(area, width) two convex 2D rings share: width is the area over the shared part's longest extent."""
    sign = 1.0 if _area2(ring_b) > 0 else -1.0
    part = ring_a
    for i in range(len(ring_b)):
        if len(part) < 3:
            return 0.0, 0.0
        part = _clip2(part, ring_b[i], ring_b[(i + 1) % len(ring_b)], sign)
    if len(part) < 3:
        return 0.0, 0.0
    part = np.asarray(part, float)
    area = abs(_area2(part)) / 2.0
    longest = float(np.sqrt(((part[:, None] - part[None]) ** 2).sum(-1)).max())
    return area, area / longest if longest > 0 else 0.0


def convex_overlap_area(ring_a: np.ndarray, ring_b: np.ndarray) -> float:
    """The area two convex 2D rings share."""
    return convex_overlap(ring_a, ring_b)[0]


def _area2(ring: np.ndarray) -> float:
    return float(np.sum(ring[:, 0] * np.roll(ring[:, 1], -1) - np.roll(ring[:, 0], -1) * ring[:, 1]))


def _plane_basis(normal: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    helper = np.array([1.0, 0.0, 0.0]) if abs(normal[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    u = np.cross(normal, helper)
    u /= np.linalg.norm(u)
    return u, np.cross(normal, u)


def liquid_names(scene: dict) -> set[str]:
    """Texture names (lower case) the scene draws as a liquid: every MM9 liquid of the review root's table."""
    sys.path.insert(0, str(ROOT / "level_generation/projects/mm9r_common"))
    import liquids
    return liquids.mm9_liquid_textures()


def liquid_overlaps(blv: dict, scene: dict, names: set[str] | None = None) -> list[dict]:
    """Pairs of liquid faces in one plane (facing the same way) that overlap by LIQUID_OVERLAP_MIN or more, at least
    LIQUID_OVERLAP_WIDTH wide."""
    names = liquid_names(scene) if names is None else names
    retextured = {entry["face_index"]: entry["texture_name"].lower()
                  for entry in (scene.get("initial_state") or {}).get("face_attribute_overrides") or []
                  if entry.get("texture_name")}
    _, rings = _faces(blv)
    found = []
    for face in blv["faces"]:
        if face["is_portal"]:
            continue
        texture = retextured.get(face["index"], face["texture_name"].lower())
        if texture not in names:
            continue
        points = rings[face["index"]]
        normal = _newell(points)
        area = float(np.linalg.norm(normal))
        if area < 1.0:
            continue
        normal /= area
        found.append({"index": face["index"], "points": points, "normal": normal, "plane": float(normal @ points[0]),
                      "low": points.min(0), "high": points.max(0), "texture": texture, "room": face["room_number"]})
    found.sort(key=lambda f: f["plane"])
    pairs = []
    for i, a in enumerate(found):
        u, v = _plane_basis(a["normal"])
        ring_a = np.stack([a["points"] @ u, a["points"] @ v], 1)
        for b in found[i + 1:]:
            if b["plane"] - a["plane"] > 2 * LIQUID_PLANE + 1e-6 and abs(a["normal"][2]) > 0.999:
                break
            if a["normal"] @ b["normal"] < 0.999 or abs(b["normal"] @ a["points"][0] - b["plane"]) > LIQUID_PLANE:
                continue
            if (a["high"] < b["low"] - 1).any() or (b["high"] < a["low"] - 1).any():
                continue
            ring_b = np.stack([b["points"] @ u, b["points"] @ v], 1)
            overlap, width = convex_overlap(ring_a, ring_b)
            # a seam under a unit wide is the rounding of two cut pieces' shared chord, not a flickering area
            if overlap >= LIQUID_OVERLAP_MIN and width >= LIQUID_OVERLAP_WIDTH:
                pairs.append({"faces": [a["index"], b["index"]], "texture": a["texture"], "rooms":
                              [a["room"], b["room"]], "overlap": round(overlap),
                              "centre": np.round(a["points"].mean(0)).astype(int).tolist()})
    return sorted(pairs, key=lambda p: -p["overlap"])


def needle_faces(blv: dict) -> list[dict]:
    """Solid faces (not portals, not untouchable) narrower than NEEDLE_WIDTH over NEEDLE_LENGTH or more that fold out
    of their neighbours' plane (package.folded_among_neighbours, which the converter drops them by): Sturmford's
    sliver, a fan triangle over three nearly collinear terrain vertices, tilted by rounding to face sideways and down.
    A needle in a neighbour's plane is harmless: the party slides over it as over them."""
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from dungeon.package import folded_among_neighbours
    _, rings = _faces(blv)
    faces = [face for face in blv["faces"]
             if not face["is_portal"] and not face["attributes"] & UNTOUCHABLE and len(rings[face["index"]]) >= 3]
    folded = folded_among_neighbours([np.round(rings[face["index"]]).astype(np.int64) for face in faces])
    found = []
    for k in sorted(folded):
        face = faces[k]
        points = rings[face["index"]]
        normal = 2 * _newell(points)
        longest = float(np.sqrt(((points[:, None] - points[None]) ** 2).sum(-1)).max())
        found.append({"face": face["index"], "texture": face["texture_name"],
                      "width": round(float(np.linalg.norm(normal)) / longest, 2), "length": round(longest),
                      "invisible": bool(face["attributes"] & INVISIBLE),
                      "normal": np.round(normal / max(np.linalg.norm(normal), 1e-9), 2).tolist(),
                      "centre": np.round(points.mean(0)).astype(int).tolist()})
    return found


def orphan_rooms(blv: dict) -> list[dict]:
    """Sectors (more than one in the map) with drawn faces and no portal face."""
    faces, portals = Counter(), Counter()
    for face in blv["faces"]:
        if face["is_portal"]:
            portals[face["room_number"]] += 1
            portals[face["room_behind_number"]] += 1
        elif not face["attributes"] & INVISIBLE:
            faces[face["room_number"]] += 1
    rooms = [room for room in faces if room]
    if len(rooms) < 2:
        return []
    return [{"sector": room, "faces": faces[room]} for room in sorted(rooms) if not portals[room]]


def one_sided_glass(blv: dict, scene: dict, air_path: Path | None) -> list[dict]:
    """Translucent faces drawn one-sided (their `translucent_faces` entry not `two_sided`) with reachable air behind
    them (F3): from there the pane is culled and the view through it shows the clear colour or the sky (Boot Camp's
    church window from the nave). Behind: a voxel of reachable air (work/air_voxels.npz) within GLASS_BEHIND off the
    face's middle and corners pulled in, along its back, with no drawn face before it. The air is looked for all the way
    and not at one distance only: the invisible collision box MM9 puts round a grille makes the voxels next to it solid
    (Boot Camp's hut window, pin 010 of 2026-12-22: its bars were gone from the street)."""
    if air_path is None or not Path(air_path).exists():
        return []
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from dungeon.visibility import AirFilter
    air = AirFilter(Path(air_path))
    one_sided = {face for entry in scene.get("translucent_faces") or [] if not entry.get("two_sided")
                 for face in entry.get("faces", [])}
    _, rings = _faces(blv)
    translucent = {face for entry in scene.get("translucent_faces") or [] for face in entry.get("faces", [])}
    # another translucent face in the way ends the look too: the far side of an orb's shell, which shows from there
    shown = [face["index"] for face in blv["faces"] if not face["is_portal"] and len(face["vertex_indices"]) >= 3
             and (not face["attributes"] & INVISIBLE or face["index"] in translucent)]
    drawn = [rings[index] for index in shown]
    lows = np.array([ring.min(0) for ring in drawn]).reshape(-1, 3)
    highs = np.array([ring.max(0) for ring in drawn]).reshape(-1, 3)
    steps = np.arange(GLASS_STEP, GLASS_BEHIND + 1.0, GLASS_STEP)

    def open_behind(own: int, sample: np.ndarray, back: np.ndarray) -> bool:
        reach = next((float(step) for step in steps if air(sample + back * step)), None)
        if reach is None:
            return False
        start, end = sample + back * 0.5, sample + back * reach
        low, high = np.minimum(start, end) - 0.5, np.maximum(start, end) + 0.5
        near = np.flatnonzero(((lows <= high) & (highs >= low)).all(1))
        return not any(shown[k] != own and _crosses(drawn[k], start, end) for k in near)

    found = []
    for face in blv["faces"]:
        if face["index"] not in one_sided:
            continue
        points = rings[face["index"]]
        normal = _newell(points)
        length = np.linalg.norm(normal)
        if length < 1e-6:
            continue
        # the BLV's front: its stored normal (the winding here may run either way)
        import base64
        import struct
        stored = np.array(struct.unpack_from("<3f", base64.b64decode(face["raw_header_base64"]), 0), float)
        normal = normal / length
        if stored @ normal < 0:
            normal = -normal
        centre = points.mean(0)
        samples = [centre] + [centre + 0.7 * (p - centre) for p in points]
        behind = sum(open_behind(face["index"], sample, -normal) for sample in samples)
        if behind * 2 > len(samples):
            found.append({"face": face["index"], "texture": face["texture_name"],
                          "centre": np.round(centre).astype(int).tolist()})
    return found


GLASS_BEHIND = 176.0        # native units behind a pane its back's air is looked for (two voxels of 32 LT)
GLASS_STEP = 16.0


def _crosses(ring: np.ndarray, start: np.ndarray, end: np.ndarray) -> bool:
    """Whether the segment passes through a convex ring."""
    normal = _newell(ring)
    before, after = float(normal @ (start - ring[0])), float(normal @ (end - ring[0]))
    if before * after >= 0.0:
        return False
    point = start + (end - start) * (before / (before - after))
    sides = np.cross(np.roll(ring, -1, axis=0) - ring, point - ring) @ normal
    return bool((sides >= -1e-3).all() or (sides <= 1e-3).all())


def run_all(blv_path: Path, scene: dict, air_path: Path | None = None) -> dict:
    from tools.mm_export.map_export import parse_blv_file
    blv = parse_blv_file(blv_path)["payload"]
    return {"liquid_overlaps": liquid_overlaps(blv, scene), "needle_faces": needle_faces(blv),
            "orphan_rooms": orphan_rooms(blv), "one_sided_glass": one_sided_glass(blv, scene, air_path)}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("stems", nargs="*")
    parser.add_argument("--assets", type=Path, default=ROOT / "assets_dev")
    parser.add_argument("--details", type=int, default=3, help="entries listed per check and map")
    arguments = parser.parse_args(argv)
    maps = arguments.assets / "worlds/mm9/maps"
    stems = arguments.stems or sorted(p.stem for p in maps.glob("*.blv"))
    totals = Counter()
    for stem in stems:
        scene = json.loads((maps / f"{stem}.scene.yml").read_text())
        work = next((ROOT / "level_generation/projects" / name / "work" for name in (f"mm9r_{stem}", f"mm9r_{stem}_blv")
                     if (ROOT / "level_generation/projects" / name / "work/air_voxels.npz").exists()), None)
        result = run_all(maps / f"{stem}.blv", scene, work / "air_voxels.npz" if work else None)
        counts = {key: len(value) for key, value in result.items()}
        totals.update(counts)
        print(f"{stem}: " + ", ".join(f"{key} {value}" for key, value in counts.items()), flush=True)
        for key, value in result.items():
            for entry in value[:arguments.details]:
                print(f"    {key}: {entry}")
    print("total: " + ", ".join(f"{key} {value}" for key, value in totals.items()))
    return 1 if any(totals.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
