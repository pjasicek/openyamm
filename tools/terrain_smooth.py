#!/usr/bin/env python3
"""Remove spikes from outdoor (ODM) terrain and smooth it, offline. docs/TERRAIN_SMOOTHING.md

  tools/terrain_smooth.py report [--world mm7] [--map out14]             before/after numbers, nothing written
  tools/terrain_smooth.py build --output DIR [--world mm7] [--map out14] DIR/worlds/<world>/maps/<map>.odm, .scene.yml,
                                                                         .oldheights, and the overlays it moves
  tools/terrain_smooth.py check --output DIR [...]                       what a build must hold (exit status 1 if not)

It always starts from the original heights: a map smoothed before has them in <map>.oldheights, and its moved
placements keep their original height as layout_z, so a build can be repeated. Only the height bytes of the ODM change:
the triangle count, load time and file size stay the same.
- Spikes and pits: an area opening finds peaks (and holes) under AREA vertices across that stand SPIKE steps or more
  out of the land; the surface closes over them. Long ridges and broad hilltops are not touched by it, nor are
  columns with a level top (flat_tops).
- Jagged ground: a thin-plate fairing moves each vertex by at most LIMIT steps (CLIFF_LIMIT inside cliffs; more
  only beside a removed spike or pit), never outside the height range of its neighbours; flat tops stay flat.
Fixed: water and shore, ground that BModel faces touch, the map's edge, places that scripts, town portals, coaches and
ships use, and the areas of tools/terrain_smooth_keep.yml.
Held (settle): a triangle keeps its walkable/too-steep class away from removed spikes and pits; no two walkable areas
join and none is cut in two (a ridge is often the wall round an area); no vertex ends up sharper than the original
ground round it was.

The lighting must be baked again for the new file (the game refuses a bake of other geometry):
tools/lighting/bake_outdoor.py --assets. Look at a build without installing it: tools/run_game.sh --isolated NAME
--world mm7 --map out14.odm --extra-mount DIR (with its .lighting beside the .odm). It never writes into assets_dev.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import re
import struct
import sys

import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import terrain_materials  # noqa: E402

UNIT = 32          # world units per height step
CELL = 512         # world units per cell; a triangle spanning more height than this cannot be walked
STEEP = CELL // UNIT
AREA = 5           # a peak with fewer vertices than this at its level is a spike ...
SPIKE = 6          # ... when it stands at least this many steps out
NEEDLE = 20        # a vertex this many steps over all but one of its neighbours is one too
LIMIT, CLIFF_LIMIT = 3, 6
PULL = 0.08        # weight of the original height against smoothness
REGION = 24        # walkable areas of this many triangles or more are kept apart and whole
SHARP = 3          # a vertex may stand out this many steps where the original ground was flatter
# The arguments of the script calls that hold a position: the first of each x, y, z (PlaySound's moves nothing).
POSITIONS = {"MoveToMap": [0], "SummonMonsters": [3], "SummonItem": [1], "SummonObject": [1], "SummonRandomItem": [1],
             "CastSpell": [3, 6], "PlaySound": []}
CALL = re.compile(r"\b(\w+)\(([^()]*)\)")
GROUNDED = 96      # a placement at most this far above the terrain stands on it
STACKED = 400      # ... and one at most this far above such a placement stands on that
LEFT_ALONE = {"elemw", "out15", "elemf"}   # rough on purpose: noise (Plane of Water), terraces (Plane of Fire)
OLD_HEIGHTS = b"OYOH\x01\0\0\0"             # <map>.oldheights: this, the side (u32), the heights (side * side bytes)
AROUND = np.ones((3, 3), int)
KEEP = Path(__file__).with_name("terrain_smooth_keep.yml")


def read_odm(path):
    data = path.read_bytes()
    tag = data[0x40:0x50].split(b"\0")[0]
    old = tag in (b"MM6 Outdoor v1.11", b"MM6 Outdoor v7.0", b"MM6 Outdoor v7.00", b"MM6 Outdoor v1.1")
    version = 6 if tag.startswith(b"MM6 Outdoor v1") else 7 if old else 8
    side = struct.unpack_from("<H", data, 0x50)[0] if tag.startswith(b"OpenYAMM ODM v2") else 128
    offset = 0xB4 if version == 8 else 0xB0
    count = side * side
    heights = np.frombuffer(data, np.uint8, count, offset).reshape(side, side).astype(int)
    before = path.with_suffix(".oldheights")
    if before.is_file():
        old = before.read_bytes()
        if old[:12] != OLD_HEIGHTS + struct.pack("<I", side) or len(old) != 12 + count:
            raise ValueError(f"{before}: not the old heights of a {side} x {side} map")
        heights = np.frombuffer(old, np.uint8, count, 12).reshape(side, side).astype(int)
    at = offset + 3 * count
    if version > 6:
        at += 4 + count * 12 + struct.unpack_from("<i", data, at)[0] * 12
    models = struct.unpack_from("<i", data, at)[0]
    header = at + 4
    at = header + models * 0xBC
    faces = []
    for model in range(models):
        vertex_count, _, face_count, _, _, _, nodes = struct.unpack_from("<7i", data, header + model * 0xBC + 0x44)
        vertices = np.frombuffer(data, "<i4", vertex_count * 3, at).reshape(-1, 3).astype(float)
        at += vertex_count * 12
        records = np.frombuffer(data, np.uint8, face_count * 0x134, at).reshape(face_count, 0x134)
        indices = records[:, 0x20:0x48].copy().view("<u2").reshape(face_count, 20)
        faces += [vertices[indices[k, :n]] for k, n in enumerate(records[:, 0x12E])
                  if 3 <= n <= 20 and indices[k, :n].max() < vertex_count]
        at += face_count * (0x134 + 2 + 10) + nodes * 8
    return data, offset, heights, faces


def grid(x, y, side):
    return np.asarray(x) / CELL + side / 2, side / 2 - np.asarray(y) / CELL


def height_at(heights, gx, gy):
    """The native triangles, in the units of heights."""
    side = heights.shape[0]
    gx, gy = np.clip(gx, 0, side - 1.001), np.clip(gy, 0, side - 1.001)
    i, j = gx.astype(int), gy.astype(int)
    u, v = gx - i, gy - j
    a, b, c, d = heights[j, i], heights[j, i + 1], heights[j + 1, i], heights[j + 1, i + 1]
    return np.where(u >= v, a + (b - a) * u + (d - b) * v, a + (d - c) * u + (c - a) * v)


def corners(cells):
    out = np.zeros((cells.shape[0] + 1, cells.shape[1] + 1), bool)
    for part in (out[:-1, :-1], out[1:, :-1], out[:-1, 1:], out[1:, 1:]):
        part |= cells
    return out


def grow(mask):
    return ndimage.binary_dilation(mask, AROUND)


def steep(h):
    """Whether each of a cell's two triangles is too steep to walk (outdoorTerrainTriangleTooSteep)."""
    a, b, c, d = h[:-1, :-1], h[:-1, 1:], h[1:, :-1], h[1:, 1:]
    return np.stack([np.maximum(np.maximum(a, e), d) - np.minimum(np.minimum(a, e), d) > STEEP for e in (b, c)])


