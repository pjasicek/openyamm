"""Lane P's landmark hook for Kore's maps (P.md section 5; PLAN.md section 7: `maps/<key>/landmarks_p.py`, which
lane P writes and lanes O and D call). It swaps the map lane's stand-in shells for lane P's structure GLBs
(kore_structures.py), keeping each shell's id (lane O's `deck.py` conventions, 2026-12-05):

| Shell (lane O's `deck.py`) | Becomes |
| --- | --- |
| `thing:hull_<side><n>` (`hull_shell`: a Studio wall whose line lies `thickness / 2` behind the face line) | `kr_hull_wall` (six cells) or `kr_hull_wall_c<n>` (one to five) with its face on the face line, facing the map's middle; per side a `kr_hull_wall_rib` every eight cells (`thing:hull_<side>_rib<n>`), and an end cap (`thing:hull_<side>_end_a/b`) where a run stops with no other wall across its end |
| an id with `hedge` (`hedge`: one Studio wall 512 long) | `kr_hedge_wall`, or `kr_hedge_wall_thin` when the id has `thin` or the title is `A thin hedge`, centred on the line |
| an id with `terrace_rail` or `rail` and `kind: wall` | `kr_terrace_rail_l<length>` modules (256 to 1,536, 64 apart; `_ns` on north-south lines, bars 8 lower) end to end along each segment, each with its post at the start and open bars ending in the next post, and a `kr_terrace_rail_post` closing each run unless another post stands there; with `top: follow` (the ramp) one-cell modules, level or sloped (`kr_terrace_rail_s<drop>`, the nearest to the land's fall), turned downhill and stood on the land at their middle (needs the generator's `gz(cell)`). All rail shells are placed together, so corners share one post and no two bars or posts lie in one plane |
| `thing:lm_fall_panel` or `thing:fall_panel` with an `at` | `kr_fall_panel` with its middle there, its underside 7,168 over the land |
| `thing:lm_<name>` or `thing:lm_<name>_<n>` with an `at` (and `turn`), `<name>` one of `halt`, `glasshouse_s`, `glasshouse_l`, `glasshouse_pane`, `ice_block`, `lift_door_frame` | its `kr_<name>`, its origin (bottom centre) at `at`, its front (door) toward the turn's south; a small glasshouse also brings its nine panes (`<id>_pane1` to `_pane9`), `fog` in the id or `variant: fog` fogs its glass; a shell with `effects` on a house with a door mesh gets `click: [door]` |
| `thing:lm_first_tree` (wave 2) | `kr_first_tree_trunk` (origin on the hilltop, raise from its lowest root) and `<id>_crown` (`kr_first_tree_crown`, ethereal); the crown's box decoration `thing:first_tree_crown` is dropped |
| `thing:lm_apiary_spire_<n>` | `kr_apiary_spire`, or `kr_apiary_spire_door` for `_2` / `variant: door` / a shell with `into` or `effects`; two wax caps `<id>_cap1`, `_cap2` each |
| `thing:lock_wall_<n|s><k>`, `thing:lm_lock_gate` | `kr_lock_wall` / `_c<n>` / `_c<n>h` by the length in half cells; the gate house and its leaves `<id>_door` (the shell's click and words) |
| a north hull module with `variant: aqueduct` centred on `gen.AQUEDUCT` | `kr_hull_wall_aqueduct` and the arcade `thing:lm_aqueduct`, `thing:lm_aqueduct_pier`, `thing:lm_aqueduct_fallen` (hidden); else lane O's shell |
| `thing:lm_aviary_dome` | `kr_aviary_dome` and its glazing `<id>_glass` (translucent) |

Hull pieces keep their foot at `gen.shell_top(id) - 4,096` when the generator has `shell_top` and `gz` (a shelf
against the wall no longer lifts them). The shell's `effects`, `title` and `hint` are kept. Anything else passes through. A swap makes the map lane
rebuild and rebake (rule 11): lane P announces finished structures in its state file before a map's bake.
The map's own `landmarks_p.py` is two lines: import this file, return `apply(things, gen)`.
"""
import math
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kore_structures as ks  # noqa: E402

AQUEDUCT_GLB = 'kr_hull_wall_aqueduct.glb'   # wave 2 (P_INVENTORY.md 1)
RIB_EVERY = 8.0   # cells (outdoor.md, the edge tables: "a rib every eight cells")
CELL = 512.0


