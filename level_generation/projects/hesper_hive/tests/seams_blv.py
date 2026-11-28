#!/usr/bin/env python3
"""Tiling and seams report for a built Hesper BLV (MAP2_PLAN.md "Tiling and seams"; lanes V-D1, KT).

    python3 tests/seams_blv.py hh_d08.blv [--room room:smelting] [--list 40] [--strict] [--json]
    python3 tests/seams_blv.py --file scratch/hh_d07.blv --key d07

Reads the map's native faces (`oymap export`). Face u/v are native texels; a texture repeats every `period` texels
(textures_x2 png size / 2). The texture classes (tile module, organic, structural, special) are maps/common.py's,
shared with the kit and its seam pass. Per room:

1. phase (FAIL): two faces of the same texture and scale that touch in one plane (within 1.8 degrees: a polygon side
   rounded to whole units is a few faces) agree on (u, v) modulo the period at their shared corners. Pieces laid at
   different scales are different members (a pilaster beside a band): their meeting is not judged.
2. special pieces (FAIL): the faces of a door, hatch, iris, portal or lamp texture that touch in one plane (a door's
   two leaves) show the picture whole together: their union spans whole periods starting on the grid. A decal cut from
   a base tile (common.DECAL: the Derelict's lamp mounts in the hull's tile) passes where it continues its base's
   picture at its corners instead.
3. run ends (walls): a run (same texture, same plane, connected faces) begins and ends on its tile module in u (wall
   ends, corners, jambs) and v (foot, top). An end off the module is a part tile unless the faces beyond it along that
   whole edge are structural (a girder course, a trim, a bone frame: the cut meets a structural line) or the picture
   runs on round a shallow corner (the facets of a round wall, within 20 degrees) without a step. Organic
   textures have no tile lines: their ends are counted apart and not judged. Structural strips are exempt across
   their short side. Counted apart too, not judged: a course cut where the wall meets the room's ceiling or floor (a
   room without a frieze or a band there), and runs narrower than one module (a step's riser, a sliver).
4. joins (walls): where faces of two textures meet in one plane and neither is structural or special, the join line
   falls on each patterned side's module (a vertical join on u, a horizontal one on v). A strip narrower than 128
   across the join (a pilaster, a rib, a jamb of any texture) is a framing member: its joins are structural lines.

Ends, joins and cut special pieces a map keeps on purpose are listed in maps/<key>/seams_allow.yml ([{room, texture?,
check: ends|joins|special, at?: [[x, y, z], ...] (the listed spots only: the corner the report prints), why}]) and
reported as allowed. --strict exits 1 on any FAIL or unlisted end or join.
"""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
import subprocess
import sys

from PIL import Image
import yaml

PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parents[2]
ROOT = REPO / 'output/hesper_hive/root'
sys.path.insert(0, str(PROJECT / 'maps'))
from common import DECAL, GRID, ORGANIC, PICTURE, SPECIAL, STRUCTURAL, module  # noqa: E402

TOL = 1
PLANE_DOT = 0.9995       # about 1.8 degrees
CURVE_DOT = 0.94         # about 20 degrees: a facet of a round wall