def area_opening(h):
    out = np.full_like(h, h.min())
    for level in np.unique(h)[1:]:
        labels, _ = ndimage.label(h >= level, AROUND)
        keep = np.bincount(labels.ravel()) >= AREA
        keep[0] = False
        out[keep[labels]] = level
    return out


def without_needles(h):
    """The heights with each vertex that stands NEEDLE steps over at least seven of its eight neighbours lowered to the
    highest of those. The opening takes one that touches high ground only at a corner for a part of it. Twice, for a
    pair of them; not until nothing is left, which would eat a wall one vertex wide from its end."""
    for _ in range(2):
        near = np.stack([np.roll(h, (dy, dx), (0, 1)) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx])
        lower = near <= h - NEEDLE
        h = np.where(lower.sum(0) >= 7, np.where(lower, near, 0).max(0), h)
    return h


def flat_tops(h, spike):
    """Vertices of a spike's level top: three or four of a cell's corners at one height. Somebody shaped those (the
    buttes of mm8/out08); a fault is a single vertex or an uneven clump."""
    parts = [(slice(0, -1), slice(0, -1)), (slice(0, -1), slice(1, None)),
             (slice(1, None), slice(0, -1)), (slice(1, None), slice(1, None))]
    top = np.max([h[p] for p in parts], axis=0)
    level = np.sum([(h[p] == top) & spike[p] for p in parts], axis=0) >= 3
    out = np.zeros(h.shape, bool)
    for p in parts:
        out[p] |= level & (h[p] == top)
    return out


