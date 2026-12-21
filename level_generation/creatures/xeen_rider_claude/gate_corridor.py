#!/usr/bin/env python3
"""N12 gate (D-243): does a long horse-and-rider body fit where the Ghost Rider stands in DD-03 on a radius-57 cylinder?

Reads the installed DD-03 BLV's walls (non-portal faces steeper than a walkable slope), keeps the wall segments that
cut the body's height band (floor + 40 .. floor + 170) on each floor the riders use, and samples every place on those
floors where the actor's collision cylinder fits (no wall nearer than the radius). At each place it turns a body
footprint (an oriented rectangle, length L, width W, pivot at its middle) through 24 yaws and measures how far the
footprint reaches behind a wall: for each sample point of the footprint, the part of the ray from the actor's centre
to the point that lies beyond the first wall it crosses. A lance is a thin line from the rider's hip forward.

    python3 level_generation/creatures/xeen_rider_claude/gate_corridor.py [--out <json>]
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.mm_export.map_export import parse_blv_file  # noqa: E402

BLV = ROOT / "assets_dev/worlds/xeen/maps/xeen_dd03.blv"
RADIUS = 57.0
WIDTH = 76.0          # horse barrel plus the rider's legs and stirrups
YAWS = 24
GRID = 32.0
# Rooms the riders stand in or chase through (from docs/xeen/briefs/dd03/L4/rooms.yml), per floor.
AREAS = {
    "south_wing (group 3, 4 riders, z 0)": (0.0, [(1152, -1408, 4992, -1024)]),
    "throne + armory + dstair_head (chase from the south wing, z 0)": (0.0, [(1152, -896, 2944, 896),
                                                                             (3712, -896, 4992, 896),
                                                                             (5120, -1408, 5632, -1024)]),
    "sleeping (group 21, 4 hidden riders, z 640)": (640.0, [(384, 1664, 1920, 2816)]),
    "residences + phase_gallery (chase from the dormitory, z 640)": (640.0, [(384, 2944, 2944, 3328),
                                                                             (2048, 1408, 2560, 2816)]),
}
LENGTHS = [130.0, 190.0, 250.0, 300.0]
LANCE_REACH = 150.0   # lance tip beyond the horse's nose


def wall_segments(floor_z: float) -> np.ndarray:
    payload = parse_blv_file(BLV)["payload"]
    vertices = np.array([[v["x"], v["y"], v["z"]] for v in payload["vertices"]], float)
    segments = []
    for face in payload["faces"]:
        if face["is_portal"] or len(face["vertex_indices"]) < 3:
            continue
        polygon = vertices[list(face["vertex_indices"])]
        normal = np.cross(polygon - polygon.mean(0), np.roll(polygon, -1, 0) - polygon.mean(0)).sum(0)
        length = np.linalg.norm(normal)
        if length < 1e-6 or abs(normal[2] / length) >= 0.7:
            continue
        low, high = polygon[:, 2].min(), polygon[:, 2].max()
        if high < floor_z + 40.0 or low > floor_z + 170.0:
            continue
        flat = polygon[:, :2]
        # the wall's plan footprint: its two most distant plan points
        best, pair = -1.0, None
        for i in range(len(flat)):
            for j in range(i + 1, len(flat)):
                d = np.linalg.norm(flat[i] - flat[j])
                if d > best:
                    best, pair = d, (flat[i], flat[j])
        if best > 1.0:
            segments.append([*pair[0], *pair[1]])
    return np.array(segments, float)


def point_segment_distance(p: np.ndarray, seg: np.ndarray) -> np.ndarray:
    a, b = seg[:, :2], seg[:, 2:]
    ab = b - a
    t = np.clip(((p - a) * ab).sum(1) / np.maximum((ab * ab).sum(1), 1e-9), 0.0, 1.0)
    closest = a + ab * t[:, None]
    return np.linalg.norm(p - closest, axis=1)


def depth_behind(centre: np.ndarray, point: np.ndarray, seg: np.ndarray) -> float:
    """Length of centre->point beyond the first wall the ray crosses (0 when it crosses none)."""
    d = point - centre
    a, b = seg[:, :2], seg[:, 2:]
    e = b - a
    denom = d[0] * e[:, 1] - d[1] * e[:, 0]
    ok = np.abs(denom) > 1e-9
    w = a - centre
    t = np.where(ok, (w[:, 0] * e[:, 1] - w[:, 1] * e[:, 0]) / np.where(ok, denom, 1), 2.0)
    u = np.where(ok, (w[:, 0] * d[1] - w[:, 1] * d[0]) / np.where(ok, denom, 1), 2.0)
    hit = ok & (t > 1e-6) & (t < 1.0) & (u >= 0.0) & (u <= 1.0)
    if not hit.any():
        return 0.0
    return float((1.0 - t[hit].min()) * np.linalg.norm(d))


def footprint(length: float, yaw: float, lance: bool) -> np.ndarray:
    fwd = np.array([math.cos(yaw), math.sin(yaw)])
    side = np.array([-fwd[1], fwd[0]])
    pts = [fwd * s * length / 2 + side * w * WIDTH / 2 for s in np.linspace(-1, 1, 9) for w in (-1, 0, 1)]
    if lance:
        pts += [fwd * (length / 2 + LANCE_REACH) + side * WIDTH / 2 * 0.6]
    return np.array(pts)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=str(ROOT / "level_generation/creatures/xeen_rider_claude/review/gate_corridor.json"))
    args = parser.parse_args()
    report = {"radius": RADIUS, "width": WIDTH, "lance_reach": LANCE_REACH, "areas": {}}
    cache = {}
    for name, (floor_z, boxes) in AREAS.items():
        seg = cache.setdefault(floor_z, wall_segments(floor_z))
        places = []
        for x0, y0, x1, y1 in boxes:
            for x in np.arange(x0 + GRID / 2, x1, GRID):
                for y in np.arange(y0 + GRID / 2, y1, GRID):
                    p = np.array([x, y])
                    if point_segment_distance(p, seg).min() >= RADIUS:
                        places.append(p)
        area = {"places": len(places), "by_length": {}}
        for length in LENGTHS:
            for lance in (False, True):
                depths = []
                reach = length / 2 + (LANCE_REACH if lance else 0.0) + WIDTH
                for p in places:
                    near = point_segment_distance(p, seg) < reach
                    local = seg[near]
                    for k in range(YAWS):
                        yaw = 2 * math.pi * k / YAWS
                        depths.append(max(depth_behind(p, p + q, local) for q in footprint(length, yaw, lance)))
                depths = np.array(depths)
                key = f"{int(length)}{'+lance' if lance else ''}"
                area["by_length"][key] = {
                    "max_poke": round(float(depths.max()), 1),
                    "share_over_10": round(float((depths > 10).mean()), 3),
                    "share_over_40": round(float((depths > 40).mean()), 3),
                    "p90_poke": round(float(np.percentile(depths, 90)), 1),
                }
        report["areas"][name] = area
        print(name, "places", len(places), "walls", len(seg), flush=True)
        for key, v in area["by_length"].items():
            print(f"   L={key:10s} max {v['max_poke']:6.1f}  p90 {v['p90_poke']:6.1f}  "
                  f">10: {v['share_over_10']*100:5.1f}%  >40: {v['share_over_40']*100:5.1f}%", flush=True)
    Path(args.out).write_text(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
