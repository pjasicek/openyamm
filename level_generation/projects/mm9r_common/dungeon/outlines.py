"""
The compiler's outline count (core/compile/IndoorDerivedGeometry.cpp: at most 7 000, a save-format bitset) and the way
under it.

`count(faces)` estimates it: the edges of the drawn, static, non-portal faces that border a floor (normal z >= 0.45),
split at collinear vertices, without the coplanar joins. It takes [(points (n, 3) native ints)] of those faces.

`reduce(build, compiled, limit)` runs when the compiler refuses a map with too many (build.compile): the smallest
up-facing faces of the rooms move to TRIGGER_detail nodes compiled with the invisible flag, which the outline pass
skips; `restore(build, scene)` has the scene draw them again at load (face_attribute_overrides). They keep their
collision and lose only their lines on the minimap (The Thousand Terrors' and the Chasm's way, for every map).
"""

from __future__ import annotations

import re
from collections import defaultdict

import numpy as np

INVISIBLE_FACE = 0x00002000         # game/FaceEnums.h
SPARE = 0.98                        # of the limit: the estimate strays by up to 2 % from the compiler
REFUSED = re.compile(r"indoor outlines exceed .*: (\d+) of at most (\d+)")


def _normal(p: np.ndarray) -> np.ndarray:
    n = np.zeros(3)
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]
        n += np.cross(a, b)
    length = np.linalg.norm(n)
    return n / length if length > 0 else n


def count(faces: list, split_faces: list | None = None) -> int:
    """faces: the drawn static faces; split_faces: every non-moving face (invisible, portal, detail too), whose
    vertices split the outline edges as the compiler's outlineVertices do (default: faces)."""
    rings = [np.asarray(f, float) for f in faces]
    normals = [_normal(r) for r in rings]
    planes = [(n, float(n @ r[0])) for n, r in zip(normals, rings)]
    floor = [n[2] >= 0.45 for n in normals]
    ceiling = [n[2] <= -0.45 for n in normals]
    split = rings if split_faces is None else [np.asarray(f, float) for f in split_faces]
    vertices = np.unique(np.concatenate(split), axis=0)
    order = np.argsort(vertices[:, 0])
    xs = vertices[order, 0]
    vid = {tuple(v): i for i, v in enumerate(vertices)}
    edges = defaultdict(list)
    for fid, r in enumerate(rings):
        if ceiling[fid]:
            continue                          # facet types 5 and 6 add no edges
        for k in range(len(r)):
            a, b = r[k], r[(k + 1) % len(r)]
            if a[0] == b[0] and a[1] == b[1]:
                continue                      # vertical edges are never outlines
            lo, hi = np.searchsorted(xs, min(a[0], b[0]) - 0.01), np.searchsorted(xs, max(a[0], b[0]) + 0.01, "right")
            cand = vertices[order[lo:hi]]
            d = b - a
            ll = d @ d
            t = (cand - a) @ d / ll
            on = (t >= 0) & (t <= 1) & (np.abs(a + t[:, None] * d - cand).max(1) < 0.01)
            pts = sorted(zip(t[on], (vid[tuple(c)] for c in cand[on])))
            for (_, i), (_, j) in zip(pts, pts[1:]):
                edges[(min(i, j), max(i, j))].append(fid)
    total = 0
    for edge, fids in edges.items():
        if not any(floor[f] for f in fids):
            continue
        first = fids[0]
        n, d0 = planes[first]
        second = first
        for f in fids:
            r = rings[f]
            dist = r @ n - d0
            if np.abs(dist).max() > 0.01:              # classifyFace: 0.01 off the plane
                second = f
                break
        if len(fids) > 1 and first == second:
            continue
        total += 1
    return total


def reduce(build, compiled: int, limit: int) -> None:
    """Moves the fewest, smallest up-facing faces that bring the map under the limit."""
    package = build.package
    drawn = [(node, i, np.asarray(entry[0], float)) for node, entries in package.nodes.items()
             if node.startswith(("ROOM_", "STATIC_", "TRIGGER_shared_", "TRIGGER_nonsolid_", "TRIGGER_opaque_"))
             for i, entry in enumerate(entries)]
    split = [np.asarray(entry[0], float) for node, entries in package.nodes.items() if not node.startswith("MECH_")
             for entry in entries]
    before = count([d[2] for d in drawn], split)
    budget = before * SPARE * limit / compiled          # the estimate, scaled to what the compiler counted
    candidates = []
    for node, i, points in drawn:
        normal = np.cross(points, np.roll(points, -1, axis=0)).sum(axis=0)
        up = normal[2] / max(np.linalg.norm(normal), 1e-9)
        if node.startswith("ROOM_") and up >= 0.45:
            # steep floors (stair ramps, bevels) first, then by area: the big floors stay on the minimap
            candidates.append((up >= 0.85, 0.5 * float(np.linalg.norm(normal)), node, i))
    candidates.sort()

    def left(number: int) -> int:
        gone = {(c[2], c[3]) for c in candidates[:number]}
        return count([d[2] for d in drawn if (d[0], d[1]) not in gone], split)

    low, high = 0, len(candidates)
    while low < high:
        middle = (low + high) // 2
        if left(middle) <= budget:
            high = middle
        else:
            low = middle + 1
    moved = {(c[2], c[3]) for c in candidates[:low]}
    rooms = {node: room for room in package.metadata["rooms"] for node in room["source_nodes"]}
    build.detail_rings = []
    for node in sorted({node for node, _ in moved}):
        detail = [entry for i, entry in enumerate(package.nodes[node]) if (node, i) in moved]
        package.nodes[node] = [entry for i, entry in enumerate(package.nodes[node]) if (node, i) not in moved]
        target = f"TRIGGER_outline_{node[len('ROOM_'):]}"
        package.nodes[target] = detail
        rooms[node]["source_nodes"].append(target)
        package.metadata["surfaces"].append({"id": target, "source_node": target, "flags": ["invisible"]})
        build.detail_rings += [entry[0] for entry in detail]
    build.stats["outlines_refused"] = compiled
    build.stats["outline_detail_faces"] = low
    print(f"outlines: {compiled} of at most {limit}; {low} of {len(candidates)} up-facing faces leave the minimap's "
          f"lines (largest {round(candidates[low - 1][1]) if low else 0} square units)", flush=True)


def restore(build, scene: dict, blv: dict) -> None:
    """The scene's overrides that draw the moved faces again."""
    if not build.detail_rings:
        return
    vertices = np.array([[v["x"], v["y"], v["z"]] for v in blv["vertices"]], np.int64)

    def key(points) -> tuple:
        return tuple(sorted({tuple(int(round(c)) for c in p) for p in points}))

    ids = defaultdict(list)
    for face in blv["faces"]:
        if int(face["attributes"]) & INVISIBLE_FACE:
            ids[key(vertices[np.asarray(face["vertex_indices"])])].append(face)
    overrides = scene["initial_state"].setdefault("face_attribute_overrides", [])
    known = {entry["face_index"]: entry for entry in overrides}
    for ring in build.detail_rings:
        faces = ids.get(key(ring), [])
        if not faces:
            raise SystemExit(f"outlines: a face moved to a detail node is not in the compiled map: {ring}")
        for face in faces:
            entry = known.get(face["index"])
            if entry is None:
                entry = known[face["index"]] = {"face_index": face["index"]}
                overrides.append(entry)
            entry["legacy_attributes"] = int(entry.get("legacy_attributes", face["attributes"])) & ~INVISIBLE_FACE
    build.stats["outline_detail_faces_restored"] = len(build.detail_rings)