def _row_for(glb):
    stem = re.sub(r'(_(c\d|h|s\d+|l\d+|post))?(_ns)?\.glb$', '.glb', glb)
    r = dict(next(x for x in ks.ROWS if x['glb'] == stem))
    r['glb'] = glb
    return r


def _lm_row(tid):
    """The registry row of a landmark shell `thing:lm_<name>` or `thing:lm_<name>_<n>` (wave 1: the halt, the
    glasshouses and their panes, the ice block, the lift door frame), or None."""
    if not tid.startswith('thing:lm_'):
        return None
    stem = re.sub(r'_\d+$', '', tid)
    r = next((dict(r) for r in ks.ROWS if r['id'] == stem and r['id'] not in GENERIC_SKIP), None)
    if r is not None and not (ks.OUT / r['glb']).exists():
        return None        # not built yet (wave 2's structures): lane O's shell stands in
    return r


GENERIC_SKIP = ('thing:lm_hull_wall', 'thing:lm_hull_wall_end_l', 'thing:lm_hull_wall_end_r', 'thing:lm_hull_wall_rib',
                'thing:lm_terrace_rail', 'thing:lm_hedge_wall', 'thing:lm_hedge_wall_thin', 'thing:lm_fall_panel')


def _keep(shell, s):
    for key in ('effects', 'hint', 'title'):
        if shell.get(key):
            s[key] = shell[key]
    return s


def _side_toward(a, b, middle):
    """The compass side a line's face looks toward: the side of it the map's middle lies on (cells, y south)."""
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    if abs(b[0] - a[0]) < abs(b[1] - a[1]):
        return 'e' if middle[0] > mx else 'w'
    return 's' if middle[1] > my else 'n'


STEP = {'e': (1, 0), 'w': (-1, 0), 's': (0, 1), 'n': (0, -1)}   # cells, y south


WALL_H = 4096.0
SKIRT = 512.0


def _foot_raise(gen, sid, at, wall_h=None, skirt=None):
    """The raise that puts a hull piece's foot (z 0) at the shell's top minus the wall's height, whatever the land
    under the piece's middle (lane O, 2026-12-05: a shelf against the wall would lift a module 1,792), when the map's
    generator says the top (`shell_top(id)`) and the land (`gz(cell)`); else the skirt's raise."""
    wall_h = WALL_H if wall_h is None else wall_h
    skirt = SKIRT if skirt is None else skirt
    if hasattr(gen, 'shell_top') and hasattr(gen, 'gz'):
        return int(round(gen.shell_top(sid) - wall_h - skirt - gen.gz(tuple(at))))
    return -int(skirt)


def _hull(shell, middle, base, gen=None, glb=None):
    (ax, ay), (bx, by) = shell['line'][0], shell['line'][-1]
    side = shell.get('face') or _side_toward((ax, ay), (bx, by), middle)
    off = float(shell.get('thickness', 0)) / 2 / CELL
    dx, dy = STEP[side]
    a, b = (ax + dx * off, ay + dy * off), (bx + dx * off, by + dy * off)
    cells = max(1, min(6, round(math.hypot(b[0] - a[0], b[1] - a[1]))))
    ns = '_ns' if side in ('e', 'w') else ''   # north-south lines: their ledges 4 lower, so corners share no plane
    r = _row_for(('kr_hull_wall' if cells == 6 else f'kr_hull_wall_c{cells}') + ns + '.glb') if glb is None else \
        dict(next(x for x in ks.ROWS if x['glb'] == glb))
    turn = ks.facing_turn(side)
    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    s = _keep(shell, ks.structure(r, ks.at_for_origin(r, mid, turn), turn, base=base, sid=shell['id']))
    s['raise'] = _foot_raise(gen, shell['id'], s['at'])
    return s, (side, a, b, shell['id'])


def _nearest_shell(spans, t):
    return min(spans, key=lambda s: 0 if s[0] <= t <= s[1] else min(abs(t - s[0]), abs(t - s[1])))[2]


