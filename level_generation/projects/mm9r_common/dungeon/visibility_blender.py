"""
Blender side of the portal visibility check (visibility.py): run as
    blender -b --factory-startup --python visibility_blender.py -- <in.npz> <out.json>
Casts rays from every origin over the drawn faces (mathutils BVH trees) and walks each ray through the portal faces it
crosses before its first hit, as the engine's portal traversal does: the hit face must belong to (or name as its room
behind) the sector the walk ends in. Writes the misses, grouped by (origin sector, face).
"""

import json
import math
import sys
from collections import defaultdict

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index("--") + 1:]
data = np.load(args[0], allow_pickle=False)
out_path = args[1]

tris = data["tris"]                       # (n, 3, 3) native
tri_face = data["tri_face"]               # (n,) face index into the face arrays
face_room = data["face_room"]             # (m,)
face_back = data["face_back"]             # (m,)
face_more = [[int(v) for v in row if v >= 0] for row in data["face_more"]]     # rooms the face is drawn again for
face_kind = data["face_kind"]             # (m,) 0 opaque, 1 portal, 2 see-through checked (cut-out), 3 ignored,
                                          # 4 opaque occluder, never checked (a door leaf before the movers are built)
origins = data["origins"]                 # (k, 3) floor points (the feet)
origin_sector = data["origin_sector"]     # (k,)
near_open = data["near_open"]             # (k, 4) sectors the near-portal rule opens (-1 none)
probes = data["probes"]                   # (k, p, 3) points of reachable air near the eye (NaN: none)
eye_height = float(data["eye_height"])
max_distance = float(data["max_distance"])
grid = int(data["grid"])
cone = int(data["cone"])                  # rays either way of a ray whose rooms count as in its view (-1: the side's)

def tree_of(kinds):
    selected = np.isin(face_kind[tri_face], kinds)
    indices = np.flatnonzero(selected)
    vertices = tris[indices].reshape(-1, 3).tolist()
    polygons = [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(indices))]
    if not polygons:
        return None, indices
    return BVHTree.FromPolygons(vertices, polygons, all_triangles=True, epsilon=0.0), indices

solid_tree, solid_index = tree_of([0, 2, 4])
portal_tree, portal_index = tree_of([1])

# cube-map directions, grid x grid per side; each side is a 90-degree view, as a camera sees it
sides = []
ticks = (np.arange(grid) + 0.5) / grid * 2 - 1
for axis in range(3):
    for sign in (1.0, -1.0):
        side = []
        for a in ticks:
            for b in ticks:
                d = np.zeros(3)
                d[axis] = sign
                d[(axis + 1) % 3] = a
                d[(axis + 2) % 3] = b
                side.append(Vector(d / np.linalg.norm(d)))
        sides.append(side)

# The renderer draws a face whenever its sector (or the room behind it) is in the view's visible sector set (the
# portal traversal from the eye's sector), however the face lies (IndoorRenderer: faces by sector mask only; frustums
# cull billboards). Per view (a cube side): the set is every sector a ray of the view walks into through portals, the
# eye's sector and the sectors its near portals open; a ray's first drawn face outside the set is a hole.
# The player turns freely, so a doorway elsewhere in a 90-degree side is out of view for some way of looking at the face
# (Boot Camp's stove: its pipe, filed outdoors, was drawn only while the street door was in view; pin 008 of
# 2026-12-22, which the six fixed views passed). So only the rooms walked by the rays within `cone` steps of a ray count
# for the face it hits.
misses = defaultdict(lambda: {"rays": 0, "point": None})
skipped_origins = 0
rays_cast = 0
foreign_portals = 0


