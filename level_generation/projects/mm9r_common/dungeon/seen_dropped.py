"""
Dropped faces that can be seen (pins 113, 129 and 131 of 2026-12-17, Thronheim City). assign_faces gives a face the
room of the air voxels in front of it and drops a face with none. A voxel is 16 LT, so a face in a smaller place is
dropped though MM9 draws it: the pavement running on under a church wall that stands 1.2 LT over it, the narrow end of
a post beside a wall. The sky showed there. restore_floor_holes and restore_continuations bring back two such kinds by
their neighbours; the visibility check does not see them (its faces are the kept ones, and its rays, 3.75 degrees
apart, pass a slit by).

Here each dropped static face is asked itself: from points over it, most of them just inside its edges, rays go out
over its front side, some straight out over the edge (a slit at the end of a recess one voxel wide). A ray that comes
to labelled air before any face, kept or dropped, shows that the face is seen from that air, and the face is kept in
its room. A point that a kept face already draws (in the same plane, facing the same way) does not count, so no face is
drawn twice.
"""

from __future__ import annotations

import subprocess
from collections import Counter
from pathlib import Path

import numpy as np

from .geometry import Polygon

HERE = Path(__file__).resolve().parent
EDGE_INSET_LT = 0.5             # the points along a face's edges stand this far inside them
EDGE_STEP_LT = 16.0             # and at most this far apart
MAX_POINTS = 48                 # per face
LIFT_LT = 0.05                  # the rays start this far in front of the face
REACH_LT = 96.0                 # how far a ray looks for labelled air (6 voxels of 16)
ELEVATIONS = (4.0, 20.0, 45.0)  # degrees over the face, AZIMUTHS rays each, and one along its normal
AZIMUTHS = 12
ACROSS = (-8.0, 0.0, 8.0)       # degrees from straight out over a point's edge, at each elevation (a narrow recess)
SAME_PLANE_LT = 0.3             # a kept face this close behind or before the point, facing the same way, draws it
MIN_RAYS = 2                    # rays into one room's air that restore a face