def model_cells(faces, heights):
    side = heights.shape[0]
    points = []
    for face in faces:
        steps = int(np.clip(np.ptp(face, axis=0).max() // 120, 1, 60))
        u, v = np.meshgrid(np.arange(steps + 1) / steps, np.arange(steps + 1) / steps)
        inside = u + v <= 1.0001
        u, v = u[inside][:, None], v[inside][:, None]
        points += [face[0] + u * (face[k] - face[0]) + v * (face[k + 1] - face[0]) for k in range(1, len(face) - 1)]
    cells = np.zeros((side - 1, side - 1), bool)
    if points:
        p = np.concatenate(points)
        gx, gy = grid(p[:, 0], p[:, 1], side)
        on = (gx >= 0) & (gx < side - 1) & (gy >= 0) & (gy < side - 1)
        on &= np.abs(p[:, 2] - height_at(heights * float(UNIT), gx, gy)) <= 160
        cells[gy[on].astype(int), gx[on].astype(int)] = True
    return cells


NUMBER = re.compile(r"(?<![\w.])-?\d+(?:\.\d+)?(?![\w.])")


def script_points(code):
    """The points of a script line, (x, y, z, arrival): the position arguments of the calls of POSITIONS, and every
    three numbers in a row of what else there is, for tables and other calls."""
    points = []

    def known(call):
        name, given = call.group(1), [argument.strip() for argument in call.group(2).split(",")]
        if name not in POSITIONS:
            return call.group(0)
        for first in POSITIONS[name]:
            at = given[first:first + 3]
            if len(at) == 3 and all(NUMBER.fullmatch(value) for value in at):
                points.append((*map(float, at), name == "MoveToMap"))
        return ";"

    rest = [float(n) for n in NUMBER.findall(CALL.sub(known, code))]
    return points + [(*at, False) for at in zip(rest, rest[1:], rest[2:])]


def scripted_places():
    """{map stem: [(x, y, z, arrival), ...]}: points in scripts (their own map's, or the map a line names), town
    portals, transport routes and dimension doors. One counts when it lies near the ground (scripted_cells)."""
    places = {}
    stems = {path.stem for world in ("mm6", "mm7", "mm8")
             for path in (ROOT / "assets_dev/worlds" / world / "maps").glob("*.odm")}
    scripts = [p for base in ("assets_dev/worlds", "assets_dev/engine", "mods") for p in (ROOT / base).rglob("*.lua")]
    for script in scripts:
        if "_legacy" in script.parts:
            continue
        name = script.stem
        own = name if name in stems else next((s for s in stems if name.startswith(s + "_")), None)
        for line in script.read_text(errors="replace").splitlines():
            code = line.split(" -- ")[0]
            target = re.search(r'"(\w+)\.(?:odm|blv)"', code, re.IGNORECASE)
            stem = target.group(1).lower() if target else own
            if stem in stems:
                places.setdefault(stem, []).extend(script_points(code))
    tables = ROOT / "assets_dev/engine/data_tables"
    rows = lambda name: [r.split("\t") for r in (tables / name).read_text(errors="replace").splitlines()]  # noqa: E731
    files = {r[0]: r[2].lower().rsplit(".", 1)[0] for r in rows("map_stats.txt") if r[0].isdigit() and len(r) > 2}
    for row in rows("town_portal_switch.txt"):
        if row[0].isdigit():
            places.setdefault(files.get(row[1]), []).append((*(float(v) for v in row[2:5]), True))
    for row in rows("transport_locations.txt"):
        if row[0].isdigit():
            places.setdefault(row[1].lower().rsplit(".", 1)[0], []).append((*(float(v) for v in row[10:13]), True))
    for door in yaml.safe_load((tables / "dimension_doors.yml").read_text())["doors"]:
        for landing in door["landings"]:
            if "at" in landing:
                places.setdefault(landing["map"].rsplit(".", 1)[0], []).append((*landing["at"], True))
    return places


def scripted_cells(places, h):
    side = h.shape[0]
    cells = np.zeros((side - 1, side - 1), bool)
    p = np.array([q for q in places if abs(q[0]) >= 1 and abs(q[1]) >= 1 and max(abs(q[0]), abs(q[1])) >= 200],
                 float).reshape(-1, 4)
    gx, gy = grid(p[:, 0], p[:, 1], side)
    on = (gx >= 0) & (gx < side - 1) & (gy >= 0) & (gy < side - 1)
    on &= np.abs(p[:, 2] - height_at(h * float(UNIT), gx, gy)) <= 640     # an arrival at z 0 is not on the hill above
    on |= (np.abs(p[:, 2]) <= 1) & (gx >= 0) & (gx < side - 1) & (gy >= 0) & (gy < side - 1) & (p[:, 3] == 1)
    cells[gy[on].astype(int), gx[on].astype(int)] = True
    return cells


def kept_cells(stem, side):
    """The areas of terrain_smooth_keep.yml: rectangles of cells left as they are, each with its reason."""
    cells = np.zeros((side - 1, side - 1), bool)
    for area in (yaml.safe_load(KEEP.read_text()) or {}).get(stem, []):
        x0, y0, x1, y1 = area["cells"]
        cells[y0:y1 + 1, x0:x1 + 1] = True
    return cells


def areas(h, water):
    """The walkable area of each triangle (0: none), joined over shared edges as the party crosses them."""
    walkable = ~steep(h) & ~water
    n = water.shape[0]
    index = np.arange(2 * n * n).reshape(2, n, n)
    edges = [np.stack([one[both], two[both]]) for one, two, both in (
        (index[0], index[1], walkable[0] & walkable[1]),
        (index[0][:, :-1], index[1][:, 1:], walkable[0][:, :-1] & walkable[1][:, 1:]),
        (index[1][:-1], index[0][1:], walkable[1][:-1] & walkable[0][1:]))]
    edges = np.concatenate(edges, 1)
    _, labels = connected_components(coo_matrix((np.ones(edges.shape[1]), edges), shape=(2 * n * n,) * 2),
                                     directed=False)
    return np.where(walkable, labels.reshape(2, n, n) + 1, 0)


def area_changes(before, after):
    """Joins and cuts of areas of REGION triangles or more, as lists of sizes, from two areas() results."""
    size0, size1 = np.bincount(before.ravel()), np.bincount(after.ravel())
    both = (before > 0) & (after > 0)
    pairs = np.unique(np.stack([before[both], after[both]]), axis=1)
    old, new = pairs[:, size0[pairs[0]] >= REGION]
    joined = [size0[old[new == k]].tolist() for k in np.unique(new) if (new == k).sum() > 1]
    old, new = old[size1[new] >= REGION], new[size1[new] >= REGION]
    return joined, [size1[new[old == k]].tolist() for k in np.unique(old) if (old == k).sum() > 1]


def sharpness(h):
    """How many steps a vertex stands out of (or lies under) the line between opposite neighbours in all four
    directions: a slope, ridge or edge gives 0, a cone its height."""
    p = np.pad(h, 1, mode="edge").astype(float)
    mid = p[1:-1, 1:-1]
    bends = np.stack([mid - (p[1 + dy:p.shape[0] - 1 + dy, 1 + dx:p.shape[1] - 1 + dx]
                             + p[1 - dy:p.shape[0] - 1 - dy, 1 - dx:p.shape[1] - 1 - dx]) / 2
                      for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1))])
    return np.maximum(bends.min(0), 0), np.maximum((-bends).min(0), 0)