def _ribs(faces, base, gen=None):
    """A rib every eight cells along each side's run of face lines (the runs' union per side)."""
    rib = ks.by_id('thing:lm_hull_wall_rib')
    out = []
    by_side = {}
    for side, a, b, sid in faces:
        along = 1 if side in ('e', 'w') else 0
        line = a[1 - along]
        lo, hi = sorted((a[along], b[along]))
        by_side.setdefault((side, round(line * 64) / 64), []).append((lo, hi, sid))
    for (side, line), spans in sorted(by_side.items()):
        lo, hi = min(s[0] for s in spans), max(s[1] for s in spans)
        turn = ks.facing_turn(side)
        n = 0
        t = lo + RIB_EVERY / 2
        while t < hi - 1.0:
            if any(s0 <= t <= s1 for s0, s1, _ in spans):
                n += 1
                cell = (line, t) if side in ('e', 'w') else (t, line)
                wall_side = {'e': 'w', 'w': 'e', 's': 'n', 'n': 's'}[side]
                r = ks.structure(rib, ks.at_for_origin(rib, cell, turn), turn, base=base,
                                 sid=f'thing:hull_{wall_side}_rib{n}')
                r['raise'] = _foot_raise(gen, _nearest_shell(spans, t), r['at'])
                out.append(r)
            t += RIB_EVERY
    return out


def _caps(faces, base, gen=None, closers=()):
    """End caps where a side's run of face lines ends with no other wall's face line across it (a deck's corners
    close themselves; a run that stops in the open takes kr_hull_wall_end_l / _r)."""
    out = []
    groups = {}
    for side, a, b, sid in faces:
        along = 1 if side in ('e', 'w') else 0
        line = a[1 - along]
        lo, hi = sorted((a[along], b[along]))
        groups.setdefault((side, round(line * 64) / 64), []).append((lo, hi, sid))
    lines = [(side, line) for side, line in groups] + list(closers)   # the Season Lock's lines close runs too
    for (side, line), spans in sorted(groups.items()):
        along = 1 if side in ('e', 'w') else 0
        turn = ks.facing_turn(side)
        t = math.radians(turn)
        plus = (math.cos(t), math.sin(t))[along]      # model +x along the run's axis (cells)
        for end, sign in ((min(s[0] for s in spans), -1), (max(s[1] for s in spans), 1)):
            closed = any(abs(other_line - end) <= 1.5 for other_side, other_line in lines
                         if (other_side in ('e', 'w')) != (side in ('e', 'w')))
            if closed:
                continue
            cap = ks.by_id('thing:lm_hull_wall_end_r' if sign * plus > 0 else 'thing:lm_hull_wall_end_l')
            cell = (line, end) if along == 1 else (end, line)
            wall_side = {'e': 'w', 'w': 'e', 's': 'n', 'n': 's'}[side]
            c = ks.structure(cap, ks.at_for_origin(cap, cell, turn), turn, base=base,
                             sid=f"thing:hull_{wall_side}_end_{'a' if sign < 0 else 'b'}")
            c['raise'] = _foot_raise(gen, _nearest_shell(spans, end), c['at'])
            out.append(c)
    return out


def _hedge(shell, base):
    (ax, ay), (bx, by) = shell['line'][0], shell['line'][-1]
    thin = 'thin' in shell['id'].split(':', 1)[-1] or shell.get('title') == 'A thin hedge'
    turn = 0 if abs(bx - ax) >= abs(by - ay) else 90
    r = dict(ks.by_id('thing:lm_hedge_wall_thin' if thin else 'thing:lm_hedge_wall'))
    if turn == 90:   # the north-south variant: its flat top 8 lower, so crossing tops never share a plane
        r['glb'] = r['glb'].replace('.glb', '_ns.glb')
    mid = ((ax + bx) / 2, (ay + by) / 2)
    return _keep(shell, ks.structure(r, ks.at_for_origin(r, mid, turn), turn, base=base, sid=shell['id']))


SLOPES = list(range(32, 257, 32))   # kr_terrace_rail_s<drop>: the drop over one cell (512)
POST_MERGE = 0.3                     # cells: a run's closing post this near another post is left out


def _ns(a, b):
    """A line running more north-south than east-west takes the modules whose bars sit 8 lower."""
    return abs(b[1] - a[1]) > abs(b[0] - a[0])


def _lengths(total_units):
    """Module lengths (64 apart, 256 to 1,536) whose sum lies within 32 of the run's length, so the last bar ends
    inside the closing post (128 square). Bars of north-south and east-west lines meeting in a corner post may cross
    inside it but never share a plane (the _ns bars sit 8 lower)."""
    want = total_units
    if want < 192:
        return []
    n = max(1, math.ceil(want / 1536))
    out = [1536] * (n - 1) + [int(round((want - 1536 * (n - 1)) / 64) * 64)]
    if out[-1] < 256 and n > 1:
        rest = want - 1536 * (n - 2)
        out[-2:] = [int(round((rest - 256) / 64) * 64), 256]
    return [max(256, x) for x in out]


