#!/usr/bin/env python3
"""F89 (the player's pins 2026-11-30, FD-03 p1 "i am stuck here"): slots the party sinks into beside a top it walks on.

    python3 tools/xeen/check_slots.py [--maps xeen_fd03,xeen_dd17] [--mount STAGE] [--file map.blv] [--cache DIR]
        [--json OUT] [--verbose] [--self-test]          (default: every installed xeen_*.blv; exit 1 on an open one)
    --mount: a staged root (oymap install --mount); the map is exported from tools/xeen/stage_overlay.py's root, so
    its doors are the stage's. --file: one built .blv whose doors the asset root already holds.

The party's body has a radius of 37 (PARTY): its centre stands anywhere at least 37 from a wall, and the floor under
the centre is what holds it. Where a walked top (a floor, a platform's top, a lift's or slab's deck at either end of
its travel) ends between 37 and 2 x 37 short of a wall, the centre walks out over the gap, falls, and the body, too
wide for the gap, hangs between the top's edge and the wall, more than a step (50) under the top: it can neither climb
back nor fall through. FD-03's five slabs (512 wide in a stairwell bay 576 wide) left 64 by the bay's east wall; the
player's party hung there 55 under the raised slab, and walking and jumping only slid it along the slot
(output/xeen_fb/p10_dungeon/b/fd03/repro/).

`slot.wedge` (error), measured on the built BLV (`oymap export`), every mover first where the BLV has it, then each
mover alone at the other end of its travel (its deck's edges and the tops within NEAR of it):
- a top: an upward face (normal z >= 0.7), not a portal, at least TOP_MIN across, with the party's height free over it
  and not inside a solid where the party would stand by the edge (the first face over it a top seen from below, an
  untouchable sea surface not counted: P4's foot ledges run on under the steps and columns standing from the sea bed);
- along each of its edges, every SAMPLE units, the wall the body meets going out over the edge: the nearest face
  that looks back at the edge, from a ray 40 over the top (the body) and one 30 under it (the slot); `w` is the
  nearer of the two;
- a slot: MIN < w < MAX (PARTY + 2 .. 2 x PARTY + 6: narrower, the centre never leaves the top; wider, the body
  falls through and `check_drops.py` judges the floor it lands on), with no floor within a step under the top where
  the centre comes to stand (w - PARTY out from the edge);
- a finding is a run of at least RUN along one edge whose two ends are shut: followed along the wall from each end
  of the run, a wall crosses the slot before the top's side stops beside it. A block that does not reach from wall to
  wall (a crate, a bench, a plinth 64 off a wall) is no trap: the party slides out past its end.
Gaps of 0 to 37 are safe (a deck 2 to 8 clear of its shaft is the studio's way to keep faces out of one plane). Fix
in the generator: the deck or platform to within 8 of the wall, or 2 x PARTY + 54 (128) and more away with a floor the
party walks out of. Kept sites with a reason: `tools/xeen/check_slots.yml` (`{map, at: [x, y, z], reason}`, `at`
within 48 of the finding's middle; its `pending` lines name an owner and do not fail the gate). The check does not
ask whether the party can get onto the top: a top no walk, jump (120) or fall reaches is kept with that reason.
Gate in tools/xeen/regressions.sh.
"""
import argparse
import glob
import json
import math
import os
import subprocess
import sys

import numpy as np
import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stage_overlay  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OYMAP = os.path.join(ROOT, 'openyamm-studio', 'build-xeen', 'oymap')
KEPT = os.path.join(ROOT, 'tools', 'xeen', 'check_slots.yml')
PARTY = 37.0          # the party's collision radius
HEIGHT = 160.0        # free room over a top for it to count as walked
STEP = 50.0           # the game's MaximumRise
MIN = PARTY + 2.0     # the centre gets over the gap
MAX = 2 * PARTY + 6.0 # the body does not fall through
SAMPLE = 16.0
RUN = 32.0
TOP_MIN = 48.0
BODY_Z = 40.0         # the ray over the top: the body's lower part
SLOT_Z = -30.0        # the ray under the top: inside the slot
REACH = MAX + 8.0
END = 256.0           # how far along the wall a slot's end is followed
NEAR = 160.0          # tops this near a mover are measured again with the mover at its other end
UNTOUCHABLE, INVISIBLE = 0x20000000, 0x00002000   # face attributes (check_slopes.py)