def allowed_sharpness(h0):
    """Where the ground was sharp it may stay so (within a height step), anywhere else a vertex may stand out by
    SHARP."""
    return [np.maximum(part + 1, SHARP) for part in sharpness(h0)]


def settle(h0, wanted, repair, pin, water):
    """The heights nearest to wanted that keep the rules: blocks of vertices first, halved where a block breaks the
    areas, then each refused vertex as far as it can go; then the vertices left standing out are eased."""
    before = areas(h0, water)
    was_steep, limit = steep(h0), allowed_sharpness(h0)

    def fits(h):
        joined, cut = area_changes(before, areas(h, water))
        return not joined and not cut

    goal, free = wanted.copy(), grow(repair)
    for _ in range(60):                                    # back towards the original where the slope class changed
        wrong = corners((steep(goal) != was_steep).any(0)) & ~free & (goal != h0)
        if not wrong.any():
            break
        goal = np.where(wrong, h0 + np.trunc((goal - h0) * 0.8).astype(int), goal)
    h, refused = h0.copy(), []

    def block(y0, y1, x0, x1):
        nonlocal h
        here = (slice(y0, y1), slice(x0, x1))
        if y0 == y1 or x0 == x1 or (h[here] == goal[here]).all():
            return
        trial = h.copy()
        trial[here] = goal[here]
        if fits(trial):
            h = trial
        elif y1 - y0 == 1 and x1 - x0 == 1:
            refused.append((y0, x0))
        else:
            y, x = (y0 + y1 + 1) // 2, (x0 + x1 + 1) // 2
            for a, b in ((y0, y), (y, y1)):
                for c, d in ((x0, x), (x, x1)):
                    block(a, b, c, d)

    def move(y, x, target):
        """The vertex as near to target as the areas allow."""
        nonlocal h
        good, bad = int(h[y, x]), int(target)
        trial = h.copy()
        trial[y, x] = bad
        if fits(trial):
            h = trial
            return
        while abs(bad - good) > 1:
            trial[y, x] = middle = (good + bad) // 2
            good, bad = (middle, bad) if fits(trial) else (good, middle)
        h = h.copy()
        h[y, x] = good

    block(0, h.shape[0], 0, h.shape[1])
    for _ in range(2):
        for y, x in sorted(refused, key=lambda at: -abs(int(h[at]) - int(goal[at]))):
            move(y, x, goal[y, x])

    for turn in range(24):                                 # nothing sharper than it was
        over = [part - most for part, most in zip(sharpness(h), limit)]
        worst = np.maximum(*over)
        sharp = np.argwhere((worst > 0) & (h != h0) | (worst > 0) & (ndimage.maximum_filter(h != h0, 3)))
        if not len(sharp):
            break
        for y, x in sorted(map(tuple, sharp), key=lambda at: -worst[at]):
            sign = -1 if over[0][y, x] > 0 else 1
            now = lambda: sharpness(h)[0 if sign < 0 else 1][y, x] - limit[0 if sign < 0 else 1][y, x]  # noqa: E731
            if now() <= 0:
                continue
            if not pin[y, x]:                              # the vertex itself first ...
                move(y, x, np.clip(h[y, x] + sign * int(np.ceil(now())), 0, 255))
            if now() <= 0:
                continue
            for dy in (-1, 0, 1):                          # ... then its neighbours back towards the original
                for dx in (-1, 0, 1):
                    at = y + dy, x + dx
                    if (dy or dx) and min(at) >= 0 and max(at) < h.shape[0] and h[at] != h0[at] \
                            and np.sign(h0[at] - h[at]) == -sign:
                        move(*at, h[at] + int(np.ceil((h0[at] - h[at]) / 2)) if sign < 0
                             else h[at] + int(np.floor((h0[at] - h[at]) / 2)))
            if turn >= 6 and now() > 0:                    # or the ground round it as it was
                reach = turn - 4
                here = slice(max(y - reach, 0), y + reach + 1), slice(max(x - reach, 0), x + reach + 1)
                trial = h.copy()
                trial[here] = h0[here]
                if fits(trial):
                    h = trial
    return h