def _rail_runs(shell, gen):
    """The modules of one rail shell, before posts are merged: [(glb, origin cell, turn, raise or None, start
    post cell)] and the run ends [(cell, follow)] that want a closing post."""
    mods, ends = [], []
    follow = shell.get('top') == 'follow' and gen is not None and hasattr(gen, 'gz')
    pts = [tuple(q) for q in shell['line']]
    for a, b in zip(pts, pts[1:]):
        total = math.hypot(b[0] - a[0], b[1] - a[1])
        if total < 1e-6:
            continue
        ux, uy = (b[0] - a[0]) / total, (b[1] - a[1]) / total
        ns = _ns(a, b)
        if follow:
            # Modules point downhill along the whole segment (reversed when it climbs), each with its post at its
            # start; a stretch that climbs against the run takes the level module.
            if gen.gz(b) > gen.gz(a):
                a, b, ux, uy = b, a, -ux, -uy
            n = max(1, int(round(total)))
            step = total / n
            turn = round(math.degrees(math.atan2(uy, ux)))
            for i in range(n):
                p0 = (a[0] + ux * step * i, a[1] + uy * step * i)
                p1 = (a[0] + ux * step * (i + 1), a[1] + uy * step * (i + 1))
                fall = (gen.gz(p0) - gen.gz(p1)) / step     # per cell of length, positive downhill
                drop = min(SLOPES, key=lambda d: abs(d - fall)) if fall >= 16 else 0
                glb = f'kr_terrace_rail_s{drop}' + ('_ns' if ns else '') + '.glb'
                mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
                mods.append((glb, mid, turn, int(round(ks.glb_box(glb)[0][2])), p0))
            ends.append((b, True))
        else:
            turn = round(math.degrees(math.atan2(uy, ux)))
            pos = 0.0
            for length in _lengths(total * CELL):
                glb = f'kr_terrace_rail_l{length}' + ('_ns' if ns else '') + '.glb'
                mid_u = pos + length / 2
                mid = (a[0] + ux * mid_u / CELL, a[1] + uy * mid_u / CELL)
                start = (a[0] + ux * pos / CELL, a[1] + uy * pos / CELL)
                mods.append((glb, mid, turn, None, start))
                pos += length
            ends.append((b, False))
    return mods, ends


def _rails_all(shells, base, gen):
    """Every rail shell of the map at once (stint 2): modules with their post at the start and open bars, so
    neighbours never overlap; one closing post where a run ends, left out where another post already stands
    (a corner or a run's start), so no two posts lie on each other."""
    out = []
    runs = [(sh,) + _rail_runs(sh, gen) for sh in shells]
    posts = [m[4] for _, mods, _ in runs for m in mods]
    for shell, mods, ends in runs:
        for k, (glb, mid, turn, rise, _) in enumerate(mods, 1):
            r = _row_for(glb)
            s = _keep(shell, ks.structure(r, ks.at_for_origin(r, mid, turn), turn, base=base,
                                          sid=f"{shell['id']}_{k}"))
            if rise is not None:
                s['raise'] = rise
            out.append(s)
        n = 0
        for cell, follow in ends:
            if any(math.hypot(cell[0] - q[0], cell[1] - q[1]) < POST_MERGE for q in posts):
                continue
            posts.append(cell)
            r = _row_for('kr_terrace_rail_post.glb')
            n += 1
            s = _keep(shell, ks.structure(r, ks.at_for_origin(r, cell, 0), 0, base=base,
                                          sid=f"{shell['id']}_post{n}"))
            if follow:
                s['raise'] = int(round(ks.glb_box('kr_terrace_rail_post.glb')[0][2]))
            out.append(s)
    return out


# Structures whose faces draw see-through (Studio's `translucent: true`): the breakable pane, the Fall's ice block.
SEE_THROUGH = ('thing:lm_glasshouse_pane', 'thing:lm_ice_block')