def sample_points(points: np.ndarray, normal: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Points of a convex face just inside its edges, and its middle; with each the way straight out over its edge (the
    middle: its first edge's)."""
    centre = points.mean(0)
    found, outward = [], []
    for a, b in zip(points, np.roll(points, -1, axis=0)):
        edge = b - a
        length = np.linalg.norm(edge)
        if length < 2 * EDGE_INSET_LT:
            continue
        inward = np.cross(normal, edge / length)
        if inward @ (centre - a) < 0:
            inward = -inward
        depth = min(EDGE_INSET_LT, float(inward @ (centre - a)) / 2)
        count = max(1, int(np.ceil(length / EDGE_STEP_LT)))
        for share in (np.arange(count) + 0.5) / count:
            found.append(a + edge * share + inward * depth)
            outward.append(-inward)
    if not found:
        return np.empty((0, 3)), np.empty((0, 3))
    found, outward = np.array([centre] + found), np.array(outward[:1] + outward)
    if len(found) > MAX_POINTS:
        chosen = np.linspace(0, len(found) - 1, MAX_POINTS).astype(int)
        found, outward = found[chosen], outward[chosen]
    return found, outward


def directions_across(normal: np.ndarray, outward: np.ndarray) -> np.ndarray:
    """For each point (its outward way) the ACROSS fan at each elevation: (points, rays, 3)."""
    side = np.cross(normal, outward)
    rays = []
    for elevation in np.radians(ELEVATIONS):
        for turn in np.radians(ACROSS):
            rays.append(np.cos(elevation) * (np.cos(turn) * outward + np.sin(turn) * side) + np.sin(elevation) * normal)
    return np.stack(rays, axis=1)


def directions_over(normal: np.ndarray) -> np.ndarray:
    helper = np.array([1.0, 0.0, 0.0]) if abs(normal[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    u = np.cross(normal, helper)
    u /= np.linalg.norm(u)
    v = np.cross(normal, u)
    result = [normal]
    for elevation in np.radians(ELEVATIONS):
        for azimuth in (np.arange(AZIMUTHS) + 0.5) * 2 * np.pi / AZIMUTHS:
            result.append(np.cos(elevation) * (np.cos(azimuth) * u + np.sin(azimuth) * v) + np.sin(elevation) * normal)
    return np.array(result)


def _drawn(points: np.ndarray, normal: np.ndarray, kept: list, normals: np.ndarray, planes: np.ndarray,
           lows: np.ndarray, highs: np.ndarray) -> np.ndarray:
    """Which points a kept face already draws: in its plane, facing the same way, inside its outline."""
    covered = np.zeros(len(points), bool)
    low, high = points.min(0) - SAME_PLANE_LT, points.max(0) + SAME_PLANE_LT
    near = np.flatnonzero((normals @ normal > 0.999) & (np.abs(planes - float(normal @ points[0])) < 2.0)
                          & (lows <= high).all(1) & (highs >= low).all(1))
    for index in near:
        ring, facing = kept[index].points, normals[index]
        inside = np.abs((points - ring[0]) @ facing) <= SAME_PLANE_LT
        centre = ring.mean(0)
        for a, b in zip(ring, np.roll(ring, -1, axis=0)):
            out = np.cross(b - a, facing)
            length = np.linalg.norm(out)
            if length < 1e-9:
                continue
            if out @ (centre - a) > 0:
                out = -out
            inside &= (points - a) @ (out / length) <= 1e-6
        covered |= inside
    return covered


def _distances(tris: np.ndarray, starts: np.ndarray, directions: np.ndarray, work: Path) -> np.ndarray:
    from .visibility import blender
    work.mkdir(parents=True, exist_ok=True)
    data, out = work / "dropped_in.npz", work / "dropped_out.npy"
    out.unlink(missing_ok=True)
    np.savez(data, tris=tris, starts=starts, directions=directions, reach=REACH_LT)
    result = subprocess.run([blender(), "-b", "--factory-startup", "--python-exit-code", "1", "--python",
                             str(HERE / "rays_blender.py"), "--", str(data), str(out)], capture_output=True, text=True)
    if result.returncode != 0 or not out.exists():
        raise SystemExit("seen_dropped failed in Blender:\n" + result.stdout[-3000:] + result.stderr[-3000:])
    distances = np.load(out)
    data.unlink()
    out.unlink()
    return distances


def restore_seen(polygons: list[Polygon], dropped: list[Polygon], grid, labels: np.ndarray, stats, log: dict,
                 work: Path, distances=_distances) -> list[Polygon]:
    """The dropped static faces labelled air sees (module note), labelled; they leave `dropped` and log['dropped']."""
    kept = [p for p in polygons if p.label > 0 and p.role in ("static", "glass")]
    candidates = [p for p in dropped if p.role == "static" and not p.notes.get("cog") and p.area >= 1.0]
    if not kept or not candidates:
        return []
    normals = np.array([p.normal for p in kept])
    planes = np.array([float(n @ p.points[0]) for n, p in zip(normals, kept)])
    lows = np.array([p.points.min(0) for p in kept])
    highs = np.array([p.points.max(0) for p in kept])
    starts, directions, owner = [], [], []
    for index, polygon in enumerate(candidates):
        normal = polygon.normal
        points, outward = sample_points(polygon.points, normal)
        if not len(points):
            continue
        free_points = ~_drawn(points, normal, kept, normals, planes, lows, highs)
        points, outward = points[free_points], outward[free_points]
        if not len(points):
            continue
        over = np.broadcast_to(directions_over(normal), (len(points), 1 + len(ELEVATIONS) * AZIMUTHS, 3))
        out = np.concatenate([over, directions_across(normal, outward)], axis=1)
        starts.append(np.repeat(points + normal * LIFT_LT, out.shape[1], axis=0))
        directions.append(out.reshape(-1, 3))
        owner.append(np.full(len(points) * out.shape[1], index))
    if not starts:
        return []
    starts, directions, owner = np.concatenate(starts), np.concatenate(directions), np.concatenate(owner)
    # MM9's sky markers are not drawn, so they hide nothing: the far side of Thjorgard City's gate stands 1 LT behind one
    tris = np.array([(p.points[0], p.points[k], p.points[k + 1]) for p in kept + dropped
                     if "skymarker" not in p.texture.lower() for k in range(1, len(p.points) - 1)])
    free = distances(tris, starts, directions, work)
    # the first labelled air along each ray's free part, looked up every half voxel
    room = np.zeros(len(starts), int)
    for step in np.arange(0.5, REACH_LT / grid.size + 0.5, 0.5) * grid.size:
        open_rays = np.flatnonzero((room == 0) & (free >= step))
        if not len(open_rays):
            break
        cells = grid.index(starts[open_rays] + directions[open_rays] * step)
        valid = ((cells >= 0) & (cells < np.array(labels.shape))).all(1)
        cells, open_rays = cells[valid], open_rays[valid]
        room[open_rays] = np.maximum(labels[cells[:, 0], cells[:, 1], cells[:, 2]], 0)
    restored = []
    for index in np.unique(owner[room > 0]):
        votes = Counter(room[(owner == index) & (room > 0)].tolist())
        label, rays = votes.most_common(1)[0]
        if rays < MIN_RAYS:
            continue
        candidates[index].label = int(label)
        candidates[index].notes["votes"] = dict(votes)
        restored.append(candidates[index])
    if restored:
        gone = {id(p) for p in restored}
        dropped[:] = [p for p in dropped if id(p) not in gone]
        centres = {tuple(p.points.mean(0).round(1)) for p in restored}
        log["dropped"] = [e for e in log["dropped"] if tuple(e["centre_lt"]) not in centres]
        log["restored_seen"] = [{"texture": p.texture.split("\\")[-1], "centre_lt": p.points.mean(0).round(1).tolist(),
                                 "normal_lt": p.normal.round(2).tolist(), "area_lt": round(p.area), "room": p.label}
                                for p in restored]
        stats["faces_without_air_dropped"] -= len(restored)
        stats["dropped_faces_seen_restored"] = len(restored)
    return restored