def export(path, assets, cache):
    os.makedirs(cache, exist_ok=True)
    out = os.path.join(cache, os.path.basename(path) + '.json')
    if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(path):
        subprocess.run([OYMAP, 'export', path, '--world', 'xeen', '--assets', assets, '--out', out],
                       capture_output=True, text=True, timeout=600, check=True)
    with open(out) as handle:
        return json.load(handle)


class Geometry:
    """The faces of one state of the map: polygons, planes and boxes as arrays for the ray and floor tests."""

    def __init__(self, polys, portal, ghost=None):
        self.polys = polys
        self.portal = portal
        # untouchable or invisible faces (a sea's surface): never the outside of a solid for enclosed()
        self.ghost = np.zeros(len(polys), bool) if ghost is None else np.asarray(ghost, bool)
        count = len(polys)
        self.normal = np.zeros((count, 3))
        self.d = np.zeros(count)
        self.lo = np.zeros((count, 3))
        self.hi = np.zeros((count, 3))
        for index, poly in enumerate(polys):
            p = np.asarray(poly, float)
            n = np.zeros(3)
            for k in range(len(p)):      # Newell's normal: right for concave faces too
                a, b = p[k], p[(k + 1) % len(p)]
                n += np.array([(a[1] - b[1]) * (a[2] + b[2]), (a[2] - b[2]) * (a[0] + b[0]),
                               (a[0] - b[0]) * (a[1] + b[1])])
            length = np.linalg.norm(n)
            if length > 1e-9:
                n /= length
            self.normal[index] = n
            self.d[index] = n @ p.mean(0)
            self.lo[index] = p.min(0)
            self.hi[index] = p.max(0)
        self.solid = ~np.asarray(portal, bool)
        self.top = self.solid & (self.normal[:, 2] >= 0.7)

    @staticmethod
    def inside(poly, x, y):
        hit = False
        for k in range(len(poly)):
            x1, y1 = poly[k][0], poly[k][1]
            x2, y2 = poly[(k + 1) % len(poly)][0], poly[(k + 1) % len(poly)][1]
            if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
                hit = not hit
        return hit

    def wall(self, origin, direction, reach, skip):
        """Distance along the level `direction` from `origin` to the nearest solid face that looks back at it."""
        facing = self.normal @ direction
        end = origin + direction * reach
        lo, hi = np.minimum(origin, end) - 1, np.maximum(origin, end) + 1
        candidates = np.nonzero(self.solid & (facing < -0.3) & (self.lo <= hi).all(1) & (self.hi >= lo).all(1))[0]
        best = None
        for index in candidates:
            if index in skip:
                continue
            t = (self.d[index] - self.normal[index] @ origin) / facing[index]
            if t < -0.5 or t > reach or (best is not None and t >= best):   # a wall on the edge itself is 0 away
                continue
            point = origin + direction * t
            n = self.normal[index]
            axis = int(np.argmax(np.abs(n)))
            u, v = [k for k in range(3) if k != axis]
            flat = [(q[u], q[v]) for q in self.polys[index]]
            if self.inside(flat, point[u], point[v]):
                best = t
        return best

    def floor(self, x, y, top_z, skip):
        """The highest top under (x, y) at or below top_z + 8."""
        candidates = np.nonzero(self.top & (self.lo[:, 0] <= x) & (self.hi[:, 0] >= x) & (self.lo[:, 1] <= y)
                                & (self.hi[:, 1] >= y) & (self.lo[:, 2] <= top_z + 8))[0]
        best = None
        for index in candidates:
            if index in skip or not self.inside(self.polys[index], x, y):
                continue
            n = self.normal[index]
            z = (self.d[index] - n[0] * x - n[1] * y) / n[2]
            if z <= top_z + 8 and (best is None or z > best):
                best = z
        return best

    def enclosed(self, x, y, z, skip):
        """True when (x, y, z) lies inside a solid: the first face over it is a top seen from below (P4's foot
        ledge runs on under the flights of steps out of the sea, each step a block from the sea bed: the ledge's
        edge there is inside the block, no party stands on it)."""
        candidates = np.nonzero(self.solid & ~self.ghost & (self.lo[:, 0] <= x) & (self.hi[:, 0] >= x)
                                & (self.lo[:, 1] <= y) & (self.hi[:, 1] >= y) & (self.hi[:, 2] > z)
                                & (np.abs(self.normal[:, 2]) >= 0.3))[0]
        best = None
        for index in candidates:
            if index in skip or not self.inside(self.polys[index], x, y):
                continue
            n = self.normal[index]
            height = (self.d[index] - n[0] * x - n[1] * y) / n[2]
            if height > z and (best is None or height < best[0]):
                best = (height, n[2])
        return best is not None and best[1] > 0

    def headroom(self, x, y, z, skip):
        """True when nothing hangs within HEIGHT over (x, y, z)."""
        candidates = np.nonzero(self.solid & (self.lo[:, 0] <= x) & (self.hi[:, 0] >= x) & (self.lo[:, 1] <= y)
                                & (self.hi[:, 1] >= y) & (self.hi[:, 2] > z + 4) & (self.lo[:, 2] < z + HEIGHT)
                                & (np.abs(self.normal[:, 2]) >= 0.3))[0]
        for index in candidates:
            if index in skip or not self.inside(self.polys[index], x, y):
                continue
            n = self.normal[index]
            height = (self.d[index] - n[0] * x - n[1] * y) / n[2]
            if z + 4 < height < z + HEIGHT:
                return False
        return True


