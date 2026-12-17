#!/usr/bin/env python3
"""Faces that flicker or show their edges on Xeen's built maps (P2 feedback F30, F31; 2026-11-23).

The game draws every BModel face of an outdoor map and every face of an indoor map from both sides (no back-face
culling: game/outdoor/OutdoorRenderer.cpp and game/indoor/IndoorRenderer.cpp set no BGFX_STATE_CULL_* for them). So:

- `faces.back_to_back` (error): two drawn faces in one plane facing opposite ways whose polygons overlap. Both are drawn
  at the same depth from either side and each has its own lightmap, so they flicker (z-fighting): the Hunters' tent on
  X1 (the studio's tent lays its canvas once outward and once inward on the same points).
- `faces.coplanar` (error): two drawn faces in one plane facing the same way that overlap (the studio's build warns of
  these; a warning is easy to miss).
- `faces.on_land` (error, F58 2026-11-25): an upward model face lying on the land (within ON_LAND of the terrain as the
  game draws it) over ON_LAND_AREA square units: the face and the ground flicker (z-fighting). The ruins' sills where
  a wall is gone lay on the levelled land under the plot (X2 p11, X4 p2, X5 p5, X6 p2, p12). Decks, roads and slabs
  meant to cover the land stand over it; one that lies on it flickers just the same. Land as steep as ON_LAND_STEEP
  (0.35) or more crossing a level face is a seam, not a flicker (D-176: the band within ON_LAND is under a pixel wide),
  and is not counted. Each face is compared with its plane's own height at each sample (a sloping deck's mean height
  lay on the land somewhere along it).
- `faces.flipped` (error, F71 2026-11-26): a face of a rock shell (a `cave_mouth` or `hatch`) wound against its neighbours (every edge it shares with exactly
  one other face runs the same way in both, where a closed or open surface runs it once each way). The game draws the
  face, but the bake lights it from its back: it shows black (Sablewing's cave mouth on X7, p4/p5: the studio's cave
  shell chose each triangle's facing on its own and turned the ones a shake tilted down inward). Faces are flipped
  in turn until no face has more such edges than agreeing ones; what stays flipped is listed.
- `shell.rim_gap` (error, F79 2026-11-27): a hatch's shell (pit frame, wedge mound) with an open edge more than
  RIM_GAP over the land: an overhang showing its dark underside (D4's guild back stair over the street, p3).
- `roofs.open_soffit` (error, F97 2026-12-17): a model's sloped underside (a verge's soffit under a gable's overhang,
  facing down at a slope) with an edge that meets no other face of its model: the overhang's box is open there and the
  slope's underside and the gable show through from below (D1 p035, X1 p057-p060: the verge's end at the eaves line
  and the step to the eaves' flat soffit were never closed). Sampled every OPEN_SOFFIT_STEP along each edge; a point is
  closed when it lies on another face of the model (within a unit of its plane and polygon).
- `shell.open_edge` (error): a ruin's wall (a structure with `ruin:` in the map's sketch, or an indoor object with
  `ruin:`) must be a closed shell above the ground: every edge of its faces over the land is shared by another face.
  An open edge is a wall end or a corner seen as a paper-thin sheet (the Ruined watchtower on X1).

- Later states (F88, 2026-11-30, D6 p8 "The ruin of Castle Alamar"): an outdoor map's faces hidden at load and shown
  by an event of its script (`evt.SetFacetBit(<cog>, FacetBits.Invisible, 0)`: a staged alternate such as D6's
  `set:alamar`, the ruin shown and the whole castle hidden after m33.done) were never looked at. Every rule above now
  runs once more for each such event, on the faces drawn after it (the load state, less what the event hides, plus
  what it shows); a finding there names the event (`after event <n>`) and counts when it involves a shown model.
- `staged.shade` (error, F88): land that an event opens to the sky and that lay under a roof at load. The lighting is
  baked once, from the load state (tools/lighting/bake_outdoor.py skips faces hidden at load and lets the visible
  ones shade the land), so the land under a roofed model keeps that model's black shade when an event hides the
  model: the black floor inside Alamar's roofless ruin, the whole keep's footprint. Counted where, after the event,
  no drawn face stands over the land any more (SHADE_STEP samples whose four neighbours are open too, so the strip
  under a wall is not one), over SHADE_AREA or more. Since D-241 (2026-12-01) the bake writes a land-shade state for
  each group of cogs an event hides (`<stem>.landshade`, which the game lays over the land while the group is hidden)
  and records the groups in the map's `<stem>.bake.json` (`land_shade_groups`): a cog recorded there leaves no shade,
  so it is not counted. A finding is a map baked before D-241, or a script that hides a cog its bake did not (re-bake).
  Fix: re-bake, or cover the land in the later state.

Two planes are one when their normals agree within about a twentieth of a degree (opposite for back to back) and every
point of each face lies within one unit of the other's plane; an overlap counts from 8 square units and 1.5 units wide
on average (as the studio's core/Coplanar.h). Portal and invisible faces are not drawn and not looked at.
A back-to-back pair counts only where one side is open space (class Rays: six rays 2 off the pair). Indoors a pair
also counts only when one side measures as open space on 26 rays (`Rays.open_share`, faces met together counted as
backs): solids touching, or a solid's face on a room's wall, floor or ceiling, are drawn where nothing can see them
(F83 follow-up, 2026-11-27: 99 of the 365 indoor findings were such contacts). Since D-213 the studio leaves out a
block's side or underside that opposite faces of its plane wholly cover, so rays from inside the block leave through
the gap and meet the cover's front; a side also counts as a solid's inside when a face whose back is on it belongs to
a solid whose only open edges lie on such covers (`Rays.lost_face`; tests: tools/xeen/test_check_faces.py).

  python3 tools/xeen/check_faces.py                       # every installed Xeen map (assets_dev)
  python3 tools/xeen/check_faces.py --maps xeen_x1,xeen_d1 [--assets ROOT] [--file built.odm] [--json out.json]
  python3 tools/xeen/check_faces.py --check               # exit 1 on any error not listed in check_faces.yml
                                                          # (and a note for each indoor kept line that matched
                                                          # nothing on the BLVs checked: delete it, D-213)
  python3 tools/xeen/check_faces.py --self-test           # the plane test on known faces

Each map is exported once with `oymap export` into the cache (`output/xeen_fb/faces_cache/`, refreshed when the map
is newer). Known findings that a decision keeps are listed in `tools/xeen/check_faces.yml` with the reason.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
OYMAP = ROOT / 'openyamm-studio' / 'build-xeen' / 'oymap'
PORTAL = 0x00000001
INVISIBLE = 0x00002000
NORMAL_COS = math.cos(math.radians(0.05))
PLANE_UNITS = 1.0
MIN_AREA = 8.0
MIN_WIDTH = 1.5
EDGE_OPEN = 8.0        # an edge is open when more than this much of it has no other face along it
OVER_LAND = 8.0        # an edge counts as over the land when one end stands this far over the terrain


def export_map(path: Path, assets: Path, cache: Path) -> dict:
    cache.mkdir(parents=True, exist_ok=True)
    out = cache / (path.name + '.json')
    if not out.exists() or out.stat().st_mtime < path.stat().st_mtime:
        subprocess.run([str(OYMAP), 'export', str(path), '--world', 'xeen', '--assets', str(assets), '--out',
                        str(out)], capture_output=True, text=True, timeout=600, check=True)
    return json.loads(out.read_text())['map']


# ---- geometry ----

def unit(vector):
    length = math.sqrt(sum(component * component for component in vector)) or 1.0
    return tuple(component / length for component in vector)


def basis(normal):
    nx, ny, nz = normal
    helper = (0.0, 0.0, 1.0) if abs(nz) < 0.9 else (1.0, 0.0, 0.0)
    u = unit((helper[1] * nz - helper[2] * ny, helper[2] * nx - helper[0] * nz, helper[0] * ny - helper[1] * nx))
    v = (ny * u[2] - nz * u[1], nz * u[0] - nx * u[2], nx * u[1] - ny * u[0])
    return u, v


def area2(points):
    total = 0.0
    for index, (x1, y1) in enumerate(points):
        x2, y2 = points[(index + 1) % len(points)]
        total += x1 * y2 - x2 * y1
    return total * 0.5


def perimeter2(points):
    return sum(math.dist(points[index], points[(index + 1) % len(points)]) for index in range(len(points)))


def clip(subject, clipper):
    """Sutherland-Hodgman: subject clipped by a convex clipper (both counter-clockwise)."""
    output = subject
    for index in range(len(clipper)):
        if not output:
            break
        a = clipper[index]
        b = clipper[(index + 1) % len(clipper)]
        inputs = output
        output = []

        def inside(p):
            return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

        def cross(p, q):
            dx1, dy1 = q[0] - p[0], q[1] - p[1]
            dx2, dy2 = b[0] - a[0], b[1] - a[1]
            denominator = dx1 * dy2 - dy1 * dx2
            if abs(denominator) < 1e-12:
                return q
            t = ((a[0] - p[0]) * dy2 - (a[1] - p[1]) * dx2) / denominator
            return (p[0] + dx1 * t, p[1] + dy1 * t)

        for position, current in enumerate(inputs):
            previous = inputs[position - 1]
            if inside(current):
                if not inside(previous):
                    output.append(cross(previous, current))
                output.append(current)
            elif inside(previous):
                output.append(cross(previous, current))
    return output


def triangles(points):
    """The polygon cut into triangles by ear clipping. Most faces are convex, but the studio's slabs round a stairwell
    are L-shaped and a cornice band is a ring cut open: a fan from the first corner of such a face covered ground
    outside it, and the landing tops lying in the gap counted as overlaps (XD-12, DD-22; F83 follow-up 2026-11-27)."""
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    pts = [p for index, p in enumerate(points) if p != points[index - 1]]
    if len(pts) < 3:
        return []
    if area2(pts) < 0:
        pts = pts[::-1]
    if all(cross(pts[index - 1], pts[index], pts[(index + 1) % len(pts)]) >= -1e-6 for index in range(len(pts))):
        # convex: the fan, as before (the overlap's width sums the pieces' edges, so the cut is kept the same)
        return [[points[0], points[index], points[index + 1]] for index in range(1, len(points) - 1)]

    result = []
    remaining = list(pts)
    guard = 0
    while len(remaining) > 3 and guard < 4 * len(pts):
        guard += 1
        count = len(remaining)
        for index in range(count):
            a, b, c = remaining[index - 1], remaining[index], remaining[(index + 1) % count]
            if cross(a, b, c) <= 1e-9:
                continue
            if any(p not in (a, b, c) and cross(a, b, p) >= -1e-9 and cross(b, c, p) >= -1e-9
                   and cross(c, a, p) >= -1e-9 for p in remaining):
                continue
            result.append([a, b, c])
            del remaining[index]
            break
        else:
            # no ear (collinear corners only): drop the flattest corner
            index = min(range(count), key=lambda i: abs(cross(remaining[i - 1], remaining[i],
                                                                remaining[(i + 1) % count])))
            del remaining[index]
    if len(remaining) == 3 and abs(cross(*remaining)) > 1e-9:
        result.append(remaining)
    return result


def overlap(first, second):
    """The area two polygons of one plane share (each split into triangles, so concave faces count right), and its
    average width (twice the area over the perimeter of the shared parts)."""
    total = 0.0
    perimeter = 0.0
    for a in triangles(first):
        if area2(a) < 0:
            a = a[::-1]
        for b in triangles(second):
            if area2(b) < 0:
                b = b[::-1]
            shared = clip(a, b)
            if len(shared) >= 3:
                piece = abs(area2(shared))
                if piece > 1e-6:
                    total += piece
                    perimeter += perimeter2(shared)
    return total, (2.0 * total / perimeter if perimeter > 0 else 0.0)


# ---- faces of a map ----

class Face:
    __slots__ = ('index', 'model', 'texture', 'points', 'normal', 'd', 'event', 'cog')

    def __init__(self, index, model, texture, points, normal, event, cog=0):
        self.cog = cog
        self.index = index
        self.model = model
        self.texture = texture
        self.points = points
        self.normal = normal
        self.d = -sum(normal[axis] * points[0][axis] for axis in range(3))
        self.event = event


def faces_of(data: dict, hides=frozenset(), shows=frozenset()) -> list[Face]:
    """The drawn faces. Outdoors `hides` and `shows` (face cog numbers) give a later state: the load state less the
    faces an event hides, plus the textured faces it shows (staged_states)."""
    faces = []
    if data.get('kind') == 'outdoor' or 'bmodels' in data:
        for model in data['bmodels']:
            vertices = model['vertices']
            for face in model['faces']:
                cog = face.get('cog_number') or 0
                if face['attributes'] & PORTAL or (cog and cog in hides):
                    continue
                if face['attributes'] & INVISIBLE and not (cog and cog in shows and face['texture']):
                    continue
                points = [tuple(float(c) for c in vertices[i]) for i in face['vertices']]
                if len(points) < 3:
                    continue
                normal = unit(face['plane_normal'])
                faces.append(Face(len(faces), model['name'], face['texture'].lower(), points, normal,
                                  face.get('cog_trigger') or face.get('cog_number') or 0, cog))
    else:
        vertices = data['vertices']
        for number, face in enumerate(data['faces']):
            if face.get('is_portal') or face['attributes'] & (PORTAL | INVISIBLE):
                continue
            points = [tuple(float(c) for c in vertices[i]) for i in face['vertices']]
            if len(points) < 3:
                continue
            normal = unit(face['plane_normal'])
            faces.append(Face(len(faces), 'face %d (sector %d)' % (number, face.get('room', -1)),
                              face['texture'].lower(), points, normal, face.get('cog_number') or 0))
    return faces


def plane_pairs(faces: list[Face]):
    """Pairs of faces in one plane: (first, second, same way)."""
    buckets = defaultdict(list)
    for face in faces:
        # a plane's key with the normal folded to one side, so back-to-back faces share it
        n = face.normal
        sign = 1.0
        for component in n:
            if abs(component) > 1e-6:
                sign = 1.0 if component > 0 else -1.0
                break
        folded = (n[0] * sign, n[1] * sign, n[2] * sign)
        distance = face.d * sign
        # the distance coarse: two faces of one plane tilted by rounding differ in it by more than they lie apart
        key = (round(folded[0] * 200), round(folded[1] * 200), round(folded[2] * 200), round(distance / 32.0))
        buckets[key].append(face)
    seen = set()
    for key, members in buckets.items():
        near = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for dd in (-1, 0, 1):
                        near.extend(buckets.get((key[0] + dx, key[1] + dy, key[2] + dz, key[3] + dd), ()))
        for first in members:
            for second in near:
                if second.index <= first.index or (first.index, second.index) in seen:
                    continue
                dot = sum(first.normal[axis] * second.normal[axis] for axis in range(3))
                if abs(dot) < NORMAL_COS:
                    continue
                same = dot > 0
                # One plane: every point of each face within a unit of the other's plane. Comparing the planes'
                # constants alone cannot tell faces 8 apart 20,000 units out once integer vertices tilt one of them
                # by a few hundredths of a degree (a fence rail's two sides on a slope, X5 palisade_1).
                if (max(abs(sum(first.normal[axis] * p[axis] for axis in range(3)) + first.d) for p in second.points)
                        > PLANE_UNITS
                        or max(abs(sum(second.normal[axis] * p[axis] for axis in range(3)) + second.d)
                               for p in first.points) > PLANE_UNITS):
                    continue
                if any(max(p[axis] for p in first.points) < min(p[axis] for p in second.points) - 0.5
                       or min(p[axis] for p in first.points) > max(p[axis] for p in second.points) + 0.5
                       for axis in range(3)):
                    continue
                seen.add((first.index, second.index))
                yield first, second, same


class Rays:
    """Where a point stands: in the open (a ray from it meets a face's front first, the land from above, or nothing)
    or shut inside a solid (its rays meet faces' backs). Faces face out of the solids they bound (BModels outdoors,
    the rooms' walls indoors), so two solids touching leave their touching faces back to back, unseen.
    Faces in a cut-out texture (bars, cages, grates: `see_through`) do not stop a ray: the closing faces of a cage or a
    grate leaf that lie on a wall or a floor show through its bars and flicker there (F83, DD-09 p2, DD-12 p1)."""

    CELL = 512.0
    REACH = 8192.0
    TOGETHER = 1.0     # faces a ray meets within this of each other are one surface
    SPHERE = [unit((x + 0.0131, y + 0.0093, z + 0.0071)) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1)
              if (x, y, z) != (0, 0, 0)]
    INSIDE = 0.3       # an open share under this on both sides: the pair lies between solids (F83 follow-up)
    DIRECTIONS = [(1, 0.013, 0.007), (-1, -0.011, 0.009), (0.012, 1, 0.006), (-0.008, -1, 0.011),
                  (0.009, 0.007, 1), (0.006, -0.012, -1)]

    def __init__(self, faces: list[Face], terrain: Terrain | None, see_through: frozenset = frozenset()):
        self.terrain = terrain
        self.grid = defaultdict(list)
        self.flat = {}
        for face in faces:
            if face.texture in see_through:
                continue
            lo = [min(p[axis] for p in face.points) for axis in range(2)]
            hi = [max(p[axis] for p in face.points) for axis in range(2)]
            for gx in range(int(lo[0] // self.CELL), int(hi[0] // self.CELL) + 1):
                for gy in range(int(lo[1] // self.CELL), int(hi[1] // self.CELL) + 1):
                    self.grid[(gx, gy)].append(face)
            u, v = basis(face.normal)
            self.flat[face.index] = (u, v, [(sum(p[i] * u[i] for i in range(3)), sum(p[i] * v[i] for i in range(3)))
                                            for p in face.points])

    def hit(self, face: Face, origin, direction):
        denominator = sum(face.normal[axis] * direction[axis] for axis in range(3))
        if abs(denominator) < 1e-9:
            return None
        t = -(sum(face.normal[axis] * origin[axis] for axis in range(3)) + face.d) / denominator
        if t <= 0.5 or t > self.REACH:
            return None
        point = [origin[axis] + direction[axis] * t for axis in range(3)]
        u, v, polygon = self.flat[face.index]
        px = sum(point[i] * u[i] for i in range(3))
        py = sum(point[i] * v[i] for i in range(3))
        inside = False
        for index, (x1, y1) in enumerate(polygon):
            x2, y2 = polygon[index - 1]
            if (y1 > py) != (y2 > py) and px < (x2 - x1) * (py - y1) / (y2 - y1) + x1:
                inside = not inside
        return (t, denominator < 0) if inside else None

    def ray_first(self, origin, direction, skip) -> str:
        """What a ray meets first: 'front', 'back', 'together' (a face's back and another's front at one distance:
        one surface seen from one side, such as a solid's face flush with a room's wall) or 'none'."""
        return self.ray_meets(origin, direction, skip)[0]

    def ray_meets(self, origin, direction, skip) -> tuple:
        """ray_first's answer and the nearest face met (None when nothing is met)."""
        direction = unit(direction)
        cells = set()
        steps = int(self.REACH // 256) + 1
        for step in range(steps):
            x = origin[0] + direction[0] * step * 256
            y = origin[1] + direction[1] * step * 256
            cells.add((int(x // self.CELL), int(y // self.CELL)))
            if abs(direction[2]) > 0.99:
                break
        hits = []
        for cell in cells:
            for face in self.grid.get(cell, ()):
                if face.index in skip:
                    continue
                found = self.hit(face, origin, direction)
                if found:
                    hits.append((found[0], found[1], face))
        if not hits:
            return 'none', None
        nearest, _, face = min(hits, key=lambda found: found[0])
        sides = {found[1] for found in hits if found[0] <= nearest + self.TOGETHER}
        return ('together' if len(sides) == 2 else ('front' if True in sides else 'back')), face

    def ray_open(self, origin, direction, skip) -> bool:
        direction = unit(direction)
        cells = set()
        steps = int(self.REACH // 256) + 1
        for step in range(steps):
            x = origin[0] + direction[0] * step * 256
            y = origin[1] + direction[1] * step * 256
            cells.add((int(x // self.CELL), int(y // self.CELL)))
            if abs(direction[2]) > 0.99:
                break
        best = None
        for cell in cells:
            for face in self.grid.get(cell, ()):
                if face.index in skip:
                    continue
                found = self.hit(face, origin, direction)
                if found and (best is None or found[0] < best[0]):
                    best = found
        if self.terrain is not None and direction[2] < 0:
            reach = best[0] if best else self.REACH
            t = 16.0
            while t < reach:
                point = [origin[axis] + direction[axis] * t for axis in range(3)]
                if point[2] < self.terrain.height(point[0], point[1]):
                    return True
                t += 32.0
        if best is None:
            # outdoors a ray that meets nothing reaches the sky; indoors everything outside the rooms is rock
            return self.terrain is not None
        return best[1]

    def open_at(self, point, skip) -> bool:
        votes = sum(1 for direction in self.DIRECTIONS if self.ray_open(point, direction, skip))
        return votes >= 4

    def open_share(self, point, side, skip) -> float:
        """The share of 26 rays (every direction but those into the pair's plane) that meet a face's front, faces
        met together counted as a back. Open space measures 0.8 to 1 (every spawn point of the Xeen BLVs); inside a
        solid the rays meet its faces from behind, and only those leaving through a side it leaves open against a
        room's wall, floor or ceiling meet a front."""
        fronts, backs, met = self.side_counts(point, side, skip)
        return fronts / met if met else 0.0

    def side_counts(self, point, side, skip, backed=None) -> tuple:
        """open_share's rays: how many meet a front first, how many a back alone, and how many meet anything; the
        faces met from behind are added to `backed` (a dict by face index)."""
        met = fronts = backs = 0
        for direction in self.SPHERE:
            if sum(direction[axis] * side[axis] for axis in range(3)) < -0.3:
                continue
            result, face = self.ray_meets(point, direction, skip)
            if result == 'none':
                continue
            met += 1
            fronts += result == 'front'
            if result == 'back':
                backs += 1
                if backed is not None:
                    backed[face.index] = face
        return fronts, backs, met

    def enclosed(self, point, side, skip) -> bool:
        """Outdoors: whether `point` lies inside a solid standing on the land. Of the 26 rays on `side`'s half, too
        few (under INSIDE) meet a face's front first or reach the sky; a ray that meets a face from behind, or the land
        before any face (a step block or a wall end has no underside: the land closes it), counts as closed.
        F97 follow-up (2026-12-17, X2's quay stairs run up over the terrace's slope to its top: their step blocks and
        the retaining walls' ends beside them touch above the land, which the six rays of open_at read as open)."""
        if point[2] < self.terrain.height(point[0], point[1]) - 2.0:
            return True     # under the land: nothing sees it
        opened = met = 0
        for direction in self.SPHERE:
            if sum(direction[axis] * side[axis] for axis in range(3)) < -0.3:
                continue
            met += 1
            result, face = self.ray_meets(point, direction, skip)
            reach = self.REACH
            if face is not None:
                found = self.hit(face, point, unit(direction))
                reach = found[0] if found else self.REACH
            landed = False
            if direction[2] < 0:
                t = 4.0
                while t < reach:
                    under = [point[axis] + direction[axis] * t for axis in range(3)]
                    if under[2] < self.terrain.height(under[0], under[1]):
                        landed = True
                        break
                    t += 16.0
            if landed:
                continue
            opened += result in ('none', 'front')
        return met > 0 and opened / met < self.INSIDE

    def inside(self, first: Face, second: Face, centre, way: float, skip) -> bool:
        """Whether the side `way` (along `first`'s normal or against it) of a back-to-back pair measures as the
        inside of a solid: its open share under INSIDE, or a face of a solid that lost faces only to covers
        (`lost_face`) has that side behind it: the pair's face whose back is on that side, or a face its rays meet
        from behind. D-213 (2026-11-27): the studio no longer builds a block's side or underside that opposite faces
        of its plane wholly cover, so rays from inside the block leave through the gap and meet the cover's front,
        where they met the block's face and the cover together before (P4's steps, XD-02's crossbeam on its posts,
        XD-13's landing under a wall block)."""
        side = [first.normal[axis] * way for axis in range(3)]
        backed = {}
        fronts, backs, met = self.side_counts([centre[axis] + side[axis] * 2.0 for axis in range(3)], side, skip,
                                              backed)
        if (fronts / met if met else 0.0) < self.INSIDE:
            return True
        held = backs * self.HELD >= met > 0
        if self.lost_face(second if way > 0 else first, skip, held):
            return True
        # a face met from behind counts only when many rays meet backs, and only on this side of the pair's plane
        # (the pair's faces are skipped whole, so a ray can pass a wall of the pair into the other side)
        plane = -sum(side[axis] * centre[axis] for axis in range(3))
        return held and any(
            all(sum(side[axis] * p[axis] for axis in range(3)) + plane >= -PLANE_UNITS for p in face.points)
            and self.lost_face(face, skip, held) for face in backed.values())

    LOST_OFF = 1.5     # how far behind a face its lost neighbour's cover is looked for
    HELD = 4           # a side whose rays meet a back alone at least once in this many shows the face's solid

    def lost_face(self, face: Face, pair, held: bool = False) -> bool:
        """Whether `face` is a side of a solid that lost faces only to covers (D-213), so that what lies behind it is
        that solid's inside. True when the face shares an edge with another face of its solid (a face not in its
        plane that runs the edge the other way, as two faces of one closed surface do: so not a lone sheet, nor a
        wall whose edge only lies along it), or `held` (its side's rays meet backs), and each edge no such face
        shares lies in the plane of a cover (an opaque face that reaches behind `face` there, with `face` on its
        front side) or runs outside the rooms. The studio leaves out a block's side or underside that opposite faces
        of its plane wholly cover, and those covers are what now meets the edges (a landing top's edges on the
        room's walls when its sides are gone, XD-13; a level top on the cave walls, XD-02). A face of a cut-out
        texture (a cage's lid) is never judged so: the space behind it shows through."""
        if face.index not in self.flat:
            return False
        lo = [min(p[axis] for p in face.points) - 2.0 for axis in range(3)]
        hi = [max(p[axis] for p in face.points) + 2.0 for axis in range(3)]
        near = {}
        for gx in range(int(lo[0] // self.CELL), int(hi[0] // self.CELL) + 1):
            for gy in range(int(lo[1] // self.CELL), int(hi[1] // self.CELL) + 1):
                for other in self.grid.get((gx, gy), ()):
                    if other.index == face.index or other.index in pair:
                        continue
                    if any(max(p[axis] for p in other.points) < lo[axis]
                           or min(p[axis] for p in other.points) > hi[axis] for axis in range(3)):
                        continue
                    near[other.index] = other
        shared = False
        open_points = []
        for index, a in enumerate(face.points):
            b = face.points[(index + 1) % len(face.points)]
            length = math.dist(a, b)
            if length < 2.0:
                continue
            way = [(b[axis] - a[axis]) / length for axis in range(3)]
            spans = []
            beside = False
            for other in near.values():
                dot = sum(other.normal[axis] * face.normal[axis] for axis in range(3))
                if dot < -NORMAL_COS:
                    continue      # a face back to back with this one is no neighbour of its solid
                for position, c in enumerate(other.points):
                    d = other.points[(position + 1) % len(other.points)]
                    if point_line_distance(c, a, b) > 1.0 or point_line_distance(d, a, b) > 1.0:
                        continue
                    if sum((d[axis] - c[axis]) * way[axis] for axis in range(3)) >= 0:
                        continue      # run the same way: not the next face of this face's surface
                    ends = sorted(sum((p[axis] - a[axis]) * way[axis] for axis in range(3)) for p in (c, d))
                    low, high = max(ends[0], 0.0), min(ends[1], length)
                    if high - low > 0.5:
                        spans.append((low, high))
                        beside = beside or dot < NORMAL_COS
            tolerance = min(EDGE_OPEN, 0.25 * length)
            covered = _covered(spans, 0.0)
            if length - covered <= tolerance:
                shared = shared or beside
                continue
            # inward: along the face, from the edge towards its middle
            inward = [sum(p[axis] for p in face.points) / len(face.points) - (a[axis] + b[axis]) / 2.0
                      for axis in range(3)]
            along = sum(inward[axis] * way[axis] for axis in range(3))
            inward = unit([inward[axis] - way[axis] * along for axis in range(3)])
            for share in (0.1, 0.3, 0.5, 0.7, 0.9):
                t = share * length
                if not any(low <= t <= high for low, high in spans):
                    open_points.append(([a[axis] + way[axis] * t for axis in range(3)], inward))
        if not (shared or held) or not open_points:
            return False
        for point, inward in open_points:
            behind = [point[axis] - face.normal[axis] * self.LOST_OFF for axis in range(3)]
            if any(self.covers(other, face, point, behind) for other in near.values()):
                continue
            # the solid's corner there lies outside the rooms, behind an opaque face (a stair's side wall run into
            # the room's wall, XD-03)
            corner = [behind[axis] + inward[axis] * self.LOST_OFF for axis in range(3)]
            if not any(self.walls_off(other, corner) for other in near.values()):
                return False
        return True

    ROCK = 32.0        # how far behind a face a point counts as walled off by it

    def walls_off(self, wall: Face, point) -> bool:
        """Whether `point` lies behind `wall` (on its back side, within ROCK, inside its outline)."""
        distance = sum(wall.normal[axis] * point[axis] for axis in range(3)) + wall.d
        if not -self.ROCK <= distance < -0.5:
            return False
        u, v, polygon = self.flat[wall.index]
        return point_in(polygon, sum(point[axis] * u[axis] for axis in range(3)),
                        sum(point[axis] * v[axis] for axis in range(3)))

    def covers(self, cover: Face, face: Face, point, behind) -> bool:
        """Whether `cover` holds the edge point `point` of `face` in its plane, reaches behind `face` there (`behind`)
        and has `face` on its front side: the cover of a face of `face`'s solid that the studio did not build."""
        if abs(sum(cover.normal[axis] * face.normal[axis] for axis in range(3))) > 0.99:
            return False
        if abs(sum(cover.normal[axis] * point[axis] for axis in range(3)) + cover.d) > PLANE_UNITS:
            return False
        if any(sum(cover.normal[axis] * p[axis] for axis in range(3)) + cover.d < -PLANE_UNITS for p in face.points):
            return False
        u, v, polygon = self.flat[cover.index]
        px = sum(behind[axis] * u[axis] for axis in range(3))
        py = sum(behind[axis] * v[axis] for axis in range(3))
        return point_in(polygon, px, py)


def coplanar_findings(faces: list[Face], terrain: Terrain | None = None,
                      see_through: frozenset = frozenset()) -> list[dict]:
    findings = []
    rays = None
    for first, second, same in plane_pairs(faces):
        u, v = basis(first.normal)
        flat_first = [(sum(p[i] * u[i] for i in range(3)), sum(p[i] * v[i] for i in range(3))) for p in first.points]
        flat_second = [(sum(p[i] * u[i] for i in range(3)), sum(p[i] * v[i] for i in range(3))) for p in second.points]
        area, width = overlap(flat_first, flat_second)
        if area < MIN_AREA or width < MIN_WIDTH:
            continue
        middle = [round(sum(p[axis] for p in first.points) / len(first.points)) for axis in range(3)]
        if not same:
            # back to back: seen only when one of its sides is open space (two solids touching hide both)
            if rays is None:
                rays = Rays(faces, terrain, see_through)
            skip = {first.index, second.index}
            centre = shared_centre(first, second, u, v, flat_first, flat_second)
            sides = [rays.open_at([centre[axis] + first.normal[axis] * way * 2.0 for axis in range(3)], skip)
                     for way in (1.0, -1.0)]
            if not any(sides):
                continue
            # Six rays decide a tie between a solid's face and the room face it lies on by the order the faces are
            # listed in; indoors, a pair both of whose sides measure as the inside of a solid is a contact between
            # solids (a beam's underside on a post, a stair's head against its end wall), drawn nowhere it can be
            # seen (F83 follow-up 2026-11-27: about 90 of the dungeons' findings).
            # D-213: a block's face the studio no longer builds lets those rays out of the block to meet its
            # cover's front; the pair's own face still shows such a block (Rays.lost_face).
            if terrain is None and all(rays.inside(first, second, centre, way, skip) for way in (1.0, -1.0)):
                continue
            # Outdoors, two solids on the land touching in the pair's plane (Rays.enclosed on both sides)
            # (8 off the plane: the rays' slight skew carried a ray from 2 off out past the edge of a top it met)
            if terrain is not None and all(rays.enclosed([centre[axis] + first.normal[axis] * way * 8.0
                                                          for axis in range(3)],
                                                         [first.normal[axis] * way for axis in range(3)], skip)
                                           for way in (1.0, -1.0)):
                continue
        rule = 'faces.coplanar' if same else 'faces.back_to_back'
        findings.append({'rule': rule, 'severity': 'error', 'model': first.model, 'other': second.model,
                         'textures': [first.texture, second.texture], 'area': round(area), 'at': middle,
                         'text': '%s (%s) and %s (%s): one plane, %s, overlap %d sq units at %s' % (
                             first.model, first.texture, second.model, second.texture,
                             'facing the same way' if same else 'back to back', area, middle)})
    return findings


def shared_centre(first, second, u, v, flat_first, flat_second):
    """The middle of the two faces' shared part, back in 3D on the first face's plane."""
    best = None
    for a in triangles(flat_first):
        if area2(a) < 0:
            a = a[::-1]
        for b in triangles(flat_second):
            if area2(b) < 0:
                b = b[::-1]
            shared = clip(a, b)
            if len(shared) >= 3:
                piece = abs(area2(shared))
                if best is None or piece > best[0]:
                    best = (piece, (sum(p[0] for p in shared) / len(shared), sum(p[1] for p in shared) / len(shared)))
    cx, cy = best[1]
    n = first.normal
    w = -first.d
    return [u[axis] * cx + v[axis] * cy + n[axis] * w for axis in range(3)]


# ---- terrain ----

class Terrain:
    def __init__(self, data):
        terrain = data['terrain']
        self.width = terrain['width']
        self.scale = terrain['height_scale']
        self.heights = terrain['height_map']

    def node(self, x, y):
        x = min(max(x, 0), self.width - 1)
        y = min(max(y, 0), self.width - 1)
        return self.heights[y * self.width + x] * self.scale

    def height(self, wx, wy):
        gx = wx / 512.0 + 64.0
        gy = 64.0 - wy / 512.0
        x0 = int(math.floor(gx))
        y0 = int(math.floor(gy))
        fx = gx - x0
        fy = gy - y0
        z00, z10 = self.node(x0, y0), self.node(x0 + 1, y0)
        z01, z11 = self.node(x0, y0 + 1), self.node(x0 + 1, y0 + 1)
        # the game's split (OutdoorMovementController terrainSlopeTooHigh)
        if fx >= fy:
            return z00 + (z10 - z00) * fx + (z11 - z10) * fy
        return z00 + (z11 - z01) * fx + (z01 - z00) * fy


# ---- open edges of ruins ----

def ruin_ids(project: Path) -> set[str]:
    ids = set()
    for name in ('sketch.yml', 'objects.yml'):
        path = project / name
        if not path.exists():
            continue
        data = yaml.safe_load(path.read_text()) or {}
        for key in ('structures', 'objects'):
            for entry in data.get(key) or []:
                if not isinstance(entry, dict):
                    continue
                if entry.get('ruin') or any(isinstance(part, dict) and part.get('ruin')
                                            for part in entry.get('parts') or []):
                    ids.add(entry.get('id'))
    return ids


def open_edges(faces: list[Face], terrain: Terrain | None, floor_z=None) -> list[tuple]:
    """Edges of the faces (one model) not lying along another face's edge for more than EDGE_OPEN units."""
    lines = defaultdict(list)
    edges = []
    for face in faces:
        for index, a in enumerate(face.points):
            b = face.points[(index + 1) % len(face.points)]
            length = math.dist(a, b)
            if length < 1.0:
                continue
            direction = tuple((b[axis] - a[axis]) / length for axis in range(3))
            # fold the direction to one way round
            for component in direction:
                if abs(component) > 1e-6:
                    if component < 0:
                        direction = tuple(-c for c in direction)
                        a, b = b, a
                    break
            # the line's closest point to the origin
            t = -sum(a[axis] * direction[axis] for axis in range(3))
            foot = tuple(a[axis] + direction[axis] * t for axis in range(3))
            key = (round(direction[0] * 100), round(direction[1] * 100), round(direction[2] * 100),
                   round(foot[0] / 4), round(foot[1] / 4), round(foot[2] / 4))
            start = sum(a[axis] * direction[axis] for axis in range(3))
            end = sum(b[axis] * direction[axis] for axis in range(3))
            edge = (face.index, a, b, key, start, end)
            edges.append(edge)
            lines[key].append(edge)
    found = []
    for face_index, a, b, key, start, end in edges:
        if terrain is not None:
            over = max(a[2] - terrain.height(a[0], a[1]), b[2] - terrain.height(b[0], b[1]))
        else:
            over = max(a[2], b[2]) - (floor_z if floor_z is not None else -1e9)
        if over <= OVER_LAND:
            continue
        covers = []
        for dk0 in (-1, 0, 1):
            for dk3 in (-1, 0, 1):
                for dk4 in (-1, 0, 1):
                    for dk5 in (-1, 0, 1):
                        near = (key[0] + dk0 * 0, key[1], key[2], key[3] + dk3, key[4] + dk4, key[5] + dk5)
                        for other in lines.get(near, ()):
                            if other[0] == face_index:
                                continue
                            # the other edge must lie on this edge's line
                            if point_line_distance(other[1], a, b) > 1.0 or point_line_distance(other[2], a, b) > 1.0:
                                continue
                            covers.append((max(start, other[4]), min(end, other[5])))
        covered = _covered(covers, start)
        if (end - start) - covered > EDGE_OPEN:
            # 2026-11-27 (xeen-fb6-outdoor2-x): an edge along a few shorter edges that bend by a fraction of a unit
            # (an arch's head cut at other points by the face beside it: X1's shaft-head and D1's DD-01 wedge hatches,
            # whose crowns read as open) falls in other direction keys, and its line's foot far from the origin moves
            # with the direction: look along every edge of the model within a unit of this one
            covers = []
            for other in edges:
                if other[0] == face_index or point_line_distance(other[1], a, b) > 1.0 \
                        or point_line_distance(other[2], a, b) > 1.0:
                    continue
                ends = sorted(sum((other[i][axis] - a[axis]) * (b[axis] - a[axis]) for axis in range(3))
                              / max(end - start, 1e-9) + start for i in (1, 2))
                covers.append((max(start, ends[0]), min(end, ends[1])))
            covered = _covered(covers, start)
        if (end - start) - covered > EDGE_OPEN:
            found.append((a, b, (end - start) - covered))
    return found


def _covered(covers, start):
    """How much of an edge from `start` the spans (low, high) along its line cover."""
    covered = 0.0
    reach = start
    for low, high in sorted(c for c in covers if c[1] > c[0]):
        if high <= reach:
            continue
        covered += high - max(low, reach)
        reach = high
    return covered


def point_line_distance(point, a, b):
    ab = [b[axis] - a[axis] for axis in range(3)]
    ap = [point[axis] - a[axis] for axis in range(3)]
    length = math.sqrt(sum(c * c for c in ab)) or 1.0
    cross = (ab[1] * ap[2] - ab[2] * ap[1], ab[2] * ap[0] - ab[0] * ap[2], ab[0] * ap[1] - ab[1] * ap[0])
    return math.sqrt(sum(c * c for c in cross)) / length


def shell_findings(faces: list[Face], ruins: set[str], terrain: Terrain | None) -> list[dict]:
    findings = []
    by_model = defaultdict(list)
    for face in faces:
        base = face.model.split('#')[0]
        if base in ruins:
            by_model[face.model].append(face)
    for model, members in sorted(by_model.items()):
        edges = open_edges(members, terrain)
        if not edges:
            continue
        total = sum(length for _, _, length in edges)
        first = edges[0]
        findings.append({'rule': 'shell.open_edge', 'severity': 'error', 'model': model, 'other': '',
                         'textures': sorted({face.texture for face in members}), 'area': round(total),
                         'at': [round(c) for c in first[0]],
                         'text': '%s: a ruin with %d open edges over the land (%d units in all; first from %s to %s): '
                                 'wall ends or corners drawn as single sheets' % (
                                     model, len(edges), total, [round(c) for c in first[0]],
                                     [round(c) for c in first[1]])})
    return findings


OPEN_SOFFIT_STEP = 8.0
OPEN_SOFFIT_LENGTH = 12.0     # open runs shorter than this along one edge are not counted


_FLAT_CACHE = {}


def _flat_of(face: Face):
    key = id(face)
    cached = _FLAT_CACHE.get(key)
    if cached is None or cached[0] is not face:
        u, v = basis(face.normal)
        flat = [(sum(p[axis] * u[axis] for axis in range(3)), sum(p[axis] * v[axis] for axis in range(3)))
                for p in face.points]
        box = tuple((min(p[axis] for p in face.points), max(p[axis] for p in face.points)) for axis in range(3))
        cached = (face, u, v, flat, box)
        _FLAT_CACHE[key] = cached
    return cached


def _on_face(face: Face, point, slack: float = 1.0) -> bool:
    """Whether `point` lies on the face: within `slack` of its plane and of its polygon."""
    _, u, v, flat, box = _flat_of(face)
    for axis in range(3):
        if point[axis] < box[axis][0] - slack or point[axis] > box[axis][1] + slack:
            return False
    if abs(sum(face.normal[axis] * point[axis] for axis in range(3)) + face.d) > slack:
        return False
    x = sum(point[axis] * u[axis] for axis in range(3))
    y = sum(point[axis] * v[axis] for axis in range(3))
    if point_in(flat, x, y):
        return True
    for index, a in enumerate(flat):
        b = flat[(index + 1) % len(flat)]
        if point_line_distance((x, y, 0.0), (a[0], a[1], 0.0), (b[0], b[1], 0.0)) <= slack:
            low_x, high_x = sorted((a[0], b[0]))
            low_y, high_y = sorted((a[1], b[1]))
            if low_x - slack <= x <= high_x + slack and low_y - slack <= y <= high_y + slack:
                return True
    return False


def soffit_findings(faces: list[Face]) -> list[dict]:
    """roofs.open_soffit: sloped undersides of a model with an open edge (see the module's text)."""
    findings = []
    by_model = defaultdict(list)
    for face in faces:
        by_model[face.model].append(face)
    for model, members in sorted(by_model.items()):
        if not (model.startswith('building:') or model.startswith('thing:')):
            continue
        open_runs = []
        for face in members:
            if not -0.97 < face.normal[2] < -0.2:
                continue
            others = [other for other in members if other is not face]
            for index, a in enumerate(face.points):
                b = face.points[(index + 1) % len(face.points)]
                length = math.dist(a, b)
                if length < OPEN_SOFFIT_LENGTH:
                    continue
                steps = max(2, int(length / OPEN_SOFFIT_STEP))
                run = 0.0
                worst = (0.0, None)
                for step in range(1, steps):
                    t = step / steps
                    point = tuple(a[axis] + (b[axis] - a[axis]) * t for axis in range(3))
                    if any(_on_face(other, point) for other in others):
                        run = 0.0
                        continue
                    run += length / steps
                    if run > worst[0]:
                        worst = (run, point)
                if worst[0] >= OPEN_SOFFIT_LENGTH:
                    open_runs.append((worst[0], worst[1], face.texture))
        if open_runs:
            total = sum(run for run, _, _ in open_runs)
            first = max(open_runs)
            findings.append({'rule': 'roofs.open_soffit', 'severity': 'error', 'model': model, 'other': '',
                             'textures': sorted({texture for _, _, texture in open_runs}), 'area': round(total),
                             'at': [round(c) for c in first[1]],
                             'text': '%s: %d sloped undersides with an open edge (%d units in all; the longest %d at '
                                     '%s): an overhang open from below' % (model, len(open_runs), total, first[0],
                                                                           [round(c) for c in first[1]])})
    return findings


# ---- the maps ----

ON_LAND = 2.0          # a face this near the land flickers with it
ON_LAND_AREA = 512.0   # ... over at least this much of it (square units; sampled every ON_LAND_STEP)
ON_LAND_STEP = 8.0
# D-176 (2026-11-25): land this steep (rise over run, central difference over ON_LAND_SLOPE_REACH each way) crosses a
# level face in a seam, not a flicker: the band where the two are within ON_LAND of each other is under a pixel wide
# (the cave crests on X1, X2, X5, X7 at 0.44-1.17, X1's culvert and shaft head, X7's XD-05 gate)
ON_LAND_STEEP = 0.35
ON_LAND_SLOPE_REACH = 4.0
WATER_WORDS = ('wtr', 'water', 'lava', 'swmp')


def on_land_findings(faces: list[Face], terrain: Terrain) -> list[dict]:
    """Upward faces lying on the land (faces.on_land)."""
    findings = []
    for face in faces:
        if face.normal[2] < 0.999 or any(word in face.texture for word in WATER_WORDS):
            continue      # a water face lies on the land the studio levels to its surface (a fall's pool): by design
        xs = [p[0] for p in face.points]
        ys = [p[1] for p in face.points]
        z = sum(p[2] for p in face.points) / len(face.points)
        flat = [(p[0], p[1]) for p in face.points]
        hits = []
        x = min(xs) + ON_LAND_STEP / 2
        while x < max(xs):
            y = min(ys) + ON_LAND_STEP / 2
            while y < max(ys):
                # the plane's own height at the point: a sloping deck's mean height lies on the land somewhere along
                # it while the deck stands well over it there (X3's causeway, D3's Wrath Bridge; 2026-11-25)
                if point_in(flat, x, y) and abs(terrain.height(x, y) + (face.normal[0] * x + face.normal[1] * y
                                                                        + face.d) / face.normal[2]) <= ON_LAND \
                        and land_slope(terrain, x, y) < ON_LAND_STEEP:
                    hits.append((x, y))
                y += ON_LAND_STEP
            x += ON_LAND_STEP
        area = len(hits) * ON_LAND_STEP * ON_LAND_STEP
        if area < ON_LAND_AREA:
            continue
        at = [round(sum(h[0] for h in hits) / len(hits)), round(sum(h[1] for h in hits) / len(hits)), round(z)]
        findings.append({'rule': 'faces.on_land', 'severity': 'error', 'model': face.model, 'other': 'terrain',
                         'textures': [face.texture], 'area': round(area), 'at': at,
                         'text': '%s (%s) lies on the land over %d sq units at %s: it flickers with the ground' % (
                             face.model, face.texture, area, at)})
    return findings


def land_slope(terrain, x, y) -> float:
    """The land's slope at a point (rise over run) as the game draws it, by central differences (D-176)."""
    r = ON_LAND_SLOPE_REACH
    dx = (terrain.height(x + r, y) - terrain.height(x - r, y)) / (2 * r)
    dy = (terrain.height(x, y + r) - terrain.height(x, y - r)) / (2 * r)
    return math.hypot(dx, dy)


def point_in(poly, x, y) -> bool:
    inside = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            inside = not inside
    return inside


def project_of(stem: str) -> Path | None:
    key = stem.replace('xeen_', '')
    path = ROOT / 'devdocs' / 'xeen' / 'briefs' / key / 'L4'
    if path.exists():
        return path
    return None


SHELL_KINDS = ('cave_mouth', 'hatch')


def shell_ids(project: Path) -> set[str]:
    """The sketch's rock shells (cave mouths, hatches): one surface each, where faces.flipped is judged (a building's
    or a bridge's blocks meet other solids along shared edges, and their hidden butt faces run either way)."""
    path = project / 'sketch.yml'
    data = yaml.safe_load(path.read_text()) if path.exists() else {}
    return {entry.get('id') for entry in (data or {}).get('structures') or []
            if isinstance(entry, dict) and entry.get('kind') in SHELL_KINDS}


def flipped_findings(data: dict, shells: set[str], shows=frozenset()) -> list[dict]:
    """Shell faces wound against their neighbours (faces.flipped): the bake lights them from behind, black."""
    findings = []
    for model in data.get('bmodels') or []:
        if model['name'] not in shells:
            continue
        vertices = model['vertices']
        key = [tuple(round(float(c)) for c in v) for v in vertices]
        edges = defaultdict(list)
        drawn = [face for face in model['faces'] if not face['attributes'] & PORTAL
                 and (not face['attributes'] & INVISIBLE or (face.get('cog_number') or 0) in shows)]
        if shows and not any((face.get('cog_number') or 0) in shows for face in drawn):
            continue
        for number, face in enumerate(drawn):
            ring = [key[i] for i in face['vertices']]
            for a, b in zip(ring, ring[1:] + ring[:1]):
                if a != b:
                    edges[frozenset((a, b))].append((number, (a, b)))
        # one surface: the pairs of one texture (a gable's top edge meets the roof's underside, another solid's
        # surface, along the same line; X3's Camp Shrine)
        pairs = [(l[0], l[1]) for l in edges.values() if len(l) == 2 and l[0][0] != l[1][0]
                 and drawn[l[0][0]]['texture'].lower() == drawn[l[1][0]]['texture'].lower()]
        flip = set()
        for _ in range(32):
            good, bad = defaultdict(int), defaultdict(int)
            for (f1, d1), (f2, d2) in pairs:
                same = (d1 == d2) != ((f1 in flip) != (f2 in flip))
                for f in (f1, f2):
                    (bad if same else good)[f] += 1
            more = {f for f in bad if bad[f] > good[f]}
            if not more:
                break
            flip ^= more
        if not flip or len(flip) * 2 > len(drawn):
            continue      # the minority is the flipped side
        for number in sorted(flip):
            face = drawn[number]
            points = [vertices[i] for i in face['vertices']]
            at = [round(sum(float(p[axis]) for p in points) / len(points)) for axis in range(3)]
            findings.append({'rule': 'faces.flipped', 'severity': 'error', 'model': model['name'], 'other': '',
                             'textures': [face['texture'].lower()], 'at': at,
                             'text': '%s (%s) is wound against its neighbours at %s: the bake lights it from '
                                     'behind (black)' % (model['name'], face['texture'].lower(), at)})
    return findings


_SEE_THROUGH = {}


def see_through(assets: Path) -> frozenset:
    """The cut-out textures (check_cutout_backing.py's: `kind: cutout` rows and mostly transparent pictures)."""
    key = str(assets)
    if key not in _SEE_THROUGH:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from check_cutout_backing import cutouts
        _SEE_THROUGH[key] = frozenset(cutouts(str(assets)))
    return _SEE_THROUGH[key]


RIM_GAP = 32.0         # a hatch's shell edge this far over the land is an overhang (F79, D4 p3)


def hatch_ids(project: Path) -> set[str]:
    path = project / 'sketch.yml'
    data = yaml.safe_load(path.read_text()) if path.exists() else {}
    return {entry.get('id') for entry in (data or {}).get('structures') or []
            if isinstance(entry, dict) and entry.get('kind') == 'hatch'}


def rim_findings(faces: list[Face], hatches: set[str], terrain: Terrain) -> list[dict]:
    """`shell.rim_gap` (F79, 2026-11-27, D4 p3 "textures are missing"): a hatch's shell (a pit's frame, a wedge's
    mound) is an open surface whose rim lies on the land; an open edge more than RIM_GAP over the land is an overhang
    whose underside shows dark (Lakeside guild's back stair: a 384 wedge hanging 131 over the street)."""
    findings = []
    by_model = defaultdict(list)
    for face in faces:
        if face.model.split('#')[0] in hatches:
            by_model[face.model].append(face)
    saved = globals()['OVER_LAND']
    globals()['OVER_LAND'] = RIM_GAP
    try:
        for model, members in sorted(by_model.items()):
            edges = open_edges(members, terrain)
            if not edges:
                continue
            worst = max(edges, key=lambda e: max(e[0][2] - terrain.height(e[0][0], e[0][1]),
                                                  e[1][2] - terrain.height(e[1][0], e[1][1])))
            over = max(worst[0][2] - terrain.height(worst[0][0], worst[0][1]),
                       worst[1][2] - terrain.height(worst[1][0], worst[1][1]))
            findings.append({'rule': 'shell.rim_gap', 'severity': 'error', 'model': model, 'other': '',
                             'textures': sorted({face.texture for face in members}), 'area': round(over),
                             'at': [round(c) for c in worst[0]],
                             'text': '%s: a hatch whose shell edge stands %d over the land (%d open edges): an '
                                     'overhang with its underside showing' % (model, over, len(edges))})
    finally:
        globals()['OVER_LAND'] = saved
    return findings


# ---- later states: faces an event shows, land an event opens to the sky (F88, 2026-11-30) ----

EVENT_BLOCK = re.compile(r'^(?:-- (\S+)\n)?RegisterEvent\((\d+)', re.M)
BRANCH = re.compile(r'^\s*(?:if|elseif|else|end|return)\b.*$', re.M)
FACET_BIT = re.compile(r'evt\.SetFacetBit\((\d+), FacetBits\.Invisible, ([01])\)')
SHADE_STEP = 64.0      # the land is sampled this far apart under a roof an event hides
SHADE_ROOF = 64.0      # a face this far over the land is a roof over it
SHADE_AREA = 16384.0   # open land of this area (square units) that lay under a roof at load keeps its black shade


def staged_states(lua: Path) -> list[tuple]:
    """(event number, its name, cogs it hides, cogs it shows) for every event of a generated map script that changes
    faces' Invisible bit. A cog an event both shows and hides (a toggle) counts as shown."""
    if not lua.exists():
        return []
    text = lua.read_text(encoding='utf-8', errors='replace')
    marks = [(m.start(), int(m.group(2)), m.group(1) or '') for m in EVENT_BLOCK.finditer(text)]
    states = []
    for k, (start, number, name) in enumerate(marks):
        block = text[start:marks[k + 1][0] if k + 1 < len(marks) else len(text)]
        # each branch of the handler is a state of its own (an if/else swap shows one set and hides the other in
        # one branch and the reverse in the other: taken together both sets would be drawn at once)
        seen = set()
        for branch in BRANCH.split(block):
            bits = defaultdict(set)
            for cog, value in FACET_BIT.findall(branch):
                bits[int(value)].add(int(cog))
            state = (frozenset(bits[1] - bits[0]), frozenset(bits[0]))
            if bits and state not in seen:
                seen.add(state)
                states.append((number, name) + state)
    return states


class Cover:
    """The faces that stand over a point of the land (roofs, floors, decks, sloping tops), by 512 cells."""

    def __init__(self, faces):
        self.cells = defaultdict(list)
        for face in faces:
            if abs(face.normal[2]) < 0.3:
                continue
            xs = [p[0] for p in face.points]
            ys = [p[1] for p in face.points]
            flat = [(p[0], p[1]) for p in face.points]
            for cx in range(int(math.floor(min(xs) / 512.0)), int(math.floor(max(xs) / 512.0)) + 1):
                for cy in range(int(math.floor(min(ys) / 512.0)), int(math.floor(max(ys) / 512.0)) + 1):
                    self.cells[(cx, cy)].append((face, flat, min(xs), max(xs), min(ys), max(ys)))

    def over(self, x, y, z):
        """A face over the point, more than `z` high there."""
        for face, flat, x0, x1, y0, y1 in self.cells.get((int(math.floor(x / 512.0)), int(math.floor(y / 512.0))), ()):
            if x0 <= x <= x1 and y0 <= y <= y1 and point_in(flat, x, y) \
                    and -(face.normal[0] * x + face.normal[1] * y + face.d) / face.normal[2] > z:
                return face
        return None


def shade_findings(load_faces, state_faces, hides, terrain, label) -> list[dict]:
    """`staged.shade`: see the module's docstring."""
    hidden = [face for face in load_faces if face.cog in hides and abs(face.normal[2]) >= 0.3]
    if not hidden:
        return []
    after = Cover(state_faces)
    open_samples = defaultdict(set)
    for face in hidden:
        xs = [p[0] for p in face.points]
        ys = [p[1] for p in face.points]
        flat = [(p[0], p[1]) for p in face.points]
        i = int(math.ceil(min(xs) / SHADE_STEP))
        while i * SHADE_STEP <= max(xs):
            j = int(math.ceil(min(ys) / SHADE_STEP))
            while j * SHADE_STEP <= max(ys):
                x, y = i * SHADE_STEP, j * SHADE_STEP
                land = terrain.height(x, y)
                if point_in(flat, x, y) and -(face.normal[0] * x + face.normal[1] * y + face.d) / face.normal[2] \
                        > land + SHADE_ROOF and after.over(x, y, land + 1.0) is None:
                    open_samples[face.model.split('#')[0]].add((i, j))
                j += 1
            i += 1
    findings = []
    for model, samples in sorted(open_samples.items()):
        inner = [(i, j) for i, j in samples
                 if all(n in samples for n in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)))]
        area = len(inner) * SHADE_STEP * SHADE_STEP
        if area < SHADE_AREA:
            continue
        at = [round(sum(i for i, _ in inner) / len(inner) * SHADE_STEP),
              round(sum(j for _, j in inner) / len(inner) * SHADE_STEP)]
        at.append(round(terrain.height(at[0], at[1])))
        findings.append({'rule': 'staged.shade', 'severity': 'error', 'model': model, 'other': 'terrain',
                         'textures': [], 'area': round(area), 'at': at,
                         'text': '%s is hidden %s and leaves %d sq units of land round %s open to the sky that lay '
                                 'under its roof at load: the land keeps the baked black shade of the roof; cover it '
                                 'in that state (a floor shown with what replaces it)' % (model, label, area, at)})
    return findings


def baked_hidden_cogs(path: Path, assets: Path) -> frozenset:
    """The cogs whose land-shade state the map's lighting bake wrote (the `land_shade_groups` of its recipe, D-241): the
    recipe beside a built map, else the installed one."""
    recipe = path.with_suffix('.bake.json')
    if not recipe.exists():
        recipe = assets / 'worlds' / 'xeen' / 'maps' / (path.stem + '.bake.json')
    if not recipe.exists():
        return frozenset()
    return frozenset(cog for group in json.loads(recipe.read_text()).get('land_shade_groups', []) for cog in group)


def check_map(path: Path, assets: Path, cache: Path) -> list[dict]:
    data = export_map(path, assets, cache)
    faces = faces_of(data)
    terrain = Terrain(data) if 'bmodels' in data else None
    findings = coplanar_findings(faces, terrain, see_through(assets) if terrain is None else frozenset())
    if terrain is not None:
        findings += on_land_findings(faces, terrain)
        findings += soffit_findings(faces)
    project = project_of(path.stem)
    ruins, shells, hatches = set(), set(), set()
    if project is not None:
        ruins = ruin_ids(project)
        if ruins and terrain is not None:
            findings += shell_findings(faces, ruins, terrain)
        if terrain is not None:
            shells, hatches = shell_ids(project), hatch_ids(project)
            findings += flipped_findings(data, shells)
            findings += rim_findings(faces, hatches, terrain)
    if terrain is not None:
        # the later states: the script beside a built map, else the installed one
        lua = path.with_suffix('.lua')
        if not lua.exists():
            lua = assets / 'worlds' / 'xeen' / 'events' / 'maps' / (path.stem + '.lua')
        unshaded = baked_hidden_cogs(path, assets)
        for number, name, hides, shows in staged_states(lua):
            label = 'after event %d%s' % (number, ' (%s)' % name if name else '')
            state = faces_of(data, hides, shows)
            later = shade_findings(faces, state, hides - unshaded, terrain, label)
            shown = {face.model for face in state if face.cog in shows}
            if shown:
                extra = coplanar_findings(state, terrain, frozenset()) + on_land_findings(state, terrain)
                if ruins:
                    extra += shell_findings(state, ruins, terrain)
                extra += flipped_findings(data, shells, shows) + rim_findings(state, hatches, terrain)
                for finding in extra:
                    if finding['model'] in shown or finding.get('other') in shown:
                        finding['text'] += ' (%s)' % label
                        later.append(finding)
            for finding in later:
                finding['state'] = number
            findings += later
    for finding in findings:
        finding['map'] = path.stem
    return findings


def kept(finding: dict, exceptions: list[dict], used: defaultdict | None = None) -> str | None:
    """A kept line names the finding's model (outdoors: a BModel), or, indoors, where a face numbering cannot last a
    rebuild, its `at` (the middle of the finding's first face, within 2), `textures` (both, in order) and `areas` (the
    overlap of each finding it keeps, within 1 %; each area keeps one finding). `at` is a whole face's middle, so
    without the areas a line on a big wall or floor would also keep any new pair on that face with the same textures
    (review 2026-11-27, agent xeen-fb7-review); a line with no `areas` keeps nothing."""
    for index, entry in enumerate(exceptions):
        if entry.get('map') != finding['map'] or entry.get('rule') != finding['rule']:
            continue
        if 'at' in entry:
            if (all(abs(a - b) <= 2 for a, b in zip(entry['at'], finding['at']))
                    and list(entry.get('textures') or finding['textures']) == list(finding['textures'])):
                for slot, area in enumerate(entry.get('areas') or []):
                    if abs(area - finding['area']) > max(2.0, 0.01 * area):
                        continue
                    if used is not None:
                        if used[(index, slot)]:
                            continue
                        used[(index, slot)] = 1
                    return entry.get('reason', '')
        elif entry.get('model') in (finding['model'], finding['model'].split('#')[0]):
            return entry.get('reason', '')
    return None


def self_test() -> int:
    """The plane test on faces of a built map: X5's palisade rail, whose two sides 8 apart at x -17,600 the constants'
    comparison took for one plane (2026-11-24), and a sign laid on a board (one plane)."""
    def face(index, points, normal):
        return Face(index, 'test', 't', [tuple(float(c) for c in p) for p in points], unit(normal), 0)
    near = face(0, [(-17640, 15404, 1161), (-17471, 15419, 1164), (-17471, 15419, 1172), (-17640, 15404, 1169)],
                (5794, -65279, 0))
    far = face(1, [(-17471, 15427, 1164), (-17641, 15412, 1161), (-17641, 15412, 1169), (-17471, 15427, 1172)],
               (-5760, 65282, 0))
    board = face(2, [(20000, 20000, 0), (20100, 20000, 0), (20100, 20000, 100), (20000, 20000, 100)], (0, -1, 0))
    sign = face(3, [(20020, 20000, 20), (20080, 20000, 20), (20080, 20000, 80), (20020, 20000, 80)], (0, -1, 0))
    failures = []

    class Ramp:
        """Land rising `slope` along x through height 100 at x 0."""
        def __init__(self, slope):
            self.slope = slope

        def height(self, x, y):
            return 100.0 + self.slope * x
    level = face(4, [(-200, -100, 100), (200, -100, 100), (200, 100, 100), (-200, 100, 100)], (0, 0, 1))
    if on_land_findings([level], Ramp(0.44)):
        failures.append('a level face crossed by land at slope 0.44 counted as lying on it (D-176: a seam)')
    if not on_land_findings([level], Ramp(0.125)):
        failures.append('a level face on land at slope 0.125 not counted (a 32-wide band of 200)')
    if list(plane_pairs([near, far])):
        failures.append("a rail's two sides 8 apart are one plane")
    if len(list(plane_pairs([board, sign]))) != 1:
        failures.append('a sign on its board is not one plane')
    for failure in failures:
        print('self-test:', failure)
    print('self-test: %s' % ('FAIL' if failures else 'ok'))
    return 1 if failures else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('--self-test', action='store_true', help='the plane test on known faces, then exit')
    parser.add_argument('--assets', default=str(ROOT / 'assets_dev'))
    parser.add_argument('--maps', help='comma-separated stems (xeen_x1,xeen_dd02); default every Xeen map')
    parser.add_argument('--file', help='a built .odm/.blv (with --maps naming its stem for the project)')
    parser.add_argument('--cache', default=str(ROOT / 'output' / 'xeen_fb' / 'faces_cache'))
    parser.add_argument('--json')
    parser.add_argument('--check', action='store_true', help='exit 1 on an error not kept in check_faces.yml')
    parser.add_argument('--quiet', action='store_true', help='per-map counts only')
    parser.add_argument('--indoor', action='store_true', help='every installed Xeen BLV (no outdoor maps)')
    parser.add_argument('--counts', help='a per-map ceiling of open findings (check_faces_indoor.yml): with --check, '
                                         'exit 1 only where a map has more than its ceiling (a map not listed: 0)')
    parser.add_argument('--write-counts', action='store_true', help='write the open findings per map to --counts')
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    assets = Path(args.assets)
    cache = Path(args.cache)
    maps_dir = assets / 'worlds' / 'xeen' / 'maps'
    if args.file:
        paths = [Path(args.file)]
    elif args.maps:
        paths = []
        for stem in args.maps.split(','):
            for suffix in ('.odm', '.blv'):
                if (maps_dir / (stem + suffix)).exists():
                    paths.append(maps_dir / (stem + suffix))
    elif args.indoor:
        paths = sorted(maps_dir.glob('xeen_*.blv'))
    else:
        paths = sorted(list(maps_dir.glob('xeen_*.odm')) + list(maps_dir.glob('xeen_*.blv')))
    ceilings = {}
    if args.counts and Path(args.counts).exists() and not args.write_counts:
        ceilings = (yaml.safe_load(Path(args.counts).read_text()) or {}).get('maps', {}) or {}
    open_per_map = {}
    over = 0
    exceptions_path = Path(__file__).with_name('check_faces.yml')
    exceptions = (yaml.safe_load(exceptions_path.read_text()) or {}).get('kept', []) if exceptions_path.exists() else []
    everything = []
    errors = 0
    used = defaultdict(int)
    for path in paths:
        findings = check_map(path, assets, cache)
        open_count = 0
        for finding in findings:
            reason = kept(finding, exceptions, used)
            finding['kept'] = reason
            if reason is None:
                open_count += 1
            if not args.quiet:
                print('%s %s %s: %s%s' % (finding['map'], 'kept' if reason is not None else finding['severity'],
                                          finding['rule'], finding['text'],
                                          (' (kept: %s)' % reason) if reason else ''))
        counts = defaultdict(int)
        for finding in findings:
            counts[finding['rule']] += 1
        print('%s: %s' % (path.stem, ', '.join('%s %d' % item for item in sorted(counts.items())) or 'clean'))
        errors += open_count
        open_per_map[path.stem] = open_count
        if args.counts and not args.write_counts and open_count > ceilings.get(path.stem, 0):
            over += 1
            print('%s: %d open findings, more than its ceiling %d in %s' % (
                path.stem, open_count, ceilings.get(path.stem, 0), args.counts))
        everything += findings
    if args.check:
        # D-213: the studio no longer builds a block's faces that others of their plane wholly cover, so a rebuilt
        # BLV loses most of its kept findings. A note, not a failure: the lane that rebuilds the map deletes the
        # lines (or areas) that match nothing.
        checked = {path.stem for path in paths if path.suffix == '.blv'}
        for index, entry in enumerate(exceptions):
            if 'at' not in entry or entry.get('map') not in checked:
                continue
            areas = entry.get('areas') or []
            unused = [area for slot, area in enumerate(areas) if not used[(index, slot)]]
            if areas and not unused:
                continue
            print('note: %s kept line at %s (%s) matched nothing%s: delete it from %s' % (
                entry['map'], entry['at'], ', '.join(entry.get('textures') or []),
                '' if len(unused) == len(areas) else ' in areas %s' % unused, exceptions_path.name))
    if args.json:
        Path(args.json).write_text(json.dumps(everything, indent=1))
    if args.counts and args.write_counts:
        old = Path(args.counts).read_text().split('\nmaps:')[0] + '\n' if Path(args.counts).exists() else ''
        Path(args.counts).write_text(old + yaml.safe_dump({'maps': {k: v for k, v in sorted(open_per_map.items())
                                                                     if v}}, sort_keys=True))
    if args.counts and not args.write_counts:
        print('%d map(s) over their ceiling in %s' % (over, args.counts))
        return 1 if args.check and over else 0
    print('%d maps, %d findings, %d not kept' % (len(paths), len(everything), errors))
    return 1 if args.check and errors else 0


if __name__ == '__main__':
    sys.exit(main())