def periods(root):
    out = {}
    for path in (root / 'worlds/hesper/textures_x2').glob('*.png'):
        w, h = Image.open(path).size
        out[path.stem] = (w // 2, h // 2)
    return out


def off(value, period):
    if not period:
        return 0
    r = value % period
    return min(r, period - r)


def plane_key(mesh, face):
    n = tuple(face['plane_normal'])
    p = mesh['vertices'][face['vertices'][0]]
    d = round((n[0] * p[0] + n[1] * p[1] + n[2] * p[2]) / 65536)
    return n, d


def to_2d(normal, p):
    """Coordinates of a point in its face's plane (walls: along, height; others: two axes)."""
    nx, ny, nz = (c / 65536 for c in normal)
    if abs(nz) < 0.999:
        ln = math.hypot(nx, ny) or 1
        return (p[0] * -ny / ln + p[1] * nx / ln, p[2])
    return (p[0], p[1])


def overlap(a0, a1, b0, b1):
    """Length two 2D segments share when they lie on one line (0 otherwise)."""
    dx, dy = a1[0] - a0[0], a1[1] - a0[1]
    ln = math.hypot(dx, dy)
    if ln < 0.5:
        return 0.0
    for p in (b0, b1):
        if abs((p[0] - a0[0]) * dy - (p[1] - a0[1]) * dx) / ln > 0.75:
            return 0.0
    t0 = ((b0[0] - a0[0]) * dx + (b0[1] - a0[1]) * dy) / ln
    t1 = ((b1[0] - a0[0]) * dx + (b1[1] - a0[1]) * dy) / ln
    lo, hi = min(t0, t1), max(t0, t1)
    return max(0.0, min(ln, hi) - max(0.0, lo))


INVISIBLE = 0x2000


def load(args):
    path = Path(args.file) if args.file else args.root / 'worlds/hesper/maps' / args.map
    return json.loads(subprocess.check_output([args.studio, 'export', path]))['map'], path


def analyse(mesh, per, name, only_room=None):
    V = mesh['vertices']
    faces = []
    for i, f in enumerate(mesh['faces']):
        # Invisible faces are never drawn (lane DZ: D12's walking ramps over its flights).
        if f.get('is_portal') or f['texture'] not in per or f.get('attributes', 0) & INVISIBLE:
            continue
        if only_room and name(f['room']) != only_room:
            continue
        uv = {vi: (u + f['texture_delta_u'], v + f['texture_delta_v'])
              for vi, u, v in zip(f['vertices'], f['texture_us'], f['texture_vs'])}
        normal = f['plane_normal']
        pts = [to_2d(normal, V[vi]) for vi in f['vertices']]
        # Texels per map unit along the face's longest edge: two pieces laid at different scales are two members
        # (a pilaster of small plates beside a band of large ones): their meeting is a structural line, not a step.
        ring = list(zip(f['vertices'], f['vertices'][1:] + f['vertices'][:1]))
        va, vb = max(ring, key=lambda e: math.dist(V[e[0]], V[e[1]]))
        density = math.dist(uv[va], uv[vb]) / max(1.0, math.dist(V[va], V[vb]))
        faces.append({'i': i, 'f': f, 'tex': f['texture'], 'uv': uv, 'plane': plane_key(mesh, f), 'density': density,
                      'wall': normal[2] == 0, 'room': name(f['room']), 'pts': pts, 'vis': f['vertices']})

    def edges(x):
        n = len(x['vis'])
        for k in range(n):
            yield x['vis'][k], x['vis'][(k + 1) % n], x['pts'][k], x['pts'][(k + 1) % n]

    # Surfaces: faces of one room that touch and face the same way within PLANE_DOT (a polygon side whose corners
    # were rounded to whole units is a few faces a fraction of a degree apart: one wall to the eye).
    parent = list(range(len(faces)))

    def root(k):
        while parent[k] != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k
    touching = defaultdict(list)
    for k, x in enumerate(faces):
        for vi in x['vis']:
            touching[(x['f']['room'], vi)].append(k)
    for ks in touching.values():
        for a in ks:
            for b in ks:
                if a < b and root(a) != root(b):
                    na, nb = faces[a]['f']['plane_normal'], faces[b]['f']['plane_normal']
                    if sum(p * q for p, q in zip(na, nb)) / 65536 ** 2 >= PLANE_DOT:
                        parent[root(a)] = root(b)
    by_plane = defaultdict(list)
    for k, x in enumerate(faces):
        by_plane[(x['f']['room'], root(k))].append(x)

    # Faces by their edges (vertex pairs), to follow a picture round the shallow corners of a curved wall.
    by_edge = defaultdict(list)
    for x in faces:
        n = len(x['vis'])
        for k in range(n):
            by_edge[(x['f']['room'], frozenset((x['vis'][k], x['vis'][(k + 1) % n])))].append(x)

    def wraps(x, va, vb):
        """The picture of face x runs on over its edge va-vb onto a face of the same texture round a shallow corner."""
        for y in by_edge[(x['f']['room'], frozenset((va, vb)))]:
            if y is x or y['tex'] != x['tex']:
                continue
            na, nb = x['f']['plane_normal'], y['f']['plane_normal']
            if sum(p * q for p, q in zip(na, nb)) / 65536 ** 2 < CURVE_DOT:
                continue
            pu, pv = per[x['tex']]
            if all(off(x['uv'][v][0] - y['uv'][v][0], pu) <= TOL and off(x['uv'][v][1] - y['uv'][v][1], pv) <= TOL
                   for v in (va, vb)):
                return True
        return False

    def at_line(x, va, vb):
        """The edge va-vb of upright face x is also an edge of a floor, ceiling or level top (the room's floor or
        ceiling line)."""
        return any(y['f']['plane_normal'][2] != 0 for y in by_edge[(x['f']['room'], frozenset((va, vb)))])

    out = {'fails': [], 'ends': [], 'organic_ends': 0, 'joins': [], 'line_ends': 0, 'narrow_ends': 0, 'spots': []}
    for (room, plane), group in by_plane.items():
        rname = group[0]['room']
        normal = group[0]['f']['plane_normal']
        for x in group:
            x['pts'] = [to_2d(normal, V[vi]) for vi in x['vis']]
        # 1. phase.
        at = defaultdict(list)
        for x in group:
            for vi in x['uv']:
                at[vi].append(x)
        for vi, xs in at.items():
            for a_i in range(len(xs)):
                for b_i in range(a_i + 1, len(xs)):
                    a, b = xs[a_i], xs[b_i]
                    if a['tex'] != b['tex'] or abs(a['density'] - b['density']) > 0.03 * max(a['density'],
                                                                                               b['density']):
                        continue
                    pu, pv = per[a['tex']]
                    du = a['uv'][vi][0] - b['uv'][vi][0]
                    dv = a['uv'][vi][1] - b['uv'][vi][1]
                    if off(du, pu) > TOL or off(dv, pv) > TOL:
                        out['fails'].append((rname, 'phase', a['tex'], tuple(V[vi]), (du % pu, dv % pv)))

        # Connected same-texture pieces (shared vertex or touching edge) in this plane.
        parent = list(range(len(group)))

        def find(k):
            while parent[k] != k:
                parent[k] = parent[parent[k]]
                k = parent[k]
            return k
        owner = {}
        for k, x in enumerate(group):
            for vi in x['uv']:
                j = owner.setdefault((x['tex'], vi), k)
                parent[find(k)] = find(j)
        runs = defaultdict(list)
        for k, x in enumerate(group):
            runs[find(k)].append(x)
        for run in runs.values():
            us = [uv[0] for x in run for uv in x['uv'].values()]
            vs = [uv[1] for x in run for uv in x['uv'].values()]
            for x in run:
                # The run's extent in map units (texels times the texel size): a strip under GRID across is a member.
                x['extent'] = ((max(us) - min(us)) / max(x['density'], 1e-6), (max(vs) - min(vs)) / max(x['density'],
                                                                                                    1e-6))

        walls = [x for x in group if x['wall']]
        if not walls:
            continue
        others = [(x, list(edges(x))) for x in walls]

        def beyond(run_ids, p0, p1):
            """What lies beyond an edge of a run in its plane: 'structural' when structural faces cover it all."""
            ln = math.dist(p0, p1)
            covered = 0.0
            for x, es in others:
                if x['i'] in run_ids or x['tex'] not in STRUCTURAL:
                    continue
                for _, _, q0, q1 in es:
                    covered += overlap(p0, p1, q0, q1)
            return covered >= ln - 2

        def continued(run_ids, p0, p1):
            """Some face of the plane lies beyond the edge p0-p1 (else the wall ends there: its foot or top)."""
            return any(overlap(p0, p1, q0, q1) > 1 for x, es in others if x['i'] not in run_ids
                       for _, _, q0, q1 in es)

        # 3. run ends.
        for run in runs.values():
            if not run[0]['wall']:
                continue
            tex = run[0]['tex']
            if tex in SPECIAL:
                continue
            pu, pv = per[tex]
            mu, mv = module(tex, (pu, pv))
            us = [uv[0] for x in run for uv in x['uv'].values()]
            vs = [uv[1] for x in run for uv in x['uv'].values()]
            narrow_u = max(us) - min(us) < pu and tex in STRUCTURAL
            narrow_v = max(vs) - min(vs) < pv and tex in STRUCTURAL
            ids = {x['i'] for x in run}
            bad = []
            for axis, narrow, m, ends in ((0, narrow_u, mu, (min(us), max(us))), (1, narrow_v, mv, (min(vs), max(vs)))):
                if narrow:
                    continue
                if m and tex not in ORGANIC and ends[1] - ends[0] < m - TOL:
                    # Narrower than one tile module (a step's riser, a sliver): it cannot hold a whole tile.
                    out['narrow_ends'] += sum(1 for val in ends if off(val, m) > TOL)
                    continue
                for which, val in zip(('0', '1'), ends):
                    if tex in ORGANIC:
                        if off(val, pu if axis == 0 else pv) > TOL:
                            out['organic_ends'] += 1
                        continue
                    if not m or off(val, m) <= TOL:
                        continue
                    lines = [(x, va, vb, p0, p1) for x in run for va, vb, p0, p1 in edges(x)
                             if abs(x['uv'][va][axis] - val) <= TOL and abs(x['uv'][vb][axis] - val) <= TOL]
                    if lines and all(beyond(ids, p0, p1) or wraps(x, va, vb) for x, va, vb, p0, p1 in lines):
                        continue
                    if axis == 1 and lines and all(at_line(x, va, vb) or not continued(ids, p0, p1)
                                                   for x, va, vb, p0, p1 in lines):
                        out['line_ends'] += 1        # cut at the room's ceiling or floor line
                        continue
                    if axis == 1 and not lines:
                        # A raking wall's foot or top: the extreme is a corner of slanting edges; they lie on the
                        # sloping floor or ceiling.
                        slant = [(x, va, vb) for x in run for va, vb, p0, p1 in edges(x)
                                 if abs(x['uv'][va][1] - val) <= TOL or abs(x['uv'][vb][1] - val) <= TOL]
                        if slant and all(at_line(x, va, vb) or not continued(ids, x['pts'][x['vis'].index(va)],
                                                                             x['pts'][x['vis'].index(vb)])
                                         for x, va, vb in slant if x['uv'][va][1] != x['uv'][vb][1]):
                            out['line_ends'] += 1
                            continue
                    what = 'open' if not any(continued(ids, p0, p1) for x, va, vb, p0, p1 in lines) else 'meets'
                    bad.append(f"{'uv'[axis]}{which}+{val % m}:{what}")
            if bad:
                p = V[run[0]['vis'][0]]
                out['ends'].append((run[0]['room'], tex, tuple(p), f'{max(us) - min(us)}x{max(vs) - min(vs)}',
                                    ' '.join(bad)))
                pts = [V[vi] for x in run for vi in x['vis']]
                out['spots'].append({'room': run[0]['room'], 'what': 'end', 'texture': tex, 'corner': list(p),
                                     'at': [round(sum(c[k] for c in pts) / len(pts)) for k in range(3)],
                                     'low': min(c[2] for c in pts), 'normal': run[0]['f']['plane_normal']})

        # 4. joins of two non-structural textures, once per shared edge.
        plain = [(x, es) for x, es in others if x['tex'] not in STRUCTURAL and x['tex'] not in SPECIAL]
        for a_i in range(len(plain)):
            a, ea = plain[a_i]
            for b_i in range(a_i + 1, len(plain)):
                b, eb = plain[b_i]
                if a['tex'] == b['tex']:
                    continue
                for va, vb, p0, p1 in ea:
                    for wa, wb, q0, q1 in eb:
                        if overlap(p0, p1, q0, q1) <= 1:
                            continue
                        bad = []
                        vertical = abs(a['uv'][va][0] - a['uv'][vb][0]) <= TOL
                        # A strip narrower than a module across the join (a pilaster, a rib, a jamb) is a member
                        # framing the other side: the join is a structural line.
                        if any(x.get('extent', (1e9, 1e9))[0 if vertical else 1] < GRID - 2 for x in (a, b)):
                            continue
                        for x, (s, t) in ((a, (va, vb)), (b, (wa, wb))):
                            if x['tex'] in ORGANIC:
                                continue
                            pu, pv = per[x['tex']]
                            mu, mv = module(x['tex'], (pu, pv))
                            (u0, v0), (u1, v1) = x['uv'][s], x['uv'][t]
                            if abs(u0 - u1) <= TOL and mu and off(u0, mu) > TOL:
                                bad.append(f"{x['tex']}@u{u0 % mu}")
                            elif abs(v0 - v1) <= TOL and mv and off(v0, mv) > TOL:
                                bad.append(f"{x['tex']}@v{v0 % mv}")
                        if bad:
                            out['joins'].append((a['room'], f"{a['tex']}|{b['tex']}", tuple(V[va]), ' '.join(bad)))
                            out['spots'].append({'room': a['room'], 'what': 'join', 'texture': f"{a['tex']}|{b['tex']}",
                                                 'corner': list(V[va]),
                                                 'at': [round((V[va][k] + V[vb][k]) / 2) for k in range(3)],
                                                 'low': min(V[va][2], V[vb][2]), 'normal': a['f']['plane_normal']})
    def continues_base(piece, base):
        """A decal (a lamp mount cut from the hull's tile) continues the picture of its base texture at every corner
        it shares with a face of that texture, and shares at least two."""
        shared = 0
        for x in piece:
            for vi, (u, v) in x['uv'].items():
                for y in touching.get((x['f']['room'], vi), []):
                    y = faces[y]
                    if y['tex'] != base:
                        continue
                    bu, bv = y['uv'][vi]
                    pu, pv = per[base]
                    if off(u - bu, pu) > TOL or off(v - bv, pv) > TOL:
                        return False
                    shared += 1
        return shared >= 2

    # 2. special pieces whole, with the faces of the picture they touch in their plane (a two-leaf door's halves are
    # two movers that share no corner).
    by_exact = defaultdict(list)
    for x in faces:
        if x['tex'] in SPECIAL:
            by_exact[(x['f']['room'], x['plane'])].append(x)
    for (room, plane), group in by_exact.items():
        rname = group[0]['room']
        normal = group[0]['f']['plane_normal']
        for x in group:
            x['pts'] = [to_2d(normal, V[vi]) for vi in x['vis']]
        specials = group
        if specials:
            sp = list(range(len(specials)))

            def sfind(k):
                while sp[k] != k:
                    sp[k] = sp[sp[k]]
                    k = sp[k]
                return k
            for a_i in range(len(specials)):
                for b_i in range(a_i + 1, len(specials)):
                    a, b = specials[a_i], specials[b_i]
                    if a['tex'] == b['tex'] and any(overlap(p0, p1, q0, q1) > 1 for _, _, p0, p1 in edges(a)
                                                    for _, _, q0, q1 in edges(b)):
                        sp[sfind(a_i)] = sfind(b_i)
            pieces = defaultdict(list)
            for k, x in enumerate(specials):
                pieces[sfind(k)].append(x)
            for piece in pieces.values():
                tex = piece[0]['tex']
                pu, pv = per[tex]
                if tex in DECAL and continues_base(piece, DECAL[tex]):
                    continue
                us = [u for x in piece for u, _ in x['uv'].values()]
                vs = [v for x in piece for _, v in x['uv'].values()]
                if tex in PICTURE:
                    # Whole when it holds the picture's rectangle, or none of it (the tile's plain rim).
                    u0, v0, u1, v1 = PICTURE[tex]
                    lo_u, lo_v = min(us) - (min(us) // pu) * pu, min(vs) - (min(vs) // pv) * pv
                    hi_u, hi_v = lo_u + max(us) - min(us), lo_v + max(vs) - min(vs)
                    holds = lo_u <= u0 + TOL and hi_u >= u1 - TOL and lo_v <= v0 + TOL and hi_v >= v1 - TOL
                    misses = hi_u <= u0 + TOL or lo_u >= u1 - TOL or hi_v <= v0 + TOL or lo_v >= v1 - TOL
                    if not (holds or misses):
                        out['fails'].append((rname, 'special cut', tex, tuple(V[piece[0]['vis'][0]]),
                                             (min(us), max(us), min(vs), max(vs))))
                    continue
                if off(min(us), pu) > TOL or off(max(us), pu) > TOL or off(min(vs), pv) > TOL \
                        or off(max(vs), pv) > TOL or max(us) - min(us) < pu - TOL or max(vs) - min(vs) < pv - TOL:
                    out['fails'].append((rname, 'special cut', tex, tuple(V[piece[0]['vis'][0]]),
                                         (min(us), max(us), min(vs), max(vs))))

    return out


def allowed(rows, allow, check):
    keep, ok = [], []
    for row in rows:
        tex = row[2] if check == 'special' else row[1]
        hit = (check != 'special' or row[1] == 'special cut') and any(
            a['room'] == row[0] and a.get('check', 'ends') == check
            and (a.get('texture') is None or a['texture'] in tex.split('|'))
            and ('at' not in a or any(max(abs(c - d) for c, d in zip(p, row[2])) <= 2 for p in a['at']))
            for a in allow)
        (ok if hit else keep).append(row)
    return keep, ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('map', nargs='?', help='installed map file name (hh_d07.blv)')
    ap.add_argument('--file', help='a BLV anywhere (a scratch build) instead of the installed map')
    ap.add_argument('--key', help='the map project key (d07) for its ids.lock.yml and seams_allow.yml')
    ap.add_argument('--root', type=Path, default=ROOT)
    ap.add_argument('--studio', type=Path, default=REPO / 'openyamm-studio/build-hesper/oymap')
    ap.add_argument('--room', help='only this room id (room:...)')
    ap.add_argument('--list', type=int, default=30, help='lines listed per check')
    ap.add_argument('--strict', action='store_true')
    ap.add_argument('--json', action='store_true', help='one summary line of counts as JSON')
    ap.add_argument('--spots', type=Path, help='write the unlisted ends and joins as JSON (tools/seam_closeups.py)')
    args = ap.parse_args()
    if not args.map and not args.file:
        ap.error('a map name or --file')

    mesh, path = load(args)
    key = args.key or path.name.split('.')[0][3:]
    lock = PROJECT / 'maps' / key / 'ids.lock.yml'
    sectors = {}
    if lock.exists():
        sectors = {v: k for k, v in ((yaml.safe_load(lock.read_text()) or {}).get('sectors') or {}).items()}
    allow_file = PROJECT / 'maps' / key / 'seams_allow.yml'
    allow = (yaml.safe_load(allow_file.read_text()) or []) if allow_file.exists() else []
    name = lambda r: sectors.get(r, f'sector {r}')  # noqa: E731
    per = periods(args.root)
    res = analyse(mesh, per, name, args.room)
    fails, fails_ok = allowed(res['fails'], allow, 'special')
    res['fails'] = [f for f in res['fails'] if f[1] != 'special cut'] + [f for f in fails if f[1] == 'special cut']
    ends, ends_ok = allowed(res['ends'], allow, 'ends')
    joins, joins_ok = allowed(res['joins'], allow, 'joins')
    if args.spots:
        listed = {(r[0], r[1]) for r in ends_ok} | {(r[0], r[1]) for r in joins_ok}
        args.spots.write_text(json.dumps([x for x in res['spots'] if (x['room'], x['texture']) not in listed]))
    summary = {'map': path.name, 'fail': len(res['fails']), 'special_allowed': len(fails_ok),
               'line_ends': res['line_ends'], 'narrow_ends': res['narrow_ends'], 'ends': len(ends), 'ends_allowed': len(ends_ok),
               'joins': len(joins), 'joins_allowed': len(joins_ok), 'organic_ends': res['organic_ends']}
    if args.json:
        print(json.dumps(summary))
    else:
        print(f"{path.name}: FAIL {summary['fail']}, part-tile ends {summary['ends']} (+{len(ends_ok)} allowed), "
              f"mid-pattern joins {summary['joins']} (+{len(joins_ok)} allowed); listed apart: courses cut at the "
              f"ceiling/floor line {res['line_ends']}, strips narrower than a module {res['narrow_ends']}, organic "
              f"cuts {res['organic_ends']}")
        print(f"FAIL phase/special: {len(res['fails'])}")
        for row in res['fails'][:args.list]:
            print('  ', *row)
        rooms = defaultdict(int)
        for row in ends:
            rooms[row[0]] += 1
        print(f'run ends off the tile module, not on a structural line: {len(ends)}')
        print('   by room:', ', '.join(f'{r} {n}' for r, n in sorted(rooms.items(), key=lambda t: -t[1])))
        for row in ends[:args.list]:
            print('  ', *row)
        print(f'mid-pattern joins of patterned textures: {len(joins)}')
        for row in joins[:args.list]:
            print('  ', *row)
        if ends_ok or joins_ok or fails_ok:
            print('allowed (seams_allow.yml):', ', '.join(f"{a['room']} {a.get('texture', '*')} {a.get('check')}: "
                                                         f"{a.get('why', '')}" for a in allow))
    sys.exit(1 if args.strict and (res['fails'] or ends or joins) else 0)


if __name__ == '__main__':
    main()