def open_end(geometry, edge_point, width, direction, out, face):
    """True when the party, hanging in the slot beside `edge_point`, slides out of it going `direction` along the
    wall: its centre runs PARTY off the wall; the end is open when the top's side stops beside that line before a
    wall closes it (a crate by a wall: the party comes out past the crate's end; FD-03's slab fills its bay from wall
    to wall: both ends shut). The end is open too where the wall falls back from the top's side until the gap is
    MAX or more, measured (a wedge widening along the wall, P1's scree pieces at a rim corner): the hanging body slides
    along to there and drops through (walk probes, xeen-fb8-outdoor2-slots). A slot narrowing toward its end stays
    shut: sunk 40-53 under a top the party did not ride up along P1's narrowing bridge-end wedge."""
    track = edge_point + out * (width - PARTY)
    ahead = geometry.wall(track + np.array([0, 0, BODY_Z]), direction, END, {face})
    below = geometry.wall(track + np.array([0, 0, SLOT_Z]), direction, END, {face})
    limit = min(END if ahead is None else ahead, END if below is None else below)
    step = 16.0
    while step <= END:
        if step > limit - PARTY:
            return False            # a wall across the slot before the body is past
        point = track + direction * step
        side = geometry.wall(point + np.array([0, 0, SLOT_Z]), -out, width - PARTY + 8.0, set())
        if side is None:
            return True             # nothing beside the line any more: out of the slot
        front = geometry.wall(point + np.array([0, 0, SLOT_Z]), out, MAX + 8.0, set())
        if front is not None and side + front >= MAX:
            return True             # the wall has fallen back: the gap is too wide to hang in
        step += 16.0
    return False