def _panes(shell, r, turn, base, fog):
    """The breakable panes of a glasshouse with `slots` (kore_structures.SMALL_SLOTS): one kr_glasshouse_pane a
    slot, ids `<shell id>_pane<k>`, turned with the house, the glass facing out of its wall."""
    if not r.get('slots'):
        return []
    pane = ks.by_id('thing:lm_glasshouse_pane')
    a = -math.radians(turn)
    out = []
    for k, (x, y, side) in enumerate(r['slots'], start=1):
        cx = shell['at'][0] + (x * math.cos(a) - y * math.sin(a)) / ks.CELL
        cy = shell['at'][1] - (x * math.sin(a) + y * math.cos(a)) / ks.CELL
        pturn = ks.norm_turn(turn + ks.facing_turn('e' if side > 0 else 'w'))
        s = ks.structure(pane, ks.at_for_origin(pane, (cx, cy), pturn), pturn, base=base, sid=f"{shell['id']}_pane{k}",
                         extra={'translucent': True})
        if fog:
            s.setdefault('textures', {})['kr_ghpane'] = 'kr_ghfog'
        out.append(s)
    return out


# ---------------------------------------------------------------------------------------------------- wave 2
LOCK_H, LOCK_SKIRT = 3072.0, 512.0


def _wall_frame(shell, middle):
    """A wall shell's face line (lane O's `hull_shell`: the line `thickness / 2` behind the face), the side it faces,
    its middle on the face line and the length in cells."""
    (ax, ay), (bx, by) = shell['line'][0], shell['line'][-1]
    side = shell.get('face') or _side_toward((ax, ay), (bx, by), middle)
    off = float(shell.get('thickness', 0)) / 2 / CELL
    dx, dy = STEP[side]
    a, b = (ax + dx * off, ay + dy * off), (bx + dx * off, by + dy * off)
    return side, a, b, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), math.hypot(b[0] - a[0], b[1] - a[1])


def _closer(shell, middle):
    """A wall shell's (side, face line) as _caps groups them: where a hull run ends against it, no end cap (lane O's
    round 2b: the south run's cap lay back to back with the Season Lock's last module)."""
    side, a, b, mid, length = _wall_frame(shell, middle)
    along = 1 if side in ('e', 'w') else 0
    return (side, round(a[1 - along] * 64) / 64)


def _lock(shell, middle, base, gen=None):
    """A Season Lock wall module (lane O's `thing:lock_wall_<n|s><k>`): kr_lock_wall (six cells), _c1 to _c5 or _c5h
    (5.5) by the length in half cells, its face on the face line, its foot the shell's top less 3,072."""
    side, a, b, mid, length = _wall_frame(shell, middle)
    halves = max(2, min(12, int(round(length * 2))))
    glb = 'kr_lock_wall.glb' if halves == 12 else f"kr_lock_wall_c{halves // 2}{'h' if halves % 2 else ''}.glb"
    if not (ks.OUT / glb).exists():
        return shell
    r = dict(ks.by_id('thing:lm_lock_wall'), glb=glb)
    turn = ks.facing_turn(side)
    s = _keep(shell, ks.structure(r, ks.at_for_origin(r, mid, turn), turn, base=base, sid=shell['id']))
    s['raise'] = _foot_raise(gen, shell['id'], s['at'], LOCK_H, LOCK_SKIRT)
    return s


def _lock_gate(shell, middle, base, gen=None):
    """The Season Lock's gate house over lane O's `thing:lm_lock_gate` (six cells, the gate in its middle) and its
    leaves `<id>_door`, a structure of their own (the shell's click and words go to the leaves)."""
    side, a, b, mid, length = _wall_frame(shell, middle)
    r = ks.by_id('thing:lm_lock_gate')
    d = ks.by_id('thing:lm_lock_gate_door')
    if not (ks.OUT / r['glb']).exists():
        return [shell]
    turn = ks.facing_turn(side)
    g = ks.structure(r, ks.at_for_origin(r, mid, turn), turn, base=base, sid=shell['id'])
    g['raise'] = _foot_raise(gen, shell['id'], g['at'], LOCK_H, LOCK_SKIRT)
    door = _keep(shell, ks.structure(d, ks.at_for_origin(d, mid, turn), turn, base=base, sid=shell['id'] + '_door'))
    door['raise'] = g['raise'] + int(LOCK_SKIRT) - 32       # the leaves' foot (z -32) with the house's ground line
    return [g, door]