def smooth(path, world, places):
    data, offset, h0, faces = read_odm(path)
    side = h0.shape[0]
    raw, tiles = terrain_materials.map_terrain(world, path.name)
    wet = np.array([bool(t) and "wtr" in terrain_materials.tile_name(t).lower() for t in tiles])
    water = wet[np.asarray(raw).reshape(side, side)][:-1, :-1]
    models = model_cells(faces, h0)
    pin = corners(water) | corners(models) | grow(corners(scripted_cells(places, h0))) | corners(
        kept_cells(path.stem, side))
    pin[[0, -1]] = pin[:, [0, -1]] = True

    above, below = h0 - area_opening(without_needles(h0)), -area_opening(-h0) - h0
    pin |= flat_tops(h0, above >= SPIKE) | flat_tops(-h0, below >= SPIKE)
    spike, pit = (above >= SPIKE) & ~pin, (below >= SPIKE) & ~pin
    repair = spike | pit
    base = (h0 - np.where(spike, above, 0) + np.where(pit, below, 0)).astype(float)
    limit = np.where(corners(~steep(h0).any(0)), LIMIT, CLIFF_LIMIT)
    limit = np.where(repair, np.maximum(limit, CLIFF_LIMIT), limit)
    highest, lowest = ndimage.maximum_filter(base, 3), ndimage.minimum_filter(base, 3)
    limit = np.where(grow(highest == lowest) & ~repair, 1, limit)
    limit[pin] = 0
    low, high = np.maximum(base - limit, lowest), np.minimum(base + limit, highest)
    pull = np.where(repair, 0.0, PULL)
    kernel = np.array([[0.25, 0.5, 0.25], [0.5, -3.0, 0.5], [0.25, 0.5, 0.25]])
    x, velocity = base.copy(), np.zeros_like(base)
    for _ in range(1500):                                  # projected gradient of |laplacian|^2 + pull |x - base|^2
        y = x + 0.9 * velocity
        bend = ndimage.convolve(ndimage.convolve(y, kernel, mode="nearest"), kernel, mode="nearest")
        moved = np.clip(y - (bend + pull * (y - base)) / 45.0, low, high)
        velocity, x = moved - x, moved
    h = settle(h0, np.clip(np.rint(x), 0, 255).astype(int), repair, pin, water)
    return data, offset, h0, h, {"pin": pin, "water": water, "models": models}


