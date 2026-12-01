#!/usr/bin/env python3
"""Steep tops the party gets under, and rock rims it climbs, on Xeen's built BLV maps (the player's pins of
2026-11-28: P1 p1 "you get stuck here", P3 p1 "stuck", XD-17 p4 "maybe block, that you can't come up here"; F89, D-218).

The party's indoor slope rule is MM6-MM8's (`IndoorSlopeRule::Party`, game/indoor/IndoorPartyRuntime.cpp): a floor
face of any angle is climbed (normal z from 0.1), and a wall no higher than a step (50, `MaximumRise`) is stepped over.
A face steeper than 45 degrees (normal z under 0.7077) is never taken as the floor under the party's feet, though. So:

- `slope.low_lip` (error): a steep top (normal z 0.1 to 0.7077) of a solid that stands on a walkable floor, whose side
  under one of its edges is a step or less (0 to 50 over that floor, or sunk into it). The party steps through that
  side and walks on, on the floor under the top, inside the solid, until the top comes down on its head: it cannot
  turn or back out (P1's crust skirts, lips 4 to 20 over the lava; P3's talus, 4 to 16 over the scree), or it walks up
  the top like a ramp, as the approach falls. A side higher than a step is a wall and stops it (56 and more, measured
  with walk probes: output/xeen_fb/p10_outdoor/blv/exp/). A walkable top (a ramp, a bank) is stepped onto and is not
  looked at; nor is a top with its own underside (a hanging slab), or a steep piece of a room's own floor (nothing
  under it). The fix is the map's standing rule (D-240), not a stopgap for an engine change: a steep top on a walked
  floor stands on an upright foot of at least 56, or reaches the floor as a walkable slope.
- `reach.rim` (error, D-218): a face the party can climb to from the map's start, by the rule above, that stands more
  than 128 over the highest floor of its room reached by walking alone (walkable faces, steps up to 50, any drop): a
  rock rim or cliff walked up to the sky (Shangri-La's valley wall, 3,264 over the village). The rim is reached only
  where the map means it: a designed way up is a walkable floor, or its map and place are listed in
  `tools/xeen/check_slopes.yml` with the reason.

  python3 tools/xeen/check_slopes.py                          # every installed Xeen BLV (assets_dev)
  python3 tools/xeen/check_slopes.py --maps xeen_p1,xeen_p3   # some maps
  python3 tools/xeen/check_slopes.py --maps xeen_p1 --file <built xeen_p1.blv>   # a staged or built map
  python3 tools/xeen/check_slopes.py --rule slope.low_lip     # one rule
Exit 1 when a finding is not listed in tools/xeen/check_slopes.yml: `kept` (map, rule, at [x, y] within 128, reason:
a decision keeps it) or `pending` (the same with `owner`: a map of another lane, until its next rebuild; printed and
counted, never an error). A listed line that matches nothing any more is named, to be deleted.
Each map is exported once with `oymap export` into the cache (output/xeen_fb/slopes_cache/, by the map's time and size).
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import subprocess
import sys
from pathlib import Path

import yaml

R = Path(__file__).resolve().parents[2]
OY = R / 'openyamm-studio/build-xeen/oymap'
CACHE = R / 'output/xeen_fb/slopes_cache'
KEPT = Path(__file__).with_name('check_slopes.yml')
WALK = 0.70767          # MaximumUphillSlopeNormalZ: a face from here on is walked
CLIMB = 0.1             # IndoorMinimumSteepFloorNormalZ: the party climbs a face from here on
STEP = 50.0             # MaximumRise
BODY = 192.0            # the party's height
RIM = 128.0             # D-218: how far over its room's highest walked floor a climbed face may stand
UNTOUCHABLE, INVISIBLE = 0x20000000, 0x00002000


def pip(x, y, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i][0], poly[i][1]
        x2, y2 = poly[(i + 1) % n][0], poly[(i + 1) % n][1]
        if (y1 > y) != (y2 > y) and x1 + (y - y1) * (x2 - x1) / (y2 - y1) > x:
            inside = not inside
    return inside


def zat(poly, x, y):
    """The face's height at (x, y) from its plane (the corner triple spanning the most area)."""
    x0, y0, z0 = poly[0]
    best = None
    for k in range(1, len(poly) - 1):
        (x1, y1, z1), (x2, y2, z2) = poly[k], poly[k + 1]
        ax, ay, az, bx, by, bz = x1 - x0, y1 - y0, z1 - z0, x2 - x0, y2 - y0, z2 - z0
        n = (ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx)
        if best is None or abs(n[2]) > abs(best[2]):
            best = n
    if best is None or abs(best[2]) < 1e-9:
        return sum(p[2] for p in poly) / len(poly)
    return z0 - (best[0] * (x - x0) + best[1] * (y - y0)) / best[2]