def slots(geometry, tops, state):
    """The slot.wedge findings on the given top faces of one state."""
    found = []
    for face in tops:
        poly = np.asarray(geometry.polys[face], float)
        flat = poly[:, :2]
        span = flat.max(0) - flat.min(0)
        if min(span) < TOP_MIN or len(poly) < 3:
            continue
        area2 = sum(flat[k][0] * flat[(k + 1) % len(flat)][1] - flat[(k + 1) % len(flat)][0] * flat[k][1]
                    for k in range(len(flat)))
        n3 = geometry.normal[face]
        for k in range(len(poly)):
            a, b = poly[k], poly[(k + 1) % len(poly)]
            along = b[:2] - a[:2]
            length = float(np.linalg.norm(along))
            if length < RUN:
                continue
            along /= length
            along3 = np.array([along[0], along[1], 0.0])
            # the outward normal of the edge in plan (the polygon's winding decides the side)
            out = np.array([along[1], -along[0], 0.0]) if area2 > 0 else np.array([-along[1], along[0], 0.0])
            # no face looks back at this edge within REACH of it: nothing to sample
            far_a, far_b = a + out * REACH, b + out * REACH
            box_lo = np.minimum.reduce([a, b, far_a, far_b]) + np.array([-1, -1, SLOT_Z - 1])
            box_hi = np.maximum.reduce([a, b, far_a, far_b]) + np.array([1, 1, BODY_Z + 1])
            if not np.any(geometry.solid & ((geometry.normal @ out) < -0.3) & (geometry.lo <= box_hi).all(1)
                          & (geometry.hi >= box_lo).all(1)):
                continue
            run = []
            steps = max(int(length // SAMPLE), 1)
            for i in range(steps + 1):
                s = min(8.0 + i * (length - 16.0) / steps, length - 8.0) if length > 16 else length / 2
                p = np.array([a[0] + along[0] * s, a[1] + along[1] * s, 0.0])
                p[2] = (geometry.d[face] - n3[0] * p[0] - n3[1] * p[1]) / n3[2]
                hit = None
                body = geometry.wall(p + np.array([0, 0, BODY_Z]), out, REACH, {face})
                if body is not None and MIN < body < MAX:
                    slot = geometry.wall(p + np.array([0, 0, SLOT_Z]), out, REACH, {face})
                    width = body if slot is None else min(body, slot)
                    # under the top the slot may be wider (the wall recedes): the body then falls through
                    if MIN < width < MAX and (slot is not None and slot < MAX):
                        q = p[:2] + out[:2] * (width - PARTY)
                        under = geometry.floor(q[0], q[1], p[2], {face})
                        inner = p[:2] - out[:2] * PARTY
                        if ((under is None or under < p[2] - STEP)
                                and geometry.headroom(inner[0], inner[1], p[2], {face})
                                and not geometry.enclosed(inner[0], inner[1], p[2] + 8, {face})):
                            hit = (s, width, math.inf if under is None else p[2] - under, p.copy())
                if hit is not None:
                    run.append(hit)
                if (hit is None or i == steps) and run:
                    if run[-1][0] - run[0][0] >= RUN and not any(
                            open_end(geometry, run[k][3], run[k][1], along3 * sign, out, face)
                            for k, sign in ((0, -1.0), (-1, 1.0))):
                        middle = run[len(run) // 2][3] + out * (run[len(run) // 2][1] / 2)
                        found.append({'rule': 'slot.wedge', 'state': state, 'face': int(face),
                                      'at': [round(float(c), 1) for c in middle],
                                      'width': [round(min(r[1] for r in run), 1), round(max(r[1] for r in run), 1)],
                                      'depth': round(min(r[2] for r in run), 1) if math.isfinite(min(r[2] for r in run))
                                      else None,
                                      'length': round(run[-1][0] - run[0][0] + SAMPLE, 1),
                                      'top_z': round(float(run[0][3][2]), 1)})
                    run = []
    return found


def check_map(data):
    m = data['map']
    vertices = [list(map(float, v)) for v in m['vertices']]
    faces = m['faces']
    portal = [bool(f.get('is_portal')) for f in faces]
    ghost = [bool(f.get('attributes', 0) & (UNTOUCHABLE | INVISIBLE)) for f in faces]
    polys = [[vertices[i] for i in f['vertices']] for f in faces]
    for door in data.get('doors') or []:
        if door['faces'] and max(door['faces']) >= len(faces):
            raise SystemExit("the export's doors do not belong to this BLV (a staged map needs --mount)")
    base = Geometry(polys, portal, ghost)
    found = slots(base, np.nonzero(base.top)[0], 'as built')
    for door in data.get('doors') or []:
        direction = np.array(door['direction'], float) / 65536.0
        length = float(door['move_length'])
        if length < 1 or not np.any(direction):
            continue
        decks = [f for f in door['faces'] if base.top[f]]
        if not decks:
            continue
        moved = {v: [vertices[v][k] - direction[k] * length for k in range(3)] for v in door['vertices']}
        other = [[moved.get(i, vertices[i]) for i in f['vertices']] for f in faces]
        state = Geometry(other, portal, ghost)
        # the deck's own edges, and the tops beside the mover at this end (a top step whose slot the raised slab shuts)
        lo = np.min([state.lo[f] for f in door['faces']], axis=0) - NEAR
        hi = np.max([state.hi[f] for f in door['faces']], axis=0) + NEAR
        beside = [int(f) for f in np.nonzero(state.top & (state.lo <= hi).all(1) & (state.hi >= lo).all(1))[0]
                  if f not in decks]
        found += slots(state, decks + beside, f"door {door['id']} at its other end")
    # one finding per place: the same slot seen from a deck at both ends or from two faces of one top
    unique = []
    for f in found:
        if not any(math.dist(f['at'], g['at']) < 24 for g in unique):
            unique.append(f)
    return unique


def load_kept():
    """The kept lines and the pending ones (a pending line carries `pending: True`)."""
    if not os.path.exists(KEPT):
        return []
    with open(KEPT) as handle:
        data = yaml.safe_load(handle) or {}
    return list(data.get('kept') or []) + [dict(line, pending=True) for line in data.get('pending') or []]


def self_test():
    """A deck 64 short of a wall is a slot; 8 or 32 short, 128 short and a deck with a floor a step down are not."""
    def box(x0, y0, z0, x1, y1, z1):
        return [[[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]],        # top
                [[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1]],        # south side (looks -y)
                [[x1, y0, z0], [x1, y1, z0], [x1, y1, z1], [x1, y0, z1]],        # east side
                [[x1, y1, z0], [x0, y1, z0], [x0, y1, z1], [x1, y1, z1]],        # north side
                [[x0, y1, z0], [x0, y0, z0], [x0, y0, z1], [x0, y1, z1]]]        # west side

    def room(gap, floor_drop=768.0, block=False):
        # a shaft 0..(512 + gap) wide with its floor `floor_drop` under a deck 0..512 raised to z 768; `block`: a
        # solid from the floor to 1200 over the deck's east part and the gap (P4's steps over the foot ledge)
        east = 512.0 + gap
        polys = [[[0, 0, 768 - floor_drop], [east, 0, 768 - floor_drop], [east, 512, 768 - floor_drop],
                  [0, 512, 768 - floor_drop]],
                 [[east, 0, 0], [east, 0, 1500], [east, 512, 1500], [east, 512, 0]],      # east wall, looks west
                 [[0, 512, 0], [0, 512, 1500], [0, 0, 1500], [0, 0, 0]],                  # west wall
                 [[0, 0, 0], [0, 0, 1500], [east, 0, 1500], [east, 0, 0]],                # south wall
                 [[east, 512, 0], [east, 512, 1500], [0, 512, 1500], [0, 512, 0]]]        # north wall
        polys += box(0.5, 0.5, 640, 512, 511.5, 768)
        if block:
            polys += box(384, 0.5, 768 - floor_drop, east - 0.5, 511.5, 1200)
        geometry = Geometry(polys, [False] * len(polys))
        return slots(geometry, np.nonzero(geometry.top)[0], 'test')

    assert len(room(64)) == 1, room(64)
    assert room(64)[0]['width'] == [64.0, 64.0], room(64)
    assert not room(8) and not room(32) and not room(128)
    assert not room(64, floor_drop=40)
    assert not room(64, block=True), room(64, block=True)
    # a wedge: the east wall leans away from the deck's edge (64 at the south, 160 at the north): the hanging body
    # slides north and drops through
    wedge = [[[0, 0, 0], [600, 0, 0], [600, 512, 0], [0, 512, 0]],
             [[576, 0, 0], [576, 0, 1500], [672, 512, 1500], [672, 512, 0]]]
    wedge += box(0.5, 0.5, 640, 512, 511.5, 768)
    geometry = Geometry(wedge, [False] * len(wedge))
    assert not slots(geometry, np.nonzero(geometry.top)[0], 'test'), slots(geometry, np.nonzero(geometry.top)[0], 't')
    print('self-test ok')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--maps', help='comma-separated stems; default every installed xeen_*.blv')
    parser.add_argument('--assets', default=os.path.join(ROOT, 'assets_dev'))
    parser.add_argument('--mount', help='a staged root whose maps replace the installed ones')
    parser.add_argument('--file', help='one built .blv (with --maps naming its stem)')
    parser.add_argument('--cache', default=os.path.join(ROOT, 'output', 'xeen_fb', 'slots_cache'))
    parser.add_argument('--json')
    parser.add_argument('--verbose', action='store_true')
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    maps_dir = os.path.join(args.assets, 'worlds', 'xeen', 'maps')
    stems = args.maps.split(',') if args.maps else sorted(
        os.path.basename(p)[:-4] for p in glob.glob(os.path.join(maps_dir, 'xeen_*.blv')))
    kept = load_kept()
    used = set()
    report = {}
    open_total = 0
    for stem in stems:
        path = args.file or os.path.join(maps_dir, stem + '.blv')
        cache, assets = args.cache, args.assets
        if args.mount and not args.file and os.path.exists(os.path.join(args.mount, 'worlds', 'xeen', 'maps',
                                                                         stem + '.blv')):
            assets = stage_overlay.overlay_root(args.assets, args.mount)
            path = os.path.join(assets, 'worlds', 'xeen', 'maps', stem + '.blv')
            cache = os.path.join(assets, '.export')
        if args.file:
            import hashlib
            cache = os.path.join(args.cache, 'file_' + hashlib.md5(os.path.realpath(args.file).encode()).hexdigest()[:10])
        if not os.path.exists(path):
            print(f'{stem}: no such map {path}')
            open_total += 1
            continue
        found = check_map(export(path, assets, cache))
        for f in found:
            f['kept'] = None
            for index, line in enumerate(kept):
                if line.get('map') == stem and math.dist(line['at'], f['at']) <= 48:
                    f['kept'] = ('PENDING with ' + line.get('owner', '?') + ': ' + line.get('note', '')
                                 if line.get('pending') else line.get('reason', ''))
                    f['pending'] = bool(line.get('pending'))
                    used.add(index)
        report[stem] = found
        not_kept = [f for f in found if f['kept'] is None]
        open_total += len(not_kept)
        if found or args.verbose:
            print(f'{stem}: {len(found)} slot(s), {len(not_kept)} open')
        for f in found:
            depth = 'no floor under it' if f['depth'] is None else f"{f['depth']:.0f} deep"
            print(f"  {'KEPT ' if f['kept'] is not None else ''}slot.wedge {stem} at {f['at']}: {f['width'][0]:.0f}"
                  f"-{f['width'][1]:.0f} wide between a top at z {f['top_z']:.0f} (face {f['face']}, {f['state']}) and a "
                  f"wall, {f['length']:.0f} long, {depth}" + (f" [{f['kept']}]" if f['kept'] else ''))
    for index, line in enumerate(kept):
        if index not in used and line.get('map') in stems:
            print(f"note: kept line matches nothing now: {line.get('map')} at {line.get('at')}")
    if args.json:
        with open(args.json, 'w') as handle:
            json.dump(report, handle, indent=1)
    total = sum(len(v) for v in report.values())
    pending = sum(1 for v in report.values() for f in v if f.get('pending'))
    print(f'{len(stems)} maps, {total} slots, {open_total} open (errors), {total - open_total - pending} kept, '
          f'{pending} pending')
    return 1 if open_total else 0


if __name__ == '__main__':
    sys.exit(main())