def _aqueduct(shell, middle, base, gen=None):
    """The north module over the fall with `variant: aqueduct`: when its middle is the fall's cell (gen.AQUEDUCT),
    kr_hull_wall_aqueduct and the arcade (`thing:lm_aqueduct`, `_pier`, `_fallen` hidden); else lane O's shell (its
    modules must be split so one is centred on the fall: lane P's request)."""
    side, a, b, mid, length = _wall_frame(shell, middle)
    fall = getattr(gen, 'AQUEDUCT', None)
    along = 0 if side in ('n', 's') else 1
    if fall is None or abs(mid[along] - fall[along]) > 0.25 or round(length) != 6 \
            or not (ks.OUT / AQUEDUCT_GLB).exists():
        return [shell], None
    s, face = _hull(shell, middle, base, gen, glb=AQUEDUCT_GLB)
    out = [s]
    turn = ks.facing_turn(side)
    raise_ = -384
    if hasattr(gen, 'gz'):
        # the arcade's foot on the land along its front (2.5 cells off the face), the fall's pool left out
        dx, dy = STEP[side]
        ux, uy = (1, 0) if along == 0 else (0, 1)
        samples = sorted(gen.gz((mid[0] + dx * 2.5 + ux * k, mid[1] + dy * 2.5 + uy * k))
                         for k in (-7, -6, -5, -4, 3, 4, 5, 6, 7, 8, 9, 10, 11))
        foot = samples[len(samples) // 2]
        r0 = ks.by_id('thing:lm_aqueduct')
        at = ks.at_for_origin(r0, mid, turn)
        raise_ = int(round(foot - 384 - gen.gz(tuple(at))))
    for rid, extra in (('thing:lm_aqueduct', None), ('thing:lm_aqueduct_pier', None),
                       ('thing:lm_aqueduct_fallen', {'hidden': True})):
        r = ks.by_id(rid)
        if not (ks.OUT / r['glb']).exists():
            continue
        st = ks.structure(r, ks.at_for_origin(r, mid, turn), turn, base=base, sid=rid, extra=extra)
        if hasattr(gen, 'gz'):
            # each part shares the arcade's ground line: its own middle's land differs
            st['raise'] = int(round(raise_ + gen.gz(tuple(ks.at_for_origin(ks.by_id('thing:lm_aqueduct'), mid,
                                                                              turn))) - gen.gz(tuple(st['at']))))
        out.append(st)
    return out, face


def _spire_row(shell, tid):
    """The comb spire for a spire shell: the one with D05's door when the shell says `variant: door`, has an `into` or
    `effects`, or (Firstleaf's shells as they are) is the middle one, `_2`."""
    door = shell.get('variant') == 'door' or shell.get('into') or shell.get('effects') or tid.endswith('_2')
    r = dict(ks.by_id('thing:lm_apiary_spire_door' if door else 'thing:lm_apiary_spire'))
    return r if (ks.OUT / r['glb']).exists() else None


def _caps_on(shell, r, turn, base):
    """The breakable wax caps on a spire's drum facets (row `caps`: facet angle in degrees, model frame, and the
    drum's radius): ids `<shell id>_cap<k>`, each facing out of its facet."""
    if not r.get('caps'):
        return []
    cap = ks.by_id('thing:lm_wax_cap')
    if not (ks.OUT / cap['glb']).exists():
        return []
    a = -math.radians(turn)
    out = []
    for k, (deg, r0) in enumerate(r['caps'], start=1):
        f = r0 * math.cos(math.pi / 12)
        x, y = f * math.cos(math.radians(deg)), f * math.sin(math.radians(deg))
        cx = shell['at'][0] + (x * math.cos(a) - y * math.sin(a)) / ks.CELL
        cy = shell['at'][1] - (x * math.sin(a) + y * math.cos(a)) / ks.CELL
        cturn = ks.norm_turn(turn - (deg + 90.0))
        out.append(ks.structure(cap, ks.at_for_origin(cap, (cx, cy), cturn), cturn, base=base,
                                sid=f"{shell['id']}_cap{k}"))
    return out


def apply(things, gen, base=None, middle=None):
    """Swap the shells in `things` (the sketch's structure list) for lane P's models. `gen`: the map's generator
    module (its HERE is the project folder the GLB paths are written relative to; its SIDE, if any, the terrain
    side in cells). `middle`: the map's middle in cells (default SIDE / 2, SIDE / 2)."""
    base = base or os.environ.get('KR_P_GLB_BASE') or str(getattr(gen, 'HERE', Path.cwd()))
    side = getattr(gen, 'SIDE', 180)
    middle = middle or (side / 2, side / 2)
    panel = ks.by_id('thing:lm_fall_panel')
    out, faces, rails = [], [], []
    crowned = set()
    closers = []      # (side, line) of the Season Lock's walls: a hull run ending at one needs no end cap
    for t in things:
        tid = t.get('id', '')
        wall = t.get('kind') == 'wall' and t.get('line')
        variant = t.get('variant') or getattr(gen, 'SHELLS', {}).get(tid, {}).get('variant')
        if wall and tid.startswith('thing:hull_') and variant == 'aqueduct':
            parts, face = _aqueduct(t, middle, base, gen)   # lane O's shell until a module is centred on the fall
            out.extend(parts)
            if face:
                faces.append(face)
        elif wall and tid.startswith('thing:lock_wall_'):
            out.append(_lock(t, middle, base, gen))
            closers.append(_closer(t, middle))
        elif wall and tid == 'thing:lm_lock_gate':
            out.extend(_lock_gate(t, middle, base, gen))
            closers.append(_closer(t, middle))
        elif wall and (tid.startswith('thing:hull_') or tid.startswith('thing:lm_hull_wall')):
            s, face = _hull(t, middle, base, gen)
            out.append(s)
            faces.append(face)
        elif wall and 'hedge' in tid:
            out.append(_hedge(t, base))
        elif wall and 'rail' in tid:
            rails.append(t)
        elif tid in ('thing:lm_fall_panel', 'thing:fall_panel') and t.get('at'):
            s = ks.structure(panel, ks.at_for_origin(panel, tuple(t['at']), 0), 0, base=base, sid=tid)
            s['raise'] = ks.panel_raise()
            out.append(_keep(t, s))
        elif t.get('at') and tid.startswith('thing:lm_apiary_spire') and _spire_row(t, tid):
            r = _spire_row(t, tid)
            turn = t.get('turn', 0)
            s = _keep(t, ks.structure(r, ks.at_for_origin(r, tuple(t['at']), turn), turn, base=base, sid=tid))
            if r.get('door') and t.get('effects'):
                s['click'] = [r['door']]
            out.append(s)
            out.extend(_caps_on(t, r, turn, base))
        elif t.get('at') and _lm_row(tid):
            r = _lm_row(tid)
            turn = t.get('turn', 0)
            s = _keep(t, ks.structure(r, ks.at_for_origin(r, tuple(t['at']), turn), turn, base=base, sid=tid,
                                      extra={'translucent': True} if tid.startswith(SEE_THROUGH) else None))
            fog = 'fog' in tid or t.get('variant') == 'fog'
            if fog and 'glasshouse' in tid:
                s.setdefault('textures', {})['kr_ghpane'] = 'kr_ghfog'
            if r.get('door') and t.get('effects'):
                s['click'] = [r['door']]
            out.append(s)
            if r.get('glass') and (ks.OUT / r['glass']).exists():    # the glazing's GLB, once built
                g = dict(r, glb=r['glass'], raise_=r.get('glass_raise') or ks.GLASS_RAISE, door=None)
                gs = ks.structure(g, ks.at_for_origin(g, tuple(t['at']), turn), turn, base=base, sid=f'{tid}_glass',
                                  extra={'translucent': True})
                if fog:
                    gs.setdefault('textures', {})['kr_ghpane'] = 'kr_ghfog'
                out.append(gs)
            out.extend(_panes(t, r, turn, base, fog))
            if r.get('crown') and (ks.OUT / r['crown']).exists():    # the First Tree's crown: one origin, ethereal
                c = dict(r, glb=r['crown'], door=None, raise_='land')
                out.append(ks.structure(c, ks.at_for_origin(c, tuple(t['at']), turn), turn, base=base,
                                        sid=f'{tid}_crown', extra={'ethereal': True}))
                crowned.add(tid)
        else:
            out.append(t)
    if 'thing:lm_first_tree' in crowned:   # the crown's wave-0 box (a decoration over the obelisk) is retired
        out = [t for t in out if t.get('id') != 'thing:first_tree_crown']
    return out + _rails_all(rails, base, gen) + _ribs(faces, base, gen) + _caps(faces, base, gen, closers)