class Map:
    def __init__(self, data):
        m = data['map']
        self.V, self.F = m['vertices'], m['faces']
        doors = {fi for door in data.get('doors', []) for fi in door['faces']}
        self.poly, self.nz = {}, {}
        for i, f in enumerate(self.F):
            if f.get('is_portal') or i in doors or f['attributes'] & (UNTOUCHABLE | INVISIBLE):
                continue
            nz = f['plane_normal'][2] / 65536.0
            if abs(nz) < CLIMB:
                continue                                  # a wall
            self.poly[i] = [self.V[v] for v in f['vertices']]
            self.nz[i] = nz
        self.cell = 256.0
        self.grid = collections.defaultdict(list)
        self.bbox = {}
        for i, p in self.poly.items():
            b = (min(v[0] for v in p), min(v[1] for v in p), max(v[0] for v in p), max(v[1] for v in p))
            self.bbox[i] = b
            for cx in range(int(b[0] // self.cell), int(b[2] // self.cell) + 1):
                for cy in range(int(b[1] // self.cell), int(b[3] // self.cell) + 1):
                    self.grid[(cx, cy)].append(i)

    def at(self, x, y):
        """Every non-wall face over or under (x, y): (height, face), lowest first."""
        out = []
        for i in self.grid.get((int(x // self.cell), int(y // self.cell)), ()):
            b = self.bbox[i]
            if b[0] <= x <= b[2] and b[1] <= y <= b[3] and pip(x, y, self.poly[i]):
                out.append((zat(self.poly[i], x, y), i))
        out.sort()
        return out

    def walkable(self, i):
        return self.nz[i] >= WALK and self.F[i]['facet_type'] in (3, 4)

    def steep(self, i):
        return CLIMB <= self.nz[i] < WALK and self.F[i]['facet_type'] in (3, 4)


def low_lips(mp, reachable=None):
    """slope.low_lip: per steep top, the stretches of its edges that stand a step or less over a floor running under
    it, where that floor is one the party reaches (`reachable`: the faces climbed to from the start; None: any)."""
    found = {}
    for i in mp.poly:
        if not mp.steep(i):
            continue
        poly = mp.poly[i]
        n = len(poly)
        hits = []
        for k in range(n):
            p, q = poly[k], poly[(k + 1) % n]
            L = math.hypot(q[0] - p[0], q[1] - p[1])
            if L < 16:
                continue
            nx, ny = -(q[1] - p[1]) / L, (q[0] - p[0]) / L
            mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
            if not pip(mx + nx * 3, my + ny * 3, poly):
                nx, ny = -nx, -ny
                if not pip(mx + nx * 3, my + ny * 3, poly):
                    continue                              # a sliver
            ns = max(1, int(L // 48))
            for s in range(ns):
                t = (s + 0.5) / ns
                ex, ey, ez = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t
                ox, oy = ex - nx * 8, ey - ny * 8
                # the floor under the top, with nothing between them (the top's own solid stands on it); where the
                # top's foot is sunk into that floor, the place it comes out of it
                under, sunk = None, None
                for inset in range(8, 104, 8):
                    ix, iy = ex + nx * inset, ey + ny * inset
                    if not pip(ix, iy, poly):
                        break
                    zs = zat(poly, ix, iy)
                    col = [(z, j) for z, j in mp.at(ix, iy) if j != i]
                    below = [(z, j) for z, j in col if z < zs - 1]
                    if below and mp.walkable(below[-1][1]) and zs - below[-1][0] <= BODY + STEP:
                        under = below[-1]
                        break
                    over_top = [z for z, j in col if mp.walkable(j) and zs - 1 <= z <= zs + BODY]
                    if not over_top:
                        break
                    sunk = (ix, iy, over_top[0])
                if under is not None and sunk is not None and abs(under[0] - sunk[2]) <= 1:
                    ox, oy = sunk[0], sunk[1]             # the top comes out of the floor it is sunk into
                    ez = under[0]
                elif under is not None and (sunk is not None or inset > 48):
                    under = None                          # not at this edge
                if under is None:
                    continue
                zf, fj = under
                # a floor over the top there (the top's back edge buried in the shelf it leans on) is walked instead
                cover = [z for z, j in mp.at(ix, iy) if j != i and z > zs and mp.walkable(j)]
                # outside the edge: the same floor in the open (the next face over it looks down, or none), from
                # which the side under the edge is a step or less
                col = mp.at(ox, oy)
                gap = None
                for zo, oj in col:
                    if reachable is not None and oj not in reachable:
                        continue                          # a top nobody gets onto (scree high on a rim wall)
                    if not mp.walkable(oj) or abs(zo - zf) > STEP or not -STEP < ez - zo <= STEP:
                        continue                          # not the floor that runs on under the top: from a floor
                        # over it the party steps down onto the top, from a bank beside it the top is the only floor
                    if any(z <= zo + STEP for z in cover):
                        continue
                    over = [(z, j) for z, j in col if z > zo + 1]
                    if over and mp.nz[over[0][1]] > 0 and over[0][0] < zo + BODY:
                        continue                          # inside or under another solid: nobody stands there
                    gap = ez - zo if gap is None else min(gap, ez - zo)
                if gap is not None and max(v[2] for v in poly) > zf + STEP:
                    hits.append((ex, ey, ez, gap, L / ns, fj))
        if hits:
            found[i] = hits
    # one finding per solid: tops that share a corner are one piece
    parent = {i: i for i in found}

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    by_vertex = collections.defaultdict(list)
    for i in found:
        for v in mp.F[i]['vertices']:
            by_vertex[v].append(i)
    for group in by_vertex.values():
        for other in group[1:]:
            parent[find(other)] = find(group[0])
    pieces = collections.defaultdict(list)
    for i in found:
        pieces[find(i)].append(i)
    out = []
    for faces in pieces.values():
        hits = [h for i in faces for h in found[i]]
        low = min(hits, key=lambda h: h[3])
        length = sum(h[4] for h in hits)
        gaps = sorted(h[3] for h in hits)
        top = max(v[2] for i in faces for v in mp.poly[i])
        out.append({'rule': 'slope.low_lip', 'at': [round(low[0]), round(low[1]), round(low[2])],
                    'faces': sorted(faces), 'texture': mp.F[faces[0]]['texture'],
                    'text': (f"a steep top ({mp.F[faces[0]]['texture']}, normal z {min(mp.nz[i] for i in faces):.2f}, "
                             f"up to {top:.0f}) stands {gaps[0]:.0f} to {gaps[-1]:.0f} over the floor "
                             f"({mp.F[low[5]]['texture']}) along {length:.0f} of its foot: a step, the party walks "
                             f"under it or up it")})
    return sorted(out, key=lambda f: f['at'])


def reach_graph(mp):
    """Joins between the floor faces (normal z from 0.1): a -> {b: step up from a to b}. Faces touch where their
    outlines share a stretch of edge seen from above; an edge also joins the floor under the point just outside it."""
    floors = {i: p for i, p in mp.poly.items() if mp.nz[i] >= CLIMB and mp.F[i]['facet_type'] in (3, 4)}
    lines = collections.defaultdict(list)
    adj = collections.defaultdict(dict)

    def in_solid(x, y, z, own):
        """Whether the point of a floor lies inside a solid standing on it: the next face over it looks up (a block's
        top, with no underside between)."""
        over = [(fz, j) for fz, j in mp.at(x, y) if fz > z + 1 and j not in own]
        return bool(over) and mp.nz[over[0][1]] > 0

    for i, poly in floors.items():
        n = len(poly)
        for k in range(n):
            p, q = poly[k], poly[(k + 1) % n]
            dx, dy = q[0] - p[0], q[1] - p[1]
            L = math.hypot(dx, dy)
            if L < 8:
                continue
            ux, uy = dx / L, dy / L
            if ux < -1e-6 or (abs(ux) < 1e-6 and uy < 0):
                ux, uy = -ux, -uy
            off = -uy * p[0] + ux * p[1]
            t0, t1, z0, z1 = ux * p[0] + uy * p[1], ux * q[0] + uy * q[1], p[2], q[2]
            if t1 < t0:
                t0, t1, z0, z1 = t1, t0, z1, z0
            lines[(round(math.degrees(math.atan2(uy, ux)) * 2) / 2, round(off / 4))].append(
                (t0, t1, z0, z1, i, ux, uy, off))
            # off the edge onto the floor it stands over (a block on a continuous floor), and up onto it by a step
            nx, ny = -dy / L, dx / L
            ns = max(1, int(L // 96))
            for s in range(ns):
                t = (s + 0.5) / ns
                ex, ey, ez = p[0] + dx * t, p[1] + dy * t, p[2] + (q[2] - p[2]) * t
                if pip(ex + nx * 4, ey + ny * 4, poly):
                    nx, ny = -nx, -ny
                col = [(z, j) for z, j in mp.at(ex + nx * 4, ey + ny * 4) if j != i]
                under = [(z, j) for z, j in col if j in floors and z <= ez + STEP]
                if not under:
                    continue
                zu, ju = under[-1]
                if any(mp.nz[j] < 0 and zu + 1 < z < ez - 1 for z, j in col):
                    continue                              # a ceiling between: another room's floor beyond a wall
                if in_solid(ex + nx * 4, ey + ny * 4, zu, (i, ju)):
                    continue
                adj[i][ju] = min(adj[i].get(ju, 1e9), zu - ez)
                # and back up onto this face, unless it lies inside a solid by its edge (XD-17's cliff floor running on
                # under the riser that stands on the foot ring: reached from the bare rock at the riser's foot)
                ix, iy = ex - nx * 4, ey - ny * 4
                if ez - zu <= STEP and not in_solid(ix, iy, zat(poly, ix, iy), (i, ju)):
                    adj[ju][i] = min(adj[ju].get(i, 1e9), ez - zu)
    for segs in lines.values():
        for a in range(len(segs)):
            for b in range(a + 1, len(segs)):
                a0, a1, az0, az1, fa, ux, uy, off = segs[a]
                b0, b1, bz0, bz1, fb = segs[b][:5]
                lo, hi = max(a0, b0), min(a1, b1)
                if fa == fb or hi - lo < 24:
                    continue
                mid = (lo + hi) / 2
                za = az0 + (az1 - az0) * ((mid - a0) / (a1 - a0) if a1 > a0 else 0)
                zb = bz0 + (bz1 - bz0) * ((mid - b0) / (b1 - b0) if b1 > b0 else 0)
                # the point on each face 8 from the shared edge: a face that lies inside a solid there (a block
                # standing over its edge: the riser at a cliff's foot) is not walked onto across this edge
                px, py = ux * mid - uy * off, uy * mid + ux * off
                side = {}
                for f in (fa, fb):
                    for sx, sy in ((px - uy * 8, py + ux * 8), (px + uy * 8, py - ux * 8)):
                        if pip(sx, sy, floors[f]):
                            side[f] = in_solid(sx, sy, zat(floors[f], sx, sy), (fa, fb))
                            break
                if not side.get(fb):
                    adj[fa][fb] = min(adj[fa].get(fb, 1e9), zb - za)
                if not side.get(fa):
                    adj[fb][fa] = min(adj[fb].get(fa, 1e9), za - zb)
    return floors, adj


def reach(mp, starts):
    """(floors, joins, the faces walked to from the starts, the faces climbed to), or None without a floor under a
    start. Walked: over walkable faces, steps up to STEP, any drop; climbed: over faces of any slope too."""
    floors, adj = reach_graph(mp)

    def face_under(x, y, z):
        under = [(fz, j) for fz, j in mp.at(x, y) if j in floors and fz <= z + 64]
        return under[-1][1] if under else None

    seeds = {f for f in (face_under(*s) for s in starts) if f is not None}
    if not seeds:
        return None

    def bfs(ok):
        seen, todo = set(seeds), list(seeds)
        while todo:
            u = todo.pop()
            for v, st in adj[u].items():
                if v not in seen and st <= STEP and ok(v):
                    seen.add(v)
                    todo.append(v)
        return seen

    return floors, adj, bfs(lambda v: mp.nz[v] >= WALK), bfs(lambda v: True)


def rims(mp, reached):
    """reach.rim: faces climbed to from the starts that stand more than RIM over their room's highest walked floor."""
    if reached is None:
        return [{'rule': 'reach.rim', 'at': [0, 0, 0], 'faces': [], 'texture': '', 'text': 'no floor under the start'}]
    floors, adj, walked, climbed = reached
    top = collections.defaultdict(lambda: -1e9)       # per room: the highest walked floor
    for i in walked:
        room = mp.F[i]['room']
        top[room] = max(top[room], max(v[2] for v in floors[i]))
    high = [i for i in climbed - walked
            if max(v[2] for v in floors[i]) > top[mp.F[i]['room']] + RIM and top[mp.F[i]['room']] > -1e8]
    # one finding per stretch of rim: faces joined to each other
    left, out = set(high), []
    while left:
        u = left.pop()
        grp, todo = [u], [u]
        while todo:
            x = todo.pop()
            for v in adj[x]:
                if v in left:
                    left.discard(v)
                    grp.append(v)
                    todo.append(v)
        peak = max((v for i in grp for v in floors[i]), key=lambda v: v[2])
        room = mp.F[grp[0]]['room']
        # where the climb begins: the lowest corner of the stretch
        foot = min((v for i in grp for v in floors[i]), key=lambda v: v[2])
        out.append({'rule': 'reach.rim', 'at': [round(foot[0]), round(foot[1]), round(foot[2])],
                    'faces': sorted(grp), 'texture': mp.F[grp[0]]['texture'],
                    'text': (f"{len(grp)} faces ({mp.F[grp[0]]['texture']}) the party climbs to {peak[2]:.0f} at "
                             f"({peak[0]:.0f}, {peak[1]:.0f}), {peak[2] - top[room]:.0f} over room {room}'s highest "
                             f"walked floor ({top[room]:.0f})")})
    return sorted(out, key=lambda f: -len(f['faces']))


def export(blv: Path, assets: Path):
    CACHE.mkdir(parents=True, exist_ok=True)
    st = blv.stat()
    out = CACHE / f'{blv.stem}.{int(st.st_mtime)}.{st.st_size}.json'
    if not out.exists():
        for old in CACHE.glob(f'{blv.stem}.*.json'):
            old.unlink()
        subprocess.run([str(OY), 'export', str(blv), '--world', 'xeen', '--assets', str(assets), '--out', str(out)],
                       check=True, capture_output=True)
    return json.load(open(out))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--maps', help='map stems, comma separated (default: every xeen_*.blv of the asset root)')
    ap.add_argument('--file', help='a built or staged map file for the one stem of --maps')
    ap.add_argument('--assets', default=str(R / 'assets_dev'))
    ap.add_argument('--rule', action='append', choices=['slope.low_lip', 'reach.rim'])
    ap.add_argument('--json')
    ap.add_argument('--quiet', action='store_true', help='only the maps with findings and the total')
    a = ap.parse_args()
    assets = Path(a.assets)
    maps_dir = assets / 'worlds/xeen/maps'
    stems = a.maps.split(',') if a.maps else sorted(p.stem for p in maps_dir.glob('xeen_*.blv'))
    if a.file and len(stems) != 1:
        sys.exit('--file needs one stem in --maps')
    rules = a.rule or ['slope.low_lip', 'reach.rim']
    listed = (yaml.safe_load(open(KEPT)) or {}) if KEPT.exists() else {}
    kept, pending = listed.get('kept') or {}, listed.get('pending') or {}
    total, kept_n, pending_n, report, used = 0, 0, 0, {}, set()

    def listed_as(table, stem, f):
        near = [(math.hypot(k['at'][0] - f['at'][0], k['at'][1] - f['at'][1]), n, k)
                for n, k in enumerate(table.get(stem) or []) if k['rule'] == f['rule']]
        near = [c for c in near if c[0] <= 128]
        if not near:
            return None
        _, n, k = min(near, key=lambda c: c[:2])           # the nearest line: two findings may lie within 128
        used.add((id(table), stem, n))
        return k
    for stem in stems:
        blv = Path(a.file) if a.file else maps_dir / f'{stem}.blv'
        mp = Map(export(blv, assets))
        scene = yaml.safe_load(open(str(blv)[:-4] + '.scene.yml'))
        reached = reach(mp, [s['position'] for s in scene.get('party_start_points') or []])
        found = low_lips(mp, reached[3] if reached else None) if 'slope.low_lip' in rules else []
        if 'reach.rim' in rules:
            found += rims(mp, reached)
        lines = []
        for f in found:
            keep, wait = listed_as(kept, stem, f), listed_as(pending, stem, f)
            f['kept'] = keep['reason'] if keep else None
            f['pending'] = f"{wait.get('owner', '')}: {wait['reason']}" if wait and not keep else None
            kept_n += keep is not None
            pending_n += f['pending'] is not None
            total += not (keep or wait)
            word = 'kept ' if keep else 'pend ' if wait else 'error'
            lines.append(f"  {word} {f['rule']} at {f['at']}: {f['text']}"
                         + (f" [kept: {f['kept']}]" if keep else f" [pending, {f['pending']}]" if wait else ''))
        report[stem] = found
        errors = sum(1 for f in found if not (f['kept'] or f['pending']))
        if not a.quiet or errors:
            print(f'{stem}: {errors} errors, {len(found) - errors} kept or pending')
            print('\n'.join(l for l in lines if not a.quiet or l.startswith('  error')), end='\n' if lines else '')
    if a.json:
        json.dump(report, open(a.json, 'w'), indent=1)
    # a listed line that matched nothing on a map looked at whole: the site is fixed, the line goes
    if not a.rule and not a.file:
        for table, word in ((kept, 'kept'), (pending, 'pending')):
            for stem in stems:
                for n, k in enumerate(table.get(stem) or []):
                    if (id(table), stem, n) not in used:
                        print(f"note: {word} line {stem} {k['rule']} at {k['at']} matched nothing: delete it")
    print(f'check_slopes: {total} errors, {kept_n} kept, {pending_n} pending on {len(stems)} maps')
    sys.exit(1 if total else 0)


if __name__ == '__main__':
    main()