def walk(eye, direction, start):
    """The ray's hits [(face, point)] (its first opaque face, and the cut-outs before it) and the sectors it walks."""
    global foreign_portals
    position, travelled, current = eye, 0.0, start
    walked = {start}
    hits = []
    while travelled < max_distance:
        hit = solid_tree.ray_cast(position, direction, max_distance - travelled)
        if hit[0] is None:
            break
        distance = hit[3]
        face = int(tri_face[solid_index[hit[2]]])
        p_position, p_travel = position, 0.0
        while portal_tree is not None:
            p = portal_tree.ray_cast(p_position, direction, distance - p_travel)
            if p[0] is None:
                break
            portal = int(tri_face[portal_index[p[2]]])
            front, back = int(face_room[portal]), int(face_back[portal])
            if current == front:
                current = back
            elif current == back:
                current = front
            # a portal of a sector the ray walked through before (its line left that sector by another portal): the
            # engine clips every portal of a visible sector to the frustum it was entered with, unoccluded
            # (IndoorPortalVisibility), so it opens the sector across as well (Sturmford City: the lower street seen
            # down through the square's air over a portal of the street's own sector)
            elif front in walked:
                current = back
            elif back in walked:
                current = front
            else:
                foreign_portals += 1
            walked.add(current)
            p_travel += p[3] + 0.05
            p_position = position + direction * p_travel
        hits.append((face, hit[0]))
        if face_kind[face] == 2:            # a cut-out: drawn, and seen through
            travelled += distance + 0.05
            position = position + direction * (distance + 0.05)
            continue
        break
    return hits, walked


for k in range(len(origins)):
    foot = Vector(origins[k].tolist())
    eye = foot + Vector((0.0, 0.0, eye_height))
    # headroom: nothing between the floor and over the eye; clearance: no wall within 20 of the eye
    up = solid_tree.ray_cast(foot + Vector((0, 0, 1.0)), Vector((0, 0, 1.0)), eye_height + 20.0)
    if up[0] is not None:
        skipped_origins += 1
        continue
    close = False
    for angle in range(8):
        d = Vector((math.cos(angle * math.pi / 4), math.sin(angle * math.pi / 4), 0.0))
        if solid_tree.ray_cast(eye, d, 20.0)[0] is not None:
            close = True
            break
    if not close:                           # an eye no reachable air sees stands inside a wall or a sealed roof
        close = True
        for probe in probes[k]:
            if np.isnan(probe[0]):
                break
            way = Vector(probe.tolist()) - eye
            if way.length < 1.0 or solid_tree.ray_cast(eye, way.normalized(), way.length)[0] is None:
                close = False
                break
    if close:
        skipped_origins += 1
        continue
    start = int(origin_sector[k])
    opened = {int(s) for s in near_open[k] if s >= 0}
    for side in sides:
        whole = {start} | opened
        walks, side_hits = [], []
        for index, direction in enumerate(side):
            rays_cast += 1
            hits, walked = walk(eye, direction, start)
            whole |= walked
            walks.append(walked)
            side_hits += [(index, face, point) for face, point in hits]
        for index, face, point in side_hits:
            if face_kind[face] == 4:
                continue
            rooms = {int(face_room[face]), int(face_back[face]), *face_more[face]}
            if start in rooms or rooms & opened:
                continue
            if rooms & whole:
                if cone < 0:
                    continue
                row, column = divmod(index, grid)
                if any(rooms & walks[r * grid + c]
                       for r in range(max(row - cone, 0), min(row + cone, grid - 1) + 1)
                       for c in range(max(column - cone, 0), min(column + cone, grid - 1) + 1)):
                    continue
            entry = misses[(start, face)]
            entry["rays"] += 1
            if entry["point"] is None:
                entry["point"] = [round(point.x), round(point.y), round(point.z)]
                entry["eye"] = [round(eye.x), round(eye.y), round(eye.z)]
                entry["walk_sector"] = start
                entry["face_room"] = int(face_room[face])
                entry["face_back"] = int(face_back[face])

report = {"origins": int(len(origins)), "origins_skipped": skipped_origins, "rays": rays_cast,
          "foreign_portal_crossings": foreign_portals,
          "misses": [dict(value, origin_sector=key[0], face=key[1]) for key, value in
                     sorted(misses.items(), key=lambda kv: -kv[1]["rays"])]}
with open(out_path, "w") as handle:
    json.dump(report, handle)
print(f"visibility: {len(origins)} origins ({skipped_origins} skipped), {rays_cast} rays, "
      f"{sum(m['rays'] for m in report['misses'])} rays on faces seen without a portal", flush=True)