def peaks(h):
    around = AROUND.astype(bool).copy()
    around[1, 1] = False
    return (h - ndimage.maximum_filter(h, footprint=around, mode="nearest")) * UNIT


def crease(h, land):
    """Mean angle in degrees between the two triangles of a land cell."""
    a, b, c, d = (p * float(UNIT) for p in (h[:-1, :-1], h[:-1, 1:], h[1:, :-1], h[1:, 1:]))
    one = np.stack([a - b, d - b, np.full_like(a, CELL)], -1)
    two = np.stack([c - d, c - a, np.full_like(a, CELL)], -1)
    cosine = (one * two).sum(-1) / np.linalg.norm(one, axis=-1) / np.linalg.norm(two, axis=-1)
    return np.degrees(np.arccos(np.clip(cosine, -1, 1)))[land].mean()


PLACED = ("entities", "spawns", "initial_state", "authored_content")
VALUE = re.compile(r"(\s+)([xyz]): (-?\d+)\s*$")
INLINE = re.compile(r"position: \{x: (-?\d+), y: (-?\d+), z: (-?\d+)\}(, layout_z: -?\d+)?")
LISTED = re.compile(r"position: \[(-?\d+), (-?\d+), (-?\d+)\](, layout_z: -?\d+)?")


def move_placements(text, h0, h):
    """A scene or overlay with every placement that stands on the terrain moved with it. A moved one keeps its
    original height as layout_z beside its position (the saved map identity and removals by position go by it)."""
    side, count = h.shape[0], 0
    lines = text.split("\n")

    def section_of(line, section):
        top = re.match(r"([a-z_]+):", line)
        return top.group(1) if top else section

    # First the original places: (line, kind, x, y, z).
    found, section, position, at = [], "", {}, 0
    for number, line in enumerate(lines):
        section = section_of(line, section)
        if section not in PLACED or line.lstrip().startswith("#"):
            continue
        for kind, pattern in (("inline", INLINE), ("listed", LISTED)):
            match = pattern.search(line)
            if match:
                x, y, z = (int(v) for v in match.groups()[:3])
                kept = match.group(4) or (lines[number + 1] if number + 1 < len(lines) else "")
                kept = re.match(r"(?:, |\s+)layout_z: (-?\d+)", kept)
                found.append((number, kind, x, y, int(kept.group(1)) if kept else z))
        if re.match(r"\s+position:\s*$", line):
            position, at = {}, number
        value = VALUE.match(line)
        if value and at and number <= at + 3:
            position[value.group(2)] = int(value.group(3))
            if len(position) == 3:
                kept = re.match(r"\s+layout_z: (-?\d+)\s*$", lines[number + 1] if number + 1 < len(lines) else "")
                found.append((number, "block", position["x"], position["y"],
                              int(kept.group(1)) if kept else position["z"]))
                position, at = {}, 0
    if not found:
        return text, 0

    places = np.array([f[2:] for f in found], float)
    gx, gy = grid(places[:, 0], places[:, 1], side)
    old, new = height_at(h0 * float(UNIT), gx, gy), height_at(h * float(UNIT), gx, gy)
    offset = places[:, 2] - old
    stands = (offset <= GROUNDED) & (offset >= -CELL)
    for k in np.flatnonzero(~stands & (offset > 0) & (offset <= GROUNDED + STACKED)):   # an orb on its pedestal
        near = np.hypot(places[:, 0] - places[k, 0], places[:, 1] - places[k, 1]) <= 64
        stands[k] = (near & (offset <= GROUNDED) & (offset >= -CELL)).any()
    shift = np.where(stands, np.rint(new - old), 0).astype(int)

    drop = set()
    for (number, kind, x, y, z), by in zip(found, shift):
        line, moved = lines[number], z + int(by)
        if kind == "block":
            indent = VALUE.match(line).group(1)
            lines[number] = f"{indent}z: {moved}" + (f"\n{indent[:-2]}layout_z: {z}" if by else "")
        else:
            pattern, form = ((INLINE, "position: {{x: {}, y: {}, z: {}}}") if kind == "inline"
                             else (LISTED, "position: [{}, {}, {}]"))
            alone = re.match(r"(\s*)position:", line)      # a block entry with its position in one line
            keep = "" if not by else (f"\n{alone.group(1)}layout_z: {z}" if alone else f", layout_z: {z}")
            lines[number] = pattern.sub(lambda _: form.format(x, y, moved) + keep, line)
        if number + 1 < len(lines) and re.match(r"\s+layout_z: -?\d+\s*$", lines[number + 1]):
            drop.add(number + 1)
        count += bool(by)
    return "\n".join(line for number, line in enumerate(lines) if number not in drop), count


def overlays(path):
    """The scene overlays laid over the map: its world's, and the rulesets' and layers' of the engine."""
    return sorted(path.parent.glob(path.stem + "_*.scene.yml")) + sorted(
        (ROOT / "assets_dev/engine").glob(f"*/*/maps/{path.stem}_*.scene.yml"))


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.unlink(missing_ok=True)                           # never through a hard link
    path.write_bytes(content)


def run(job):
    path, world, output, places, command = job
    data, offset, h0, h, info = smooth(path, world, places)
    before, after, change = peaks(h0), peaks(h), np.abs(h - h0) * UNIT
    land = ~info["water"]
    joined, cut = area_changes(areas(h0, info["water"]), areas(h, info["water"]))
    sharper = np.maximum(*[part - most for part, most in zip(sharpness(h), allowed_sharpness(h0))])
    line = (f"{world:5}{path.stem:8} spikes >=256: {(before >= 256).sum():3} -> {(after >= 256).sum():2}   "
            f">=128: {(before >= 128).sum():3} -> {(after >= 128).sum():2}   "
            f"crease {crease(h0, land):5.2f} -> {crease(h, land):5.2f}   moved {(change > 0).sum():5} "
            f"(mean {change[change > 0].mean() if change.any() else 0:3.0f}, max {change.max():4})   "
            f"joined {len(joined)} cut {len(cut)} sharper {(sharper > 0).sum()}")
    problems = [f"areas joined {joined}"] * bool(joined) + [f"areas cut {cut}"] * bool(cut) + [
        f"{(sharper > 0).sum()} vertices sharper, e.g. {np.argwhere(sharper > 0)[:4, ::-1].tolist()}"] * bool(
            (sharper > 0).any()) + ["a fixed vertex moved"] * bool((h != h0)[info["pin"]].any())
    if output:
        assets = ROOT / "assets_dev"
        packed = bytearray(data)
        packed[offset:offset + h.size] = h.astype(np.uint8).tobytes()
        scene, moved = move_placements(path.with_suffix(".scene.yml").read_text(), h0, h)
        files = {path: bytes(packed), path.with_suffix(".scene.yml"): scene.encode(), path.with_suffix(".oldheights"):
                 OLD_HEIGHTS + struct.pack("<I", h.shape[0]) + h0.astype(np.uint8).tobytes()}
        for overlay in overlays(path):
            changed, count = move_placements(overlay.read_text(), h0, h)
            if changed != overlay.read_text():
                files[overlay] = changed.encode()
                moved += count
        for source, content in files.items():
            target = output / source.relative_to(assets)
            if command == "build":
                write(target, content)
            elif not target.is_file() or target.read_bytes() != content:
                problems.append(f"{target} is not what the tool builds")
        line += f"   placements {moved}"
    return line, problems


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("report", "build", "check"))
    parser.add_argument("--world", action="append", help="default mm6, mm7 and mm8")
    parser.add_argument("--map", action="append", help="map stem, e.g. out14")
    parser.add_argument("--output", type=Path, help="folder a build writes to; check compares it (or assets_dev)")
    args = parser.parse_args()
    if (args.command == "report") == bool(args.output):
        parser.error("build and check need --output, report takes none")
    inside = args.output and (ROOT / "assets_dev").resolve() in [args.output.resolve(), *args.output.resolve().parents]
    if inside and args.command == "build":
        parser.error("build into a folder of its own, not assets_dev")
    places = scripted_places()
    jobs = [(path, world, args.output, places.get(path.stem, []), args.command)
            for world in args.world or ("mm6", "mm7", "mm8")
            for path in sorted((ROOT / "assets_dev/worlds" / world / "maps").glob("*.odm"))
            if (path.stem in args.map if args.map else path.stem not in LEFT_ALONE)]
    if not jobs:
        parser.error("no such map")
    failed = False
    with ProcessPoolExecutor(min(12, len(jobs))) as pool:
        for line, problems in pool.map(run, jobs):
            print(line, *(f"\n     PROBLEM: {p}" for p in problems), flush=True)
            failed |= bool(problems)
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
