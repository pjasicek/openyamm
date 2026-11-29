#!/usr/bin/env python3
"""D13 The Hive-Ship (hh_d13.blv, map 9223): writes rooms.yml, objects.yml, wiring.yml, plan.yml and atmosphere.yml
of this Studio project.

Lane V-D2 (fork vd2-d13) from lane K3b's plan: the outlines, floors, ceilings, slopes and links come from plan.py
itself (imported, never copied), the look from the paintings concept/map2/art/d13_*.webp and KD's Hive kit
(maps/kit.py): purple-black chitin girders and plates as the structure, red flesh only as framed infill, basalt at the
foot, bone and horn ribs over the ceilings (the MM6 Hive, H-68 "pure Kreegan" for the Crown).

Three decks stack round one atrium sector (the Reactor Heart, -1536 to 1280): its four flat sides carry the balconies
of decks 1 and 2 and the deck-3 doors, three openings above one another on one wall, as D05's nave carries its
galleries. Generated files: change this script, then run it, `oymap fmt` and `oymap validate`.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
import plan as P  # noqa: E402  (the plan's numbers: rooms, links)
from common import hive_button, button_light  # noqa: E402
from common import ROOM_AMBIENT, opening_finishes, exit_frame, ngon, rect, surf, dump, q  # noqa: E402
from kit import (CHITIN, GIRDER, CALM, FLESH, SKIN, BONE, HORN, BASALT, DRESSED, FLOOR, OBSIDIAN, CRUST,  # noqa
                 GRATE, FLESH_FLOOR, IRIS, ICHOR, BILE, TAR, LAVA, door_spans, hive_bays, rib_vault, horn, IVORY, VEINED,
                 EMBER)
import vdl  # noqa: E402

RIB_DECOS = []      # lane V-DL: curved rib decorations form() places (objects.yml)
from map2_rows import row, standins_used  # noqa: E402

IRON = surf('hh_wariron', 256, 256)
SKY = {'texture': 'hh_chitpan', 'size': [256, 256], 'sky': True}
D1, D2, D3 = P.D1, P.D2, P.D3
CLEARED_BIT = 120043                   # d13_cleared (PLAN.md "Directive hooks"); Kill the Ship is V-W's
BROOD_GROUP = 59                       # the Black Ichor Pool's brood wave
THRONE = (-300, 0)                     # the Hierarch's throne on the dais, facing west
ORB = (256, 0)                         # the reactor
CAGE_R = 320
BALCONY_SILL, BALCONY_HEIGHT, BALCONY_HALF = 128, 320, 256   # the eight balconies over the atrium (512 wide)
# Liquid floors (absolute z) the burn timer checks the party's feet against, per liquid.
ICHOR_FLOORS = (-1568, -800, -32)
BILE_FLOORS = (-800,)
TAR_FLOORS = (-1568,)


def descriptor_id(name):
    """The monster row's number in the root's generated table (the Hierarch's summons need it)."""
    path = os.path.join(HERE, '../../../../../output/hesper_hive/root/worlds/hesper/data_tables/monster_descriptors.txt')
    for line in open(path):
        cols = line.rstrip('\n').split('\t')
        if len(cols) > 1 and cols[1] == name:
            return int(cols[0])
    raise SystemExit(f'no monster row {name!r} in the root (run build.py)')


def cog(key):
    """A decoration's number in the built map (ids.lock.yml keeps it once given; 0 before the first fmt)."""
    import yaml
    path = os.path.join(HERE, 'ids.lock.yml')
    lock = (yaml.safe_load(open(path)) if os.path.exists(path) else None) or {}
    return (lock.get('decorations') or {}).get(key, 0)


def edge(poly, i):
    p0, p1 = poly[i], poly[(i + 1) % len(poly)]
    ln = math.dist(p0, p1)
    return p0, (p1[0] - p0[0]) / ln, (p1[1] - p0[1]) / ln, ln


def wall_point(poly, i, s, d):
    """The point `s` along edge i of a counter-clockwise outline, `d` into the room."""
    p0, ux, uy, ln = edge(poly, i)
    return [q(p0[0] + ux * s - uy * d), q(p0[1] + uy * s + ux * d)]


def wall_entry(r, i):
    walls = r.setdefault('walls', [])
    w = next((w for w in walls if w['wall'] == i), None)
    if w is None:
        w = {'wall': i, 'panels': []}
        walls.append(w)
    w.setdefault('panels', [])
    return w['panels']


def carve(r, i, lo, hi, bottom, top):
    """Cut the panels on wall i of r out of [lo, hi] x [bottom, top] (above the room's floor), keeping the rest."""
    panels = wall_entry(r, i)
    out = []
    for p in panels:
        a, b = p['offset'], p['offset'] + p['length']
        pb = p.get('bottom', -10 ** 6)
        pt = pb + p['height'] if 'height' in p else 10 ** 6
        if b <= lo or a >= hi or pt <= bottom or pb >= top:
            out.append(p)
            continue
        for x0, x1 in ((a, lo), (hi, b)):
            if x1 - x0 >= 16:
                out.append({**p, 'offset': q(x0), 'length': q(x1) - q(x0)})
    panels[:] = out


def pane(r, i, lo, hi, bottom, top, surface, frame=GIRDER):
    """A glowing pane (a glow sac, a sight-tube, a seep) set into wall i, framed in girder strips."""
    carve(r, i, lo - 16, hi + 16, bottom - 16, top + 16)
    panels = wall_entry(r, i)
    panels.append({'offset': q(lo), 'length': q(hi - lo), 'bottom': q(bottom), 'height': q(top - bottom),
                   'surface': surface})
    for x0, x1, b0, b1 in ((lo - 16, hi + 16, bottom - 16, bottom), (lo - 16, hi + 16, top, top + 16),
                           (lo - 16, lo, bottom, top), (hi, hi + 16, bottom, top)):
        panels.append({'offset': q(x0), 'length': q(x1 - x0), 'bottom': q(b0), 'height': q(b1 - b0),
                       'surface': frame})


def mid(r):
    xs = [p[0] for p in r['outline']]
    ys = [p[1] for p in r['outline']]
    return [q((min(xs) + max(xs)) / 2), q((min(ys) + max(ys)) / 2)]


def off(r, dx, dy):
    m = mid(r)
    return [m[0] + dx, m[1] + dy]


# ---------------------------------------------------------------------------------------------------------- rooms

THEMES = [
    # The meteor's rock and the fused crust round the tear; the hull's layers are panels (form()).
    {'id': 'theme:shell', 'wall': BASALT, 'floor': CRUST, 'ceiling': BASALT,
     'bands': [{'height': 160, 'surface': CRUST}], 'reveal': HORN, 'door': IRIS},
    {'id': 'theme:hull', 'wall': CHITIN, 'floor': FLOOR, 'ceiling': CHITIN,
     'bands': [{'height': 128, 'surface': DRESSED}], 'reveal': GIRDER, 'door': IRIS},
    # V-DL (LOOK_BACKLOG #9): a dark membrane vault between the ribs and a polished floor, not bright skin and
    # flesh noise.
    {'id': 'theme:corridor', 'wall': CHITIN, 'floor': OBSIDIAN, 'ceiling': CALM,
     'bands': [{'height': 96, 'surface': DRESSED}], 'reveal': GIRDER, 'door': IRIS},
    {'id': 'theme:gallery', 'wall': CHITIN, 'floor': FLOOR, 'ceiling': CALM,
     'bands': [{'height': 96, 'surface': DRESSED}], 'reveal': GIRDER, 'door': IRIS},
    {'id': 'theme:organ', 'wall': VEINED, 'floor': FLESH_FLOOR, 'ceiling': CALM,
     'bands': [{'height': 128, 'surface': DRESSED}], 'reveal': BONE, 'door': IRIS},
    {'id': 'theme:vat', 'wall': CALM, 'floor': FLESH_FLOOR, 'ceiling': CALM,
     'bands': [{'height': 128, 'surface': CHITIN}], 'reveal': GIRDER, 'door': IRIS},
    {'id': 'theme:forge', 'wall': IRON, 'floor': FLOOR, 'ceiling': CHITIN,
     'bands': [{'height': 128, 'surface': DRESSED}], 'reveal': IRON, 'door': IRIS},
    {'id': 'theme:keel', 'wall': CHITIN, 'floor': FLOOR, 'ceiling': CHITIN,
     'bands': [{'height': 128, 'surface': BASALT}], 'reveal': GIRDER, 'door': IRIS},
    {'id': 'theme:vault', 'wall': CHITIN, 'floor': OBSIDIAN, 'ceiling': CALM,
     'bands': [{'height': 96, 'surface': DRESSED}], 'reveal': GIRDER, 'door': IRIS},
    # The three stairs: dressed basalt walls (the risers count as wall), flesh and chitin panels between bone ribs.
    {'id': 'theme:stair', 'wall': DRESSED, 'floor': FLESH_FLOOR, 'ceiling': CALM, 'bands': [], 'reveal': GIRDER,
     'door': IRIS},
    {'id': 'theme:reactor', 'wall': CHITIN, 'floor': EMBER, 'ceiling': CALM,
     'bands': [{'height': 192, 'surface': DRESSED}], 'reveal': HORN, 'door': IRIS},
]

# Stairs and the Descent: steps and the ceiling's rake (plan: each ceiling slopes with its floor).
SLOPES = {'gut_stair': 24, 'sinew_stair': 24, 'keel_stair': 24, 'descent': None}
# Room ambient (darkness; higher is darker, KD2): the halls with their own glow lighter, the holds darker.
AMBIENT = {'atrium': 18, 'crack': 12, 'forge': 12, 'cells': 20, 'trophy_vault': 20, 'marrow_sac': 20,
           'ballast_cache': 20, 'hierarch_cache': 20, 'shed_store': 20, 'incubator': 20, 'keel_n': 20}


def base_rooms():
    rs = []
    for pr in P.rooms:
        key = pr.id.split(':')[1]
        r = {'id': pr.id, 'name': pr.name, 'outline': [list(p) for p in pr.outline], 'floor': pr.floor,
             'ceiling': pr.ceiling, 'theme': 'theme:' + pr.theme}
        if pr.slope in ('n', 's', 'e', 'w'):
            toward = {'n': 'north', 's': 'south', 'e': 'east', 'w': 'west'}[pr.slope]
            slope = {'to': pr.to, 'toward': toward}
            if SLOPES.get(key):
                slope['steps'] = SLOPES[key]
                # (VD3: raw basalt risers; the dressed walls and risers were 57 % of the stairs' walls.)
                slope['riser'] = BASALT
            r['slope'] = slope
            r['ceiling_slope'] = {'to': pr.ceiling + (pr.to - pr.floor), 'toward': toward}
            r['bands'] = []
        if key in AMBIENT:
            r['ambient'] = AMBIENT[key]
        if key in ('gut_stair', 'sinew_stair', 'keel_stair'):
            r['theme'] = 'theme:stair'
        rs.append(r)
    return rs


def openings(rs):
    by = {r['id']: r for r in rs}
    ops = []
    for lk in P.links:
        a, b = lk.a.split(':')[1], lk.b.split(':')[1]
        if lk.kind == 'drop':
            continue
        o = {'id': f'open:{a}_{b}', 'from': lk.a, 'to': lk.b, 'width': lk.width}
        ra, rb = by[lk.a], by[lk.b]
        if 'slope' in ra or 'slope' in rb:
            # A stair or ramp meets the other room at that room's floor (the slope's end there).
            other = rb if 'slope' in ra else ra
            floor, top = other['floor'], other['ceiling']
        else:
            floor = max(ra['floor'], rb['floor'])
            top = min(ra['ceiling'], rb['ceiling'])
        if b == 'atrium' and lk.kind == 'open':
            # A balcony: a 128 chitin lip as the parapet, open up to near the gallery's ceiling.
            o.update(sill=BALCONY_SILL, height=min(BALCONY_HEIGHT, top - floor - BALCONY_SILL - 32))
        elif lk.width >= 512:
            o['height'] = min(448, top - floor - 32)
        elif lk.width >= 384:
            o['height'] = min(352, top - floor - 24)
        else:
            o['height'] = min(288 if lk.kind != 'secret' else 224, top - floor - 24)
        if lk.kind == 'open' and b != 'atrium' and o['height'] >= 256 and 'stair' not in a + b \
                and a not in ('descent',) and b not in ('descent', 'descent_mouth'):
            o['shape'] = 'arch'
            o['apex'] = min(o['height'] + 64, top - floor - 16)
            if o['apex'] < o['height'] + 16:
                del o['shape'], o['apex']
        ops.append(o)
    # The Spawning Vats' sphincter onto the Brood Pit (one way down; a trapdoor lift plugs it until the rim event).
    ops.append({'id': 'open:spawning_brood_pit', 'from': 'room:spawning', 'to': 'room:brood_pit', 'in': 'floor',
                'outline': rect(-4240, -1840, -3920, -1520)})
    return ops


def pit_quadrants():
    """The atrium's ichor pits: the ring between the dais and the perimeter walk, cut by the four causeways."""
    ne = [[970, 160], [970, 402], [402, 970], [160, 970], [160, 623], [258, 623], [623, 258], [623, 160]]
    out = []
    for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        pts = [[sx * x, sy * y] for x, y in ne]
        if sx * sy < 0:
            pts = pts[::-1]
        out.append(pts)
    return out


def room_extras(by):
    # ---- the atrium, the Reactor Heart (painting d13_a, the galleries d13_b) ----
    at = by['room:atrium']
    floor = at['floor']
    # The dais is a platform (a raised level with blocks on it failed the Studio's region cut beside the pits).
    at['platforms'] = [{'id': 'platform:dais', 'outline': [list(p) for p in P.DAIS], 'rise': 64, 'surface': CHITIN,
                        'top_surface': OBSIDIAN}]
    at['levels'] = [{'id': f'level:pit_{k + 1}', 'outline': o, 'floor': ICHOR_FLOORS[0], 'surface': ICHOR,
                      'edge': DRESSED} for k, o in enumerate(pit_quadrants())]
    at['ceiling_levels'] = [{'outline': ngon((420, 420), 384, 8), 'ceiling': 1664, 'surface': SKY,
                             'notes': 'The tear in the shell: the eclipsed sky.'}]
    plats = at.setdefault('platforms', [])
    # The throne (faces west): a seat, a high chitin back between two horns, on the dais (64).
    tx, ty = THRONE
    plats += [{'at': [tx, ty], 'size': [224, 256], 'base': 64, 'rise': 80, 'surface': CHITIN, 'top_surface': OBSIDIAN},
              {'at': [tx + 96, ty], 'size': [48, 288], 'top_size': [40, 160], 'base': 144, 'rise': 512,
               'surface': CHITIN, 'end_surface': HORN, 'top_surface': HORN}]
    for sy in (-1, 1):
        plats += horn([tx + 96, ty + sy * 176], height=560, base=72, foot=64)
    # The reactor: a molten orb of two faceted halves (the upper one is the destructible; it takes the lower with it).
    ox, oy = ORB
    plats += [{'id': 'platform:orb', 'outline': ngon((ox, oy), 288, 12), 'base': 64, 'rise': 640,
               'surface': CRUST, 'top_surface': CRUST, 'notes': 'The reactor: a molten drum in its cage.'}]
    # V-DL (painting d13_a): four great ivory horns curving in over the orb, outside the sinking cage.
    for k in range(4):
        a = math.radians(45 + 90 * k)
        RIB_DECOS.append(vdl.tusk(f'reactor_horn_{k + 1}', 'room:atrium',
                                  [q(ox + (CAGE_R + 120) * math.cos(a)), q(oy + (CAGE_R + 120) * math.sin(a))],
                                  1100, math.degrees(a), model='hh_vdl_horn'))
    # Spiked chitin parapets along the causeways over the pits, horn tusks on them (the painting's).
    pars = at.setdefault('parapets', [])
    for k, (x0, y0, x1, y1) in enumerate(((-1050, -160, -640, 160), (640, -160, 1050, 160),
                                          (-160, -1050, 160, -640), (-160, 640, 160, 1050))):
        if y1 - y0 == 320:
            lines = [([[x0, y0 + 24], [x1, y0 + 24]], (0, 28)), ([[x0, y1 - 24], [x1, y1 - 24]], (0, -28))]
        else:
            lines = [([[x0 + 24, y0], [x0 + 24, y1]], (28, 0)), ([[x1 - 24, y0], [x1 - 24, y1]], (-28, 0))]
        for line, (dx, dy) in lines:
            pars.append({'path': line, 'height': 96, 'thickness': 16, 'surface': CHITIN})
            (ax, ay), (bx, by_) = line
            for t in (0.5,):
                plats += horn([q(ax + (bx - ax) * t + dx), q(ay + (by_ - ay) * t + dy)], height=220, base=36)

    # Lane DT (the user, 2026-11-28: "one can jump into the center room without opening any doors but cant really
    # effectively jump out"): the party reaches the Hierarch only through the throne irises, which open on the fourth
    # conduit's death (PLAN.md), and the balconies' 128 lip was jumped (D05 found 224 the least that holds). Each of
    # the eight balcony openings is closed by an unseen wall 16 inside its gallery, as wide as the opening and 32 past
    # each jamb, up over the opening's head: sight lines, picks, missiles and spells pass invisible faces.
    for key in ('gal_w1', 'gal_n1', 'gal_e1', 'gal_s1', 'gal_w2', 'gal_n2', 'gal_e2', 'gal_s2'):
        side = key[4]
        near = -P.GW[1][0] + 16                  # the gallery's side on the atrium at 1248: the blocker 1264-1280
        far = near + 16
        lo, hi = -BALCONY_HALF - 32, BALCONY_HALF + 32
        outline = {'w': rect(-far, lo, -near, hi), 'e': rect(near, lo, far, hi),
                   'n': rect(lo, near, hi, far), 's': rect(lo, -far, hi, -near)}[side]
        by['room:' + key].setdefault('platforms', []).append(
            {'outline': outline, 'rise': BALCONY_SILL + BALCONY_HEIGHT + 16, 'visible': False,
             'notes': 'Lane DT: the balcony\'s unseen wall (no way into the atrium but the throne irises).'})

    # ---- the Shell Crack (painting d13_e): the tear to the sky, rubble mounds ----
    cr = by['room:crack']
    # V-DL (#16): a jagged tear, not the room's rectangle (painting d13_e), with broken horn shards round its rim.
    tear = [[-1088, 2880], [-760, 2624], [-300, 2760], [120, 2624], [560, 2700], [1088, 2900], [960, 3330],
            [1088, 3712], [520, 3560], [-80, 3712], [-620, 3600], [-1000, 3440]]
    cr['ceiling_levels'] = [{'outline': tear, 'ceiling': 1792, 'surface': SKY,
                             'notes': 'The shell split open: the eclipsed sky.'}]
    for k, (x, y) in enumerate(tear):
        nx, ny = -x, 3168 - y
        ln = math.hypot(nx, ny) or 1
        # On the rim just inside the tear (under the sky, over the shell's cut edge), leaning in over it.
        RIB_DECOS.append(vdl.tusk(f'crack_shard_{k + 1}', 'room:crack', [x + nx / ln * 48, y + ny / ln * 48],
                                  200 + 80 * (k % 3), math.degrees(math.atan2(ny, nx)) + 180, base=1536 - 60))
    cr['platforms'] = [{'outline': o, 'rise': h, 'surface': BASALT, 'top_surface': CRUST}
                       for o, h in ((ngon((-900, 3380), 220, 7), 96), (ngon((880, 3420), 180, 6), 64),
                                    (ngon((-520, 3480), 140, 6), 128), (ngon((560, 2800), 150, 7), 64))]
    # The ichor fall down the north wall (painting d13_e) into a pool at its foot.
    cr['levels'] = [{'id': 'level:fall_pool', 'outline': rect(-1152, 3680, 1152, 3792), 'floor': -32,
                     'surface': ICHOR, 'edge': DRESSED}]

    br = by['room:breach']
    br['platforms'] = []
    for x, y in ((-5620, -420), (-5620, 420), (-5200, -620), (-5200, 620), (-4800, -470), (-4800, 470)):
        br['platforms'] += horn([x, y], height=300, base=64)

    # ---- organs: pumps, the Bladder's black pool, vats, the forge, the sacs ----
    for key, xs in (('pumps_w', (-2900, -2250)), ('pumps_e', (2250, 2900))):
        r = by['room:' + key]
        r['platforms'] = []
        for x in xs:
            r['platforms'] += [{'outline': ngon((x, 0), 192, 8), 'rise': 160, 'surface': FLESH, 'top_surface': SKIN},
                               {'outline': ngon((x, 0), 144, 8), 'base': 160, 'rise': 96, 'surface': CHITIN,
                                'top_surface': FLESH}]
        r['beams'] = [{'path': [[min(xs) - 400, y], [max(xs) + 400, y]], 'width': 64, 'depth': 64,
                       'bottom': r['ceiling'] - 64, 'surface': HORN} for y in (-280, 280)]
    bl = by['room:bladder']
    # Lane FN (2026-11-28): the pools, vats and channels below are 32 deep (were 64): a monster that falls in climbs
    # out (tests/floor_traps.py).
    bl['levels'] = [{'id': 'level:black_pool', 'outline': ngon((-4080, 0), 384, 12), 'floor': -800,
                     'surface': TAR, 'edge': CHITIN}]
    vats = [(-4400, 1300), (-3760, 1300), (-4400, 2000), (-3760, 2000)]
    by['room:nursery']['levels'] = [{'id': f'level:vat_n{k + 1}', 'outline': rect(x - 128, y - 128, x + 128, y + 128),
                                     'floor': -800, 'surface': ICHOR, 'edge': CHITIN} for k, (x, y) in enumerate(vats)]
    svats = [(-4400, -2050), (-3760, -2050), (-3760, -1310)]
    by['room:spawning']['levels'] = [{'id': f'level:vat_s{k + 1}', 'outline': rect(x - 128, y - 128, x + 128, y + 128),
                                      'floor': -800, 'surface': ICHOR, 'edge': CHITIN}
                                     for k, (x, y) in enumerate(svats)]
    # The sphincter's rim: a flesh ring round the hole (a platform ring would block it: a plate marks it instead).
    fo = by['room:forge']
    fo['levels'] = [{'id': 'level:chan_s', 'outline': rect(1888, 640, 3296, 768), 'floor': -800, 'surface': ICHOR,
                     'edge': IRON},
                    {'id': 'level:chan_n', 'outline': rect(1888, 1760, 3296, 1888), 'floor': -800, 'surface': ICHOR,
                     'edge': IRON}]
    # The lava ring round the anvil-organ (painting d13_c), 32 clear of it.
    fo['levels'] += [{'id': 'level:ring_n', 'outline': rect(2240, 1504, 2944, 1568), 'floor': -800, 'surface': ICHOR,
                      'edge': IRON},
                     {'id': 'level:ring_s', 'outline': rect(2240, 960, 2944, 1024), 'floor': -800, 'surface': ICHOR,
                      'edge': IRON},
                     {'id': 'level:ring_w', 'outline': rect(2240, 1056, 2272, 1472), 'floor': -800, 'surface': ICHOR,
                      'edge': IRON},
                     {'id': 'level:ring_e', 'outline': rect(2912, 1056, 2944, 1472), 'floor': -800, 'surface': ICHOR,
                      'edge': IRON}]
    # The hammer's sinew cables from the roof (the hammer itself is a mover, objects()).
    fo['platforms'] = [{'outline': rect(x - 24, 1240, x + 24, 1288), 'base': 700, 'rise': 690, 'surface': FLESH,
                        'top_surface': FLESH, 'bottom_surface': FLESH} for x in (2512, 2672)]
    fo['platforms'] += [{'id': 'platform:anvil', 'outline': rect(2304, 1056, 2880, 1472), 'rise': 96,
                        'surface': FLESH, 'top_surface': IRON},
                       {'outline': rect(2400, 1136, 2784, 1392), 'base': 96, 'rise': 48, 'surface': IRON,
                        'top_surface': CRUST}]
    fo['beams'] = [{'path': [[x, 528], [x, 2000]], 'width': 72, 'depth': 64, 'bottom': 480, 'surface': GIRDER}
                   for x in (2160, 3024)]
    gl = by['room:gland_ne']
    gl['levels'] = [{'id': 'level:bile', 'outline': rect(3712, 1248, 4448, 2112), 'floor': -800, 'surface': BILE,
                     'edge': CHITIN}]
    ba = by['room:ballast']
    ba['levels'] = [{'id': 'level:tar', 'outline': rect(-4448, -704, -3712, 704), 'floor': -1568, 'surface': TAR,
                     'edge': BASALT}]
    ft = by['room:font']
    ft['platforms'] = [{'outline': ngon((0, 3000), 384, 8), 'rise': 32, 'surface': CHITIN, 'top_surface': OBSIDIAN},
                       {'outline': ngon((0, 3000), 288, 8), 'base': 32, 'rise': 32, 'surface': CHITIN,
                        'top_surface': OBSIDIAN}]
    st = by['room:stern']
    st['platforms'] = []
    for y in (560, -560):
        st['platforms'] += [{'outline': ngon((4080, y), 256, 8), 'rise': 160, 'surface': IRON, 'top_surface': FLESH},
                            {'outline': ngon((4080, y), 176, 8), 'base': 160, 'rise': 192, 'surface': FLESH,
                             'top_surface': CRUST}]
    # Conduit roots: a horn-sheathed cable trunk from each conduit into the floor (painting: green pylons).
    for key, c in (('conduit_n', (1936, 3120)), ('conduit_s', (0, -3000)), ('spore_hold', (-4080, 1680)),
                   ('incubator', (4080, -1680))):
        r = by['room:' + key]
        r.setdefault('platforms', []).append({'outline': ngon(c, 160, 8), 'rise': 24, 'surface': HORN,
                                              'top_surface': FLESH_FLOOR})
    # The keels: chitin keel ribs floor to ceiling every 256 (beams across the ceiling, girder pilasters in form()).
    for key in ('keel_mid', 'keel_w', 'keel_e', 'keel_n'):
        r = by['room:' + key]
        xs = [p[0] for p in r['outline']]
        ys = [p[1] for p in r['outline']]
        r['beams'] = [{'path': [[x, min(ys) + 2], [x, max(ys) - 2]], 'width': 48, 'depth': 56,
                       'bottom': r['ceiling'] - 56, 'surface': GIRDER}
                      for x in range(min(xs) + 256, max(xs) - 128, 384)]


SPANS = {}


def form(rs, ops):
    by = {r['id']: r for r in rs}
    spans = door_spans(rs, [o for o in ops if o.get('in') != 'floor'])
    SPANS.update(spans)
    spans['room:breach'].append((5, 240, 784, 0, 288))         # the exit, west wall (edge 5)
    spans['room:descent_mouth'].append((1, 368, 784, 0, 288))   # the way to D14, east wall
    themes = {t['id']: t for t in THEMES}
    for r in rs:
        key = r['id'].split(':')[1]
        theme = r['theme'].split(':')[1]
        band = (themes[r['theme']]['bands'] or [{'height': 0}])[0]['height']
        if key == 'atrium':
            continue
        if theme == 'stair':
            hive_bays(r, spans, bay=256, band=0, frieze=0, panel=VEINED, panel_alt=CHITIN, panel_inset=8, split=True)
            continue
        if key == 'lift':
            # (VD3: the courses fill their period, the shaft's skin was 53 % of its walls; a girder between the
            # chitin course (one whole 128 module) and the flesh, so they meet on a structural line.)
            courses(r, spans, ((32, GIRDER), (128, CHITIN), (32, GIRDER), (128, FLESH)), period=320, start=160)
            continue
        if theme in ('hull', 'vault'):
            hive_bays(r, spans, bay=448, band=band, frieze=64, pier_base=DRESSED, split=True, panel=CALM,
                      panel_alt=VEINED)
        elif theme == 'gallery':
            hive_bays(r, spans, bay=384, band=band, frieze=48, pier=(80, 40), pier_base=DRESSED, split=True,
                      panel=VEINED, panel_alt=CALM)
        elif theme == 'corridor':
            # The MM6 Hive corridor (painting d13_d): narrow chitin piers, flesh panels in girder frames, bone ribs.
            hive_bays(r, spans, bay=320, band=band, frieze=48, pier=(64, 32), panel=VEINED, panel_alt=CALM,
                      panel_inset=12, split=True, pier_base=DRESSED if 'slope' not in r else None)
            if 'slope' not in r:
                corridor_ribs(r)
        elif theme == 'keel':
            hive_bays(r, spans, bay=384, band=band, frieze=64, pier=(64, 48), pier_surface=GIRDER, flank=CHITIN,
                      panel=CALM, panel_alt=VEINED, split=True)
        elif theme in ('organ', 'vat'):
            hive_bays(r, spans, bay=448, band=band, frieze=64, pier=(96, 40), pier_surface=CHITIN, flank=BONE,
                      pier_base=DRESSED, panel=CALM if theme == 'organ' else VEINED,
                      panel_alt=DRESSED, split=True)    # (V-DL: chitin panels on the flesh walls cut off the module)
        elif theme == 'forge':
            hive_bays(r, spans, bay=448, band=band, frieze=64, pier_base=DRESSED, pier_surface=CHITIN, flank=GIRDER,
                      panel=CALM, panel_alt=VEINED, split=True)
        elif theme == 'shell':
            hull_layers(r, spans)
    # Vaults over the big halls (bone ribs springing from the piers).
    # V-DL (LOOK_BACKLOG #1): curved ivory rib decorations under the vaults instead of straight bone beams.
    for key, rise, at, axis in (('bow', 128, [-640, -192, 256, 704], 'y'), ('stern', 128, [-640, -192, 256, 704], 'y'),
                                ('trophy', 128, [-896, -384, 128, 640], 'x'), ('arming', 96, [-640, -128, 384], 'y')):
        vdl.vault_ribs(by['room:' + key], key, rise, at, axis, 128, RIB_DECOS, edge=CHITIN)
    atrium_walls(by['room:atrium'], spans)


def corridor_ribs(r):
    """V-DL (LOOK_BACKLOG #1C, #9): curved ivory rib decorations across the corridor every 384 (decorations cost
    no BLV outlines; painting d13_d's receding rib arches)."""
    xs = [p[0] for p in r['outline']]
    ys = [p[1] for p in r['outline']]
    key = r['id'].split(':')[1]
    if max(xs) - min(xs) >= max(ys) - min(ys):
        at = list(range(min(xs) + 192, max(xs) - 96, 384))
        vdl.flat_ribs(r, key, at, 'y', RIB_DECOS, target=r['floor'] + 0.45 * (r['ceiling'] - r['floor']))
    else:
        at = list(range(min(ys) + 192, max(ys) - 96, 384))
        vdl.flat_ribs(r, key, at, 'x', RIB_DECOS, target=r['floor'] + 0.45 * (r['ceiling'] - r['floor']))


def corridor_ribs_beams(r):
    """(Before V-DL) bone ribs across the corridor's ceiling, every 512 (one bar each: the BLV's 7000-outline
    budget)."""
    xs = [p[0] for p in r['outline']]
    ys = [p[1] for p in r['outline']]
    c = r['ceiling']
    beams = r.setdefault('beams', [])
    if max(xs) - min(xs) >= max(ys) - min(ys):
        for x in range(min(xs) + 256, max(xs) - 128, 512):
            beams.append({'path': [[x, min(ys) + 2], [x, max(ys) - 2]], 'width': 40, 'depth': 48, 'bottom': c - 48,
                          'surface': BONE})
    else:
        for y in range(min(ys) + 256, max(ys) - 128, 512):
            beams.append({'path': [[min(xs) + 2, y], [max(xs) - 2, y]], 'width': 40, 'depth': 48, 'bottom': c - 48,
                          'surface': BONE})


def courses(r, spans, pattern, period, start):
    """Horizontal courses up a tall wall (the Sinew Lift's muscle shaft): `pattern` [(height, surface)] repeated
    every `period` from `start`, broken round the openings."""
    height = r['ceiling'] - r['floor']
    poly = r['outline']
    for i in range(len(poly)):
        _, _, _, ln = edge(poly, i)
        holes = [(lo, hi, b, t) for e, lo, hi, b, t in spans.get(r['id'], []) if e == i]
        z = start
        while z + period <= height:
            b = z
            for h, srf in pattern:
                x = 0.0
                for lo, hi, hb, ht in sorted(holes) + [(ln, ln, 0, 10 ** 6)]:
                    if hb < b + h and ht > b or lo == ln:
                        if lo - x >= 32:
                            wall_entry(r, i).append({'offset': q(x), 'length': q(lo) - q(x), 'bottom': b,
                                                     'height': h, 'surface': srf})
                        x = max(x, hi)
                b += h
            z += period


def hull_layers(r, spans):
    """The torn shell in section (paintings d13_e, the bow): basalt rock, then a chitin course, then flesh, then
    chitin plates up the wall, broken round the openings."""
    if 'slope' in r:
        # A ramp (the Descent): full-height strips, the keel's chitin and glowing crust cracks in the raw rock.
        poly = r['outline']
        for i in range(len(poly)):
            _, _, _, ln = edge(poly, i)
            holes = [(lo, hi) for e, lo, hi, b, t in spans.get(r['id'], []) if e == i]
            x, k = 64.0, 0
            cycle = ((128, CHITIN), (48, ICHOR), (96, FLESH))
            while x + 128 <= ln - 64:
                w, srf = cycle[k % 3]
                if all(x + w + 16 <= a or x - 16 >= b for a, b in holes):
                    wall_entry(r, i).append({'offset': q(x), 'length': w, 'surface': srf})
                    k += 1
                x += w + 40
        return
    height = r['ceiling'] - r['floor']
    h0 = max(160, int(height * 0.25))
    courses = [(h0, 64, GIRDER), (h0 + 64, int(height * 0.2), FLESH),
               (h0 + 64 + int(height * 0.2), 48, GIRDER),
               (h0 + 112 + int(height * 0.2), int(height * 0.28), CHITIN),
               (h0 + 112 + int(height * 0.48), 40, BONE)]
    poly = r['outline']
    for i in range(len(poly)):
        _, _, _, ln = edge(poly, i)
        holes = sorted((lo, hi) for e, lo, hi, b, t in spans.get(r['id'], []) if e == i)
        panels = wall_entry(r, i)
        for bottom, h, s in courses:
            if bottom + h > height - 16:
                continue
            x = 0.0
            cuts = [(lo, hi) for lo, hi in holes]
            for lo, hi in cuts + [(ln, ln)]:
                if lo - x >= 32:
                    a0, b0 = q(x), q(lo)
                    if s is CHITIN and b0 - a0 >= 80:
                        # VD3 (tiling): a chitin course cut by an opening or ended against the raw rock gets a girder
                        # upright at that end, so its plates stop on a structural line, never mid-pattern.
                        if a0 > 0:
                            panels.append({'offset': a0, 'length': 24, 'bottom': bottom, 'height': h,
                                           'surface': GIRDER})
                            a0 += 24
                        if b0 < q(ln):
                            panels.append({'offset': b0 - 24, 'length': 24, 'bottom': bottom, 'height': h,
                                           'surface': GIRDER})
                            b0 -= 24
                    panels.append({'offset': a0, 'length': b0 - a0, 'bottom': bottom, 'height': h, 'surface': s})
                x = max(x, hi)


def framed(panels, lo, hi, bottom, top, surface, frame=24):
    """An infill panel in a girder frame on all four sides (its joins with the chitin fall on the frame)."""
    panels += [{'offset': q(lo), 'length': q(hi - lo), 'bottom': q(bottom), 'height': frame, 'surface': GIRDER},
               {'offset': q(lo), 'length': q(hi - lo), 'bottom': q(top - frame), 'height': frame, 'surface': GIRDER},
               {'offset': q(lo), 'length': frame, 'bottom': q(bottom + frame), 'height': q(top - bottom - 2 * frame),
                'surface': GIRDER},
               {'offset': q(hi - frame), 'length': frame, 'bottom': q(bottom + frame),
                'height': q(top - bottom - 2 * frame), 'surface': GIRDER},
               {'offset': q(lo + frame), 'length': q(hi - lo - 2 * frame), 'bottom': q(bottom + frame),
                'height': q(top - bottom - 2 * frame), 'surface': surface}]


def atrium_walls(at, spans):
    """Tiered chitin arcades up the three-deck atrium (paintings d13_a, d13_b): on every side a girder ledge under
    each deck's balcony line, chitin piers at the sides' ends, flesh arch infill between them on each tier, bands
    of dressed basalt round the pits; horn ribs from the walls' tops to a ring under the ceiling."""
    poly = at['outline']
    floor = at['floor']
    height = at['ceiling'] - floor
    tiers = [(192, 704), (768 + 64, 768 + 640), (1536 + 64, 1536 + 576), (2176, height - 96)]
    for i in range(len(poly)):
        _, _, _, ln = edge(poly, i)
        holes = [(lo, hi, b, t) for e, lo, hi, b, t in spans.get(at['id'], []) if e == i]
        panels = wall_entry(at, i)

        def clear(lo, hi, b, t):
            return all(hi + 16 <= a0 or lo - 16 >= a1 or t <= b0 or b >= t0 for a0, a1, b0, t0 in holes)

        # Girder ledges at the deck lines (the balconies' sills) and a frieze under the ceiling.
        for z in (704, 704 + 768, height - 96):
            x = 0.0
            for lo, hi, b, t in sorted(holes) + [(ln, ln, 0, 0)]:
                if (b < z + 64 and t > z) and lo - x >= 32:
                    panels.append({'offset': q(x), 'length': q(lo) - q(x), 'bottom': z, 'height': 64,
                                   'surface': GIRDER})
                    x = max(x, hi)
                elif lo == ln:
                    if ln - x >= 32:
                        panels.append({'offset': q(x), 'length': q(ln - x), 'bottom': z, 'height': 64,
                                       'surface': GIRDER})
        # Piers at both ends of each side (the arcade's columns), then the arched infill between them per tier.
        for t0, t1 in tiers:
            for lo, hi in ((24, 120), (ln - 120, ln - 24)):
                if clear(lo, hi, t0, t1):
                    panels.append({'offset': q(lo), 'length': q(hi - lo), 'bottom': t0, 'height': t1 - t0,
                                   'surface': BONE if t0 > 1500 else CHITIN})
            lo, hi = 144, ln - 144
            if clear(lo, hi, t0, t1):
                framed(panels, lo, hi, t0 + 24, t1 - 24, FLESH if (i + t0 // 700) % 2 else CALM)
            else:
                # Beside an opening: narrow flesh strips either side of it.
                for lo2, hi2, b, t in holes:
                    if b < t1 and t > t0:
                        for a0, a1 in ((144, lo2 - 40), (hi2 + 40, ln - 144)):
                            if a1 - a0 >= 96 and clear(a0, a1, t0, t1):
                                framed(panels, a0, a1, t0 + 24, t1 - 24, FLESH)
    # Horn ribs from the wall tops to a ring round the middle of the roof (none through the tear, NE).
    beams = at.setdefault('beams', [])
    c = at['ceiling']
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        if k == 0:
            continue                                     # 22.5 deg runs under the tear at (420, 420)
        r0, r1 = 1290, 360
        beams.append({'path': [[q(r0 * math.cos(a)), q(r0 * math.sin(a))], [q(r1 * math.cos(a)), q(r1 * math.sin(a))]],
                      'width': 72, 'depth': 64, 'bottom': c - 420, 'bottom_end': c - 80, 'surface': HORN})
    ring = ngon((0, 0), 380, 8)
    for k in range(8):
        (ax, ay), (bx, by_) = ring[k], ring[(k + 1) % 8]
        t = 40 / math.dist((ax, ay), (bx, by_))
        beams.append({'path': [[q(ax + (bx - ax) * t), q(ay + (by_ - ay) * t)],
                               [q(bx - (bx - ax) * t), q(by_ - (by_ - ay) * t)]], 'width': 48, 'depth': 48,
                      'bottom': c - 96, 'surface': HORN})


def rooms():
    rs = base_rooms()
    by = {r['id']: r for r in rs}
    room_extras(by)
    ops = openings(rs)
    opening_finishes(rs, THEMES, [o for o in ops if o.get('in') != 'floor'], FLOOR, 32)
    exit_frame(by['room:breach'], 5, DRESSED, {**GIRDER, 'offset': [16, 24]}, width=256, jamb_width=16)
    exit_frame(by['room:descent_mouth'], 1, DRESSED, {**GIRDER, 'offset': [16, 24]}, width=256, jamb_width=16)
    form(rs, ops)
    return {'format': 0, 'themes': THEMES, 'defaults': {'theme': 'theme:hull', 'ambient': ROOM_AMBIENT},
            'rooms': rs, 'openings': ops}


# --------------------------------------------------------------------------------------------------------- objects

GLOW = [255, 70, 50]
FIRE = [255, 120, 50]
GREEN = [120, 255, 90]


def objects(rs):
    by = {r['id']: r for r in rs}
    ff = 'hh_horn_fire_bowl'
    decorations, lights, monsters, spawns, chests, plates, switches = [], [], [], [], [], [], []
    n = {'bowl': 0, 'sac': 0}

    def bowl(room, at, radius=550, height=None, floor_height=None):
        n['bowl'] += 1
        d = {'id': f'deco:fire_{n["bowl"]}', 'room': 'room:' + room, 'at': at, 'decoration': ff}
        if floor_height is not None:
            d['floor_height'] = floor_height
        decorations.append(d)
        lt = {'id': f'light:fire_{n["bowl"]}', 'room': 'room:' + room, 'at': at, 'height': height or 120,
              'radius': radius, 'color': FIRE, 'pulse': {'intensity': [0.8, 1.0], 'frequency': 0.4 + 0.03 *
                                                                                              (n['bowl'] % 7)}}
        if floor_height is not None:
            lt['floor_height'] = floor_height
        lights.append(lt)

    def sac(room, i, s, z=200, radius=450, color=GLOW):
        """A glow sac: a small ichor pane on wall i at s along it, with its light in front."""
        r = by['room:' + room]
        n['sac'] += 1
        holes = [(lo, hi) for e, lo, hi, b, t in SPANS.get(r['id'], []) if e == i]
        _, _, _, ln = edge(r['outline'], i)
        for d in [0] + [v for k in range(1, 40) for v in (32 * k, -32 * k)]:
            if 64 <= s + d <= ln - 64 and all(s + d + 64 <= lo or s + d - 64 >= hi for lo, hi in holes):
                s += d
                break
        pane(r, i, s - 32, s + 32, z - 48, z + 48, ICHOR)
        lights.append({'id': f'light:sac_{n["sac"]}', 'room': 'room:' + room, 'at': wall_point(r['outline'], i, s, 48),
                       'height': z, 'radius': radius, 'color': color,
                       'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.25 + 0.04 * (n['sac'] % 5)}})

    def mon(key, room, at, what, group, **kw):
        m = {'id': f'monster:{key}', 'room': 'room:' + room, 'at': at, 'monster': row(what), 'group': group,
             'hostile': True}
        m.update(kw)
        monsters.append(m)

    def pack(key, room, at, what, group, count, spread=120, **kw):
        for k in range(count):
            a = 2 * math.pi * k / max(count, 1)
            mon(f'{key}_{k + 1}', room, [q(at[0] + spread * math.cos(a)), q(at[1] + spread * math.sin(a))], what,
                group, **kw)

    def spawn(key, room, at, slot):
        spawns.append({'id': f'spawn:{key}', 'room': 'room:' + room, 'at': at, 'slot': slot})

    def chest(key, room, at, deco, items=3, gold=0, facing=0):
        c = {'id': f'chest:{key}', 'room': 'room:' + room, 'at': at, 'decoration': deco, 'facing': facing,
             'treasure_level': 6, 'random_items': items}
        if gold:
            c['gold'] = gold
        chests.append(c)

    gz, wc, bc, sc = 'hh_hoard_gizzard', 'hh_war_coffer', 'hh_breach_cache', 'hh_spoils_cage'
    R = by

    # ---- deck 1 ----
    bowl('breach', [-5450, -260], 600)
    bowl('breach', [-5450, 260], 600)
    pack('breach', 'breach', [-5000, 0], 'HH Lancer B', 40, 2, spread=200, facing='w')
    lights.append({'id': 'light:breach_crust', 'room': 'room:breach', 'at': [-5150, 0], 'height': 40, 'radius': 700,
                   'color': [255, 90, 30], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.2}})
    for x, y in ((-4600, -800), (-4600, 800), (-3600, -800), (-3600, 800)):
        bowl('bow', [x, y], 600)
    sac('bow', 0, 624, 260, 600)
    sac('bow', 2, 624, 260, 600)
    spawn('bow', 'bow', [-4080, -300], 1)
    mon('bow_overseer', 'bow', [-4080, 400], 'HH Kreegan II C', 48, facing='w')
    sac('spine_w', 0, 560, 220)
    sac('spine_w', 2, 560, 220)
    spawn('spine_w', 'spine_w', [-2576, 0], 3)
    bowl('gal_w1', [-1600, -380], 500)
    for x, y in ((-4600, 1100), (-3560, 1100), (-4080, 2260)):
        bowl('warrens_n', [x, y], 500)
    pack('warrens_n_b', 'warrens_n', [-4300, 1700], 'HH Kreegan II B', 41, 2)
    pack('warrens_n_c', 'warrens_n', [-3800, 1500], 'HH Kreegan II C', 41, 2)
    spawn('warrens_n', 'warrens_n', [-4080, 1250], 1)
    chest('warrens', 'warrens_n', [-4560, 2200], wc, 4, facing=0)
    sac('cells', 1, 352, 200, 400)
    chest('cells', 'cells', [-5300, 1600], gz, 3, 4000, facing=0)
    for k, s in enumerate((480, 1440, 2400)):
        sac('walk_nw', 0, s, 220)
    spawn('walk_nw', 'walk_nw', [-2000, 2208], 1)
    bowl('gal_n1', [-380, 2260], 800)
    bowl('gal_n1', [348, 2260], 800)
    lights.append({'id': 'light:gal_n1_rail', 'room': 'room:gal_n1', 'at': [0, 1330], 'height': 60, 'radius': 750,
                   'color': FIRE})
    spawn('gal_n1', 'gal_n1', [0, 1900], 3)
    spawn('crack_w', 'crack', [-500, 3000], 3)
    spawn('crack_e', 'crack', [500, 3200], 3)
    mon('crack_overseer', 'crack', [0, 3400], 'HH Kreegan II C', 48, facing='s')
    # V-DL (#16): the fall is molten lava (a fall, common.lava_falls), 512 wide, not a stretched ichor pane.
    pane(R['room:crack'], 2, 1280 - 256, 1280 + 256, 16, 1180, LAVA, frame=DRESSED)
    lights += [{'id': 'light:fall', 'room': 'room:crack', 'at': [0, 3600], 'height': 260, 'radius': 1000,
                'color': [255, 70, 36], 'pulse': {'intensity': [0.75, 1.0], 'frequency': 0.3}},
               {'id': 'light:fall_top', 'room': 'room:crack', 'at': [0, 3700], 'height': 900, 'radius': 700,
                'color': [255, 60, 30]}]
    lights.append({'id': 'light:crack_sky', 'room': 'room:crack', 'at': [0, 3500], 'height': 1300, 'radius': 1400,
                   'color': [200, 70, 50]})
    bowl('nav', [-2400, 2780], 500)
    lights.append({'id': 'light:nav_eye', 'room': 'room:nav', 'at': [-2450, 3120], 'height': 300, 'radius': 600,
                   'color': [255, 120, 60], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.2}})
    mon('nav_noble', 'nav', [-1900, 3120], 'HH Noble A', 42, facing='w')
    chest('nav', 'nav', [-1500, 3450], gz, 3, facing=270)
    conduit_lights = {}

    def conduit(k, room, at, guards):
        mon(f'conduit_{k}', room, at, 'HH Throne Conduit B', 90 + k, immobile=True)
        conduit_lights[k] = f'light:conduit_{k}'
        lights.append({'id': f'light:conduit_{k}', 'room': 'room:' + room, 'at': at, 'height': 380, 'radius': 800,
                       'color': GREEN, 'pulse': {'intensity': [0.5, 1.0], 'frequency': 0.8}})
        for g in guards:
            mon(*g)

    sac('conduit_n', 0, 900, 240, 550)
    sac('conduit_n', 2, 300, 240, 550)
    conduit(1, 'conduit_n', [1936, 3120], [('cn_noble', 'conduit_n', [1600, 2900], 'HH Noble C', 43),
                                          ('cn_lancer_1', 'conduit_n', [2300, 2900], 'HH Lancer C', 43),
                                          ('cn_lancer_2', 'conduit_n', [2300, 3350], 'HH Lancer C', 43)])
    for s in (480, 1440, 2400):
        sac('walk_ne', 0, s, 220)
    spawn('walk_ne', 'walk_ne', [2000, 2208], 1)
    pack('vent_n', 'vent_n', [4080, 1700], 'HH Pyre-Gog II C', 44, 3)
    chest('vent_n', 'vent_n', [4560, 2200], bc, 3, facing=180)
    for x, y in ((4600, -800), (4600, 800), (3560, -800), (3560, 800)):
        bowl('stern', [x, y], 600)
    spawn('stern', 'stern', [4080, 0], 1)
    mon('stern_overseer', 'stern', [3700, 0], 'HH Kreegan II C', 48, facing='w')
    lights += [{'id': f'light:engine_{k}', 'room': 'room:stern', 'at': [4080, y], 'height': 420, 'radius': 500,
                'color': [255, 110, 40], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.3}}
               for k, y in enumerate((560, -560))]
    sac('spine_e', 0, 1136, 220)
    sac('spine_e', 2, 1136, 220)
    spawn('spine_e', 'spine_e', [2576, 0], 3)
    bowl('gal_e1', [1600, 380], 500)
    spawn('vent_s', 'vent_s', [4080, -1700], 1)
    chest('vent_s', 'vent_s', [4560, -2200], gz, 3, facing=180)
    for s in (480, 1440, 2400):
        sac('walk_se', 2, s, 220)
    spawn('walk_se', 'walk_se', [2000, -2208], 3)
    bowl('gal_s1', [-380, -2292], 500)
    bowl('gal_s1', [348, -2260], 500)
    spawn('gal_s1', 'gal_s1', [0, -1900], 1)
    for s in (480, 1440, 2400):
        sac('walk_sw', 2, s, 220)
    spawn('walk_sw', 'walk_sw', [-2000, -2208], 1)
    for x, y in ((-4600, -1100), (-3560, -1100), (-4080, -2260)):
        bowl('warrens_s', [x, y], 500)
    pack('warrens_s', 'warrens_s', [-4000, -1700], 'HH Lancer B', 45, 4, spread=160)
    chest('barracks', 'warrens_s', [-4560, -2230], wc, 4, facing=0)
    for x, y in ((-1150, -2500), (1150, -2500), (-1150, -3480), (1150, -3480)):
        bowl('trophy', [x, y], 600)
    pack('trophy_n', 'trophy', [-300, -3000], 'HH Noble B', 46, 2, spread=150)
    mon('trophy_pit', 'trophy', [500, -3100], 'HH Pit Lord II B', 46, facing='n')
    chest('trophy_cage', 'trophy', [-1100, -3000], sc, 3, facing=0)
    chest('trophy_coffer', 'trophy', [-700, -3480], wc, 4, facing=90)
    chest('trophy_vault', 'trophy_vault', [1900, -3150], gz, 3, 5000, facing=180)
    spawn('gut_stair', 'gut_stair', [-2784, 650], 2)
    spawn('sinew_stair', 'sinew_stair', [2784, -650], 3)
    sac('gut_stair', 1, 760, 220)
    sac('sinew_stair', 3, 760, 220)

    # ---- deck 2 ----
    for key, xs in (('pumps_w', (-3300, -1850)), ('pumps_e', (1850, 3300))):
        for k, x in enumerate(xs):
            # The ichor sight-tubes on the long walls.
            r = R['room:' + key]
            at0 = 400 if (k == 0) == (key == 'pumps_w') else 1200
            pane(r, 2 if k else 0, at0, at0 + 96, 160, 480, ICHOR)
            lights.append({'id': f'light:{key}_tube_{k}', 'room': 'room:' + key,
                           'at': wall_point(r['outline'], 2 if k else 0, at0 + 48, 64),
                           'height': 320, 'radius': 500, 'color': [235, 52, 36],
                           'pulse': {'intensity': [0.6, 1.0], 'frequency': 1.0}})
    spawn('pumps_w', 'pumps_w', [-2576, 0], 2)
    pack('pumps_w_bloat', 'pumps_w', [-2576, 250], 'HH Bile Bloat II C', 48, 2, spread=300, above_floor=200)
    spawn('pumps_e', 'pumps_e', [2576, 0], 2)
    pack('pumps_e_bloat', 'pumps_e', [2576, 250], 'HH Bile Bloat II C', 48, 2, spread=300, above_floor=200)
    sac('gal_w2', 0, 224, 250)
    lights.append({'id': 'light:black_pool', 'room': 'room:bladder', 'at': [-4080, 0], 'height': 30, 'radius': 900,
                   'color': [120, 200, 60], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.15}})
    decorations.append({'id': 'deco:x_pool_black', 'room': 'room:bladder', 'at': [-4080, 440],
                        'decoration': 'hh_ichor_pool'})
    pack('bladder_bloat', 'bladder', [-4080, -500], 'HH Bile Bloat II C', 48, 2, spread=300, above_floor=200)
    sac('bladder', 1, 400, 260)
    sac('bladder', 3, 1500, 260)
    for k, (x, y) in enumerate([(-4400, 1300), (-3760, 1300), (-4400, 2000), (-3760, 2000)]):
        mon(f'nursery_egg_{k + 1}', 'nursery', [x, y], 'HH Egg Cluster II A', 50, floor_height=-800)
        lights.append({'id': f'light:vat_n{k + 1}', 'room': 'room:nursery', 'at': [x, y], 'height': 60, 'radius': 600,
                       'color': [235, 52, 36], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.3 + 0.05 * k}})
    mon('nursery_mother', 'nursery', [-4080, 1650], 'HH Brood II D', 50, facing='s')
    chest('nursery', 'nursery', [-4600, 1650], gz, 3, facing=0)
    pack('artery_nw', 'artery_nw', [-2000, 2208], 'HH Crawler II C', 51, 3, spread=90)
    sac('artery_nw', 0, 900, 220)
    sac('artery_nw', 0, 2000, 220)
    spawn('gal_n2', 'gal_n2', [0, 1900], 2)
    sac('gal_n2', 1, 300, 250)
    decorations.append({'id': 'deco:fount', 'room': 'room:font', 'at': [0, 3000], 'decoration': 'hh_hive_fount'})
    lights.append({'id': 'light:fount', 'room': 'room:font', 'at': [0, 3000], 'height': 260, 'radius': 700,
                   'color': [255, 90, 50], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.3}})
    spawn('font_w', 'font', [-800, 3000], 2)
    spawn('font_e', 'font', [800, 3000], 2)
    sac('marrow_sac', 1, 330, 180, 400)
    chest('marrow_g', 'marrow_sac', [-2400, 3000], gz, 4, facing=0)
    chest('marrow_b', 'marrow_sac', [-1500, 3000], bc, 3, facing=180)
    spawn('artery_ne', 'artery_ne', [1500, 2208], 2)
    sac('artery_ne', 0, 900, 220)
    sac('artery_ne', 0, 2000, 220)
    mon('forge_bulwark', 'forge', [3150, 880], 'HH Bulwark C', 52, facing='w')
    spawn('forge', 'forge', [2000, 1250], 1)
    chest('forge', 'forge', [3250, 1250], wc, 4, facing=180)
    for k, (x, y) in enumerate(((2100, 704), (3100, 704), (2600, 1824))):
        lights.append({'id': f'light:forge_chan_{k}', 'room': 'room:forge', 'at': [x, y], 'height': 40, 'radius': 800,
                       'color': [255, 110, 40], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.25}})
    lights.append({'id': 'light:anvil', 'room': 'room:forge', 'at': [2592, 1264], 'height': 260, 'radius': 800,
                   'color': [255, 110, 40], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.5}})
    pack('gland_bloat', 'gland_ne', [4080, 1300], 'HH Bile Bloat II C', 48, 2, spread=250, above_floor=200)
    pack('gland_crawl', 'gland_ne', [3700, 2250], 'HH Crawler II C', 48, 3, spread=80)
    lights += [{'id': f'light:bile_{k}', 'room': 'room:gland_ne', 'at': [x, 1680], 'height': 40, 'radius': 600,
                'color': [200, 230, 60], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.2}}
               for k, x in enumerate((3850, 4300))]
    sac('gal_e2', 2, 224, 250)
    for x, y in ((4600, -800), (4600, 800), (3560, -800), (3560, 800)):
        bowl('arming', [x, y], 500)
    pack('arming', 'arming', [4080, 300], 'HH Lancer C', 53, 4, spread=180)
    mon('arming_noble', 'arming', [4080, -400], 'HH Noble B', 53, facing='w')
    chest('arming', 'arming', [4600, 0], bc, 3, facing=180)
    pack('press_crawl', 'press', [3800, -1500], 'HH Crawler II C', 48, 3, spread=80)
    spawn('press', 'press', [4300, -1800], 2)
    chest('press', 'press', [4600, -1100], gz, 3, facing=180)
    lights += [{'id': f'light:press_{k}', 'room': 'room:press', 'at': [x, -2300], 'height': 120, 'radius': 450,
                'color': [200, 230, 60]} for k, x in enumerate((3700, 4400))]
    sac('ballast_cache', 3, 352, 180, 400)
    chest('ballast_cache', 'ballast_cache', [5300, -1760], gz, 3, facing=180)
    spawn('artery_se', 'artery_se', [2000, -2208], 2)
    sac('artery_se', 2, 900, 220)
    sac('artery_se', 2, 2000, 220)
    conduit(2, 'conduit_s', [0, -3000], [('cs_noble', 'conduit_s', [-400, -2800], 'HH Noble C', 47),
                                        ('cs_pit', 'conduit_s', [400, -2800], 'HH Pit Lord II C', 47)])
    spawn('gal_s2', 'gal_s2', [0, -1900], 2)
    sac('gal_s2', 3, 300, 250)
    pack('artery_sw', 'artery_sw', [-2000, -2208], 'HH Crawler II C', 48, 3, spread=80)
    sac('artery_sw', 2, 900, 220)
    sac('artery_sw', 2, 2000, 220)
    for k, (x, y) in enumerate([(-4400, -2050), (-3760, -2050), (-3760, -1310)]):
        mon(f'spawning_egg_{k + 1}', 'spawning', [x, y], 'HH Egg Cluster II A', 54, floor_height=-800)
        lights.append({'id': f'light:vat_s{k + 1}', 'room': 'room:spawning', 'at': [x, y], 'height': 60, 'radius': 400,
                       'color': [235, 52, 36], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.3 + 0.05 * k}})
    spawn('spawning', 'spawning', [-4450, -1300], 2)
    spawn('keel_stair', 'keel_stair', [-2784, -700], 2)
    sac('keel_stair', 1, 760, 220)

    # ---- deck 3 ----
    pack('keel_mid', 'keel_mid', [-2300, 0], 'HH Lancer C', 55, 2, spread=200)
    mon('keel_pit', 'keel_mid', [-1950, 0], 'HH Pit Lord II C', 55, facing='w')
    bowl('keel_mid', [-3300, -340], 650)
    bowl('keel_mid', [-3300, 340], 650)
    bowl('keel_mid', [-1850, -340], 600)
    bowl('keel_mid', [-1850, 340], 600)
    bowl('approach_w', [-1600, -380], 600)
    bowl('approach_w', [-1600, 380], 600)
    bowl('approach_s', [-380, -2280], 600)
    bowl('approach_s', [380, -2280], 600)
    # The atrium: the Hierarch on his dais; the fire bowls on the perimeter walk; the reactor's glow.
    mon('hierarch', 'atrium', [-540, 0], 'HH Hierarch', 90, facing='w', leash=640, name='The Hierarch',
        carries=11410)  # H-106: the Siphoner, in his corpse
    for x, y in ((-1000, -700), (-1000, 700), (1000, -700), (1000, 700)):
        bowl('atrium', [x, y], 700)
    lights.append({'id': 'light:reactor', 'room': 'room:atrium', 'at': list(ORB), 'height': 520, 'radius': 1400,
                   'color': [255, 140, 50], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.25}})
    for k, (x, y) in enumerate(((700, 700), (-700, 700), (-700, -700), (700, -700))):
        lights.append({'id': f'light:pit_{k + 1}', 'room': 'room:atrium', 'at': [x, y], 'height': 40, 'radius': 900,
                       'color': [255, 70, 30], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.2 + 0.03 * k}})
        lights.append({'id': f'light:pit_dim_{k + 1}', 'room': 'room:atrium', 'at': [x, y], 'height': 40,
                       'radius': 600, 'color': [140, 30, 16], 'on': False})
    for k, y in enumerate((-180, -60, 60, 180)):
        lights.append({'id': f'light:socket_{k + 1}', 'room': 'room:atrium', 'at': [THRONE[0] + 80, y], 'height': 420,
                       'radius': 260, 'color': GREEN, 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.8}})
    # Balcony lights on the arcade tiers (lit bays and dark gaps, seen from the galleries).
    for k, (x, y) in enumerate(((-1100, 600), (1100, -600), (600, 1100), (-600, -1100))):
        lights.append({'id': f'light:arcade_{k + 1}', 'room': 'room:atrium', 'at': [x, y], 'height': 1100,
                       'radius': 520, 'color': FIRE})
    for x in (-380, 380):
        bowl('regalia', [x, 2260], 500)
    chest('regalia_coffer', 'regalia', [-300, 1700], wc, 4, 10000, facing=0)
    chest('regalia_cage', 'regalia', [300, 1700], sc, 3, facing=180)
    sac('hierarch_cache', 1, 300, 200, 400)
    chest('hierarch_cache', 'hierarch_cache', [1000, 1800], gz, 4, facing=180)
    lights.append({'id': 'light:root_drip', 'room': 'room:reactor_root', 'at': [1472, 0], 'height': 300,
                   'radius': 450, 'color': [235, 52, 36]})
    for k, x in enumerate((1900, 2350, 2800, 3250)):
        lights.append({'id': f'light:descent_{k}', 'room': 'room:descent', 'at': [x, 0], 'height': 60,
                       'radius': 650, 'color': [255, 90, 30], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.2}})
    for k, y in enumerate((-400, 400)):
        lights.append({'id': f'light:mouth_{k}', 'room': 'room:descent_mouth', 'at': [3900, y], 'height': 40,
                       'radius': 500, 'color': [255, 90, 30], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.22}})
    spawn('keel_w', 'keel_w', [-2000, -2208], 2)
    sac('keel_w', 2, 900, 220)
    sac('keel_w', 2, 2000, 220)
    spawn('keel_e', 'keel_e', [2000, -2208], 3)
    sac('keel_e', 2, 900, 220)
    sac('keel_e', 2, 2000, 220)
    conduit(4, 'incubator', [4080, -1680], [('inc_mother', 'incubator', [3800, -1300], 'HH Brood II D', 56)])
    for k, (x, y) in enumerate([(3700, -2100), (4450, -2100), (4450, -1250)]):
        mon(f'incubator_egg_{k + 1}', 'incubator', [x, y], 'HH Egg Cluster II A', 56)
    lights += [{'id': f'light:pods_{k}', 'room': 'room:incubator', 'at': [x, -1250], 'height': 200, 'radius': 600,
                'color': [190, 210, 70]} for k, x in enumerate((3700, 4450))]
    chest('incubator', 'incubator', [3600, -1100], gz, 3, facing=0)
    pack('brood_pit', 'brood_pit', [-4080, -1300], 'HH Brood II B', 57, 6, spread=220)
    sac('brood_pit', 0, 300, 220)
    carve(by['room:brood_pit'], 3, 296, 392, 0, 320)
    switches.append(hive_button(id='switch:lift', room='room:brood_pit', wall='west', along=0.25, height=130))
    lights.append(button_light('switch:lift', 'room:brood_pit', [-4656, -1336], 130))     # lane BT
    # The lift's top stop: a lever on the shaft wall at the Hull Deck (the rider can send it down again).
    # (on the Lancer Barracks' west wall beside the lift's iris: the barracks' west wall runs south to north).
    carve(by['room:warrens_s'], 3, 320, 416, 0, 320)
    switches.append(hive_button(id='switch:lift_top', room='room:warrens_s', at=[-4704, -1360], height=130))
    lights.append(button_light('switch:lift_top', 'room:warrens_s', [-4656, -1360], 130))     # lane BT
    pack('ballast_bloat', 'ballast', [-4080, 0], 'HH Bile Bloat II C', 48, 2, spread=250, above_floor=200)
    pack('ballast_crawl', 'ballast', [-3600, 800], 'HH Crawler II C', 48, 3, spread=80)
    sac('ballast', 1, 500, 220)
    sac('ballast', 3, 1400, 220)
    conduit(3, 'spore_hold', [-4080, 1680], [('sp_noble', 'spore_hold', [-3700, 1300], 'HH Noble C', 58)])
    pack('spore_crawl', 'spore_hold', [-4450, 1300], 'HH Crawler II C', 58, 4, spread=110)
    sac('spore_hold', 1, 300, 220)
    sac('shed_store', 1, 352, 180, 400)
    chest('shed_store', 'shed_store', [-5300, 1600], gz, 3, facing=0)
    spawn('keel_n', 'keel_n', [-2000, 2208], 3)
    sac('keel_n', 0, 900, 220)
    sac('keel_n', 0, 2000, 220)
    chest('keel_n', 'keel_n', [-650, 2208], gz, 3, facing=180)
    sac('lift', 3, 450, 300)
    sac('lift', 3, 450, 1800)

    casks = [('cells', 'cells', [-5300, 1300], 'luck'), ('nav', 'nav', [-1500, 2780], 'intellect'),
             ('barracks', 'warrens_s', [-4600, -1100], 'might'),
             ('trophy_vault', 'trophy_vault', [1450, -2750], 'accuracy'),
             ('arming', 'arming', [4600, -800], 'accuracy'), ('ballast_cache', 'ballast_cache', [5300, -1500], 'speed'),
             ('regalia', 'regalia', [0, 2250], 'personality'), ('shed_store', 'shed_store', [-5300, 1300], 'endurance')]
    for key, rm, at, stat in casks:
        decorations.append({'id': f'deco:cask_{key}', 'room': 'room:' + rm, 'at': at,
                            'decoration': f'hh_ichor_cask_{stat}'})

    doors = []
    for lk in P.links:
        a, b = lk.a.split(':')[1], lk.b.split(':')[1]
        oid = f'open:{a}_{b}'
        if lk.kind == 'iris':
            doors.append({'id': f'door:{a}_{b}', 'opening': oid, 'kind': 'slide_up', 'leaves': 2, 'surface': IRIS,
                          'speed': 192})
        elif lk.kind == 'secret':
            doors.append({'id': f'door:{b}', 'opening': oid, 'secret': True, 'surface': CHITIN if b in
                          ('cells', 'hierarch_cache', 'trophy_vault') else SKIN, 'tile': True})
    doors += [
        {'id': 'door:throne_w', 'opening': 'open:approach_w_atrium', 'kind': 'slide_up', 'leaves': 2,
         'surface': IRIS, 'speed': 128},
        {'id': 'door:throne_s', 'opening': 'open:approach_s_atrium', 'kind': 'slide_up', 'leaves': 2,
         'surface': IRIS, 'speed': 128},
        {'id': 'door:regalia', 'opening': 'open:atrium_regalia', 'kind': 'slide_up', 'leaves': 2, 'surface': IRIS,
         'speed': 128},
        {'id': 'door:reactor_root', 'opening': 'open:atrium_reactor_root', 'kind': 'slide_up', 'leaves': 2,
         'surface': IRIS, 'speed': 160},
        {'id': 'door:lift_top', 'opening': 'open:lift_warrens_s', 'kind': 'slide_up', 'leaves': 2, 'surface': IRIS,
         'speed': 160},
    ]
    # The reactor's horn cage: eight ribs round the orb, one mover; it sinks when the Hierarch dies.
    ribs = []
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        ribs.append([q(ORB[0] + CAGE_R * math.cos(a)), q(ORB[1] + CAGE_R * math.sin(a))])
    movers = [{'id': 'mover:cage', 'room': 'room:atrium', 'at': ribs[0], 'size': [56, 56], 'height': 1024,
               'floor_height': -1472, 'travel': [0, 0, -1040], 'speed': 160, 'surface': HORN, 'top_surface': HORN,
               'parts': [{'at': p, 'size': [56, 56], 'height': 1024} for p in ribs[1:]],
               'notes': 'The reactor\'s cage of horn ribs: sinks into the dais when the Hierarch dies.'},
              {'id': 'mover:hammer', 'room': 'room:forge', 'at': [2592, 1264], 'size': [256, 192], 'bottom': 520,
               'floor_height': -768,
               'height': 160, 'travel': [0, 0, -320], 'speed': 384, 'auto_return_seconds': 1.5, 'surface': HORN,
               'top_surface': HORN,
               'parts': [{'at': [2400, 1264], 'size': [128, 96], 'height': 220, 'bottom': 440},
                         {'at': [2784, 1264], 'size': [128, 96], 'height': 220, 'bottom': 440}],
               'notes': 'The Bio-forge\'s horn hammer (a crescent: a head and two horn tips): an idle stroke.'}]
    lifts = [{'id': 'lift:sinew', 'room': 'room:lift', 'at': [-5072, -1760], 'size': [656, 768], 'travel': 1536,
              'speed': 256, 'surface': FLESH, 'notes': 'The Sinew Lift: the Brood Pit lever sends it up.'},
             {'id': 'lift:sphincter', 'room': 'room:brood_pit', 'at': [-4080, -1680], 'size': [320, 320],
              'travel': 768, 'speed': 1024, 'state': 'up', 'trap': True, 'surface': SKIN,
              'notes': 'The Spawning Vats\' sphincter: a trapdoor plugging the hole until the rim event drops it.'}]
    plates = [
        {'id': 'plate:bow', 'room': 'room:bow', 'outline': rect(-3600, -192, -3472, 192)},
        {'id': 'plate:first_look', 'room': 'room:gal_w1', 'outline': rect(-1500, -192, -1360, 192)},
        {'id': 'plate:heart_w', 'room': 'room:atrium', 'outline': rect(-1200, -144, -1100, 144)},
        {'id': 'plate:heart_s', 'room': 'room:atrium', 'outline': rect(-144, -1200, 144, -1100)},
        {'id': 'plate:rim', 'room': 'room:spawning', 'outline': rect(-4240, -1500, -3920, -1420)},
        {'id': 'plate:nursery', 'room': 'room:nursery', 'outline': rect(-4208, 1008, -3952, 1100)},
        {'id': 'plate:spawning', 'room': 'room:spawning', 'outline': rect(-4208, -1100, -3952, -1010)},
        {'id': 'plate:spawning_e', 'room': 'room:spawning', 'outline': rect(-3600, -2336, -3472, -2080)},
        {'id': 'plate:incubator', 'room': 'room:incubator', 'outline': rect(3472, -2336, 3600, -2080)},
    ]
    destructibles = [
        {'id': 'destructible:reactor', 'of': 'platform:orb', 'hp': 3000, 'material': 'glass', 'damage': False,
         'effect_scale': 3, 'on_destroyed': 'evt:reactor_dies'},
    ]
    arrivals = [{'entrance': 'entrance:from_d14', 'room': 'room:descent_mouth', 'at': [3800, 0], 'facing': 'w'}]
    sounds = [{'id': 'sound:reactor', 'room': 'room:atrium', 'at': list(ORB), 'height': 500,
               'sound': 'hesper/hh_amb_hiveship.wav', 'radius': 4800, 'inner_radius': 900, 'volume': 0.55}]
    objs = {'format': 0, 'start': {'room': 'room:breach', 'at': [-5300, 0], 'facing': 'e'}, 'arrivals': arrivals,
            'doors': doors, 'lifts': lifts, 'movers': movers, 'plates': plates, 'lights': lights,
            'switches': switches, 'monsters': monsters, 'spawns': spawns, 'chests': chests,
            'decorations': decorations, 'destructibles': destructibles, 'sounds': sounds,
            'exits': [{'id': 'exit:door', 'room': 'room:breach', 'wall': 5, 'size': [256, 256], 'surface': IRIS,
                       'to': 'exit:vharakesh'},
                      {'id': 'exit:d14', 'room': 'room:descent_mouth', 'wall': 'east', 'size': [256, 256],
                       'surface': IRIS, 'to': 'exit:d14'}]}
    return objs, casks, chests, conduit_lights


# ---------------------------------------------------------------------------------------------------------- wiring

def liquid_timer(var, floors, kind, amount):
    checks = ' or '.join(f'math.abs(z - ({f})) <= 12' for f in floors)
    return {'id': f'evt:{var}', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'condition': {'map_var': var},
            'effects': [{'lua': 'local _, _, z = evt.GetPartyPosition()\n'
                                f'if not ({checks}) then SetValue(MapVar("{var}"), 0) return end\n'
                                f'evt.DamagePlayer(Players.All, const.Damage.{kind}, {amount})'}]}


def wiring(casks, chests, conduit_lights):
    dead = lambda g: {'kills': {'group': g}}  # noqa: E731
    ichor_levels = [f'level:pit_{k}' for k in range(1, 5)] + [f'level:vat_n{k}' for k in range(1, 5)] + \
        [f'level:vat_s{k}' for k in range(1, 4)] + ['level:chan_s', 'level:chan_n', 'level:fall_pool'] + \
        [f'level:ring_{d}' for d in 'nswe']
    count = ('local n = 0\n'
             'for g = 91, 94 do if evt.CheckMonstersKilled(1, g, 0) then n = n + 1 end end\n')
    ev = [
        {'id': 'evt:arrive', 'preset': 'text', 'trigger': 'load', 'once': True,
         'text': 'The Hive-Ship. It crashed alive, and it is still breathing.'},
        {'id': 'evt:exit', 'preset': 'exit', 'source': 'exit:door', 'title': 'Vharakesh'},
        {'id': 'evt:to_d14', 'preset': 'exit', 'source': 'exit:d14', 'title': 'The Descent'},
        {'id': 'evt:bow_text', 'preset': 'script', 'trigger': 'step', 'source': 'plate:bow', 'once': True,
         'effects': [{'text': 'The ship is alive. It breathes through its walls.'}]},
        {'id': 'evt:first_look', 'preset': 'script', 'trigger': 'step', 'source': 'plate:first_look', 'once': True,
         'effects': [{'set': {'var': {'map_var': 'seen_hierarch'}, 'value': 1}},
                     {'message': 'Far below, the reactor burns in a cage of horn. Before it, on a throne of chitin, '
                                 'the Hierarch. Cables run from his spine down through the walls, into the ship\'s '
                                 'roots.'}]},
    ]
    # The conduit hunt (H-74): each death counts; the fourth opens both throne irises (shield links fall with them).
    for k in range(1, 5):
        ev.append({'id': f'evt:conduit_{k}_dead', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'once': True,
                   'condition': dead(90 + k),
                   'effects': [{'lights_off': [conduit_lights[k], f'light:socket_{k}']},
                               {'shake': {'strength': 0.6, 'seconds': 1}},
                               {'lua': count + 'SetValue(MapVar("conduits"), n)\n'
                                       'evt.StatusText(tr("A throne conduit tears loose. The Hierarch\'s cables '
                                       'flicker. ({count} of 4)", {count = n}))'}]})
    ev += [
        {'id': 'evt:irises_open', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'once': True,
         'condition': {'all': [dead(91), dead(92), dead(93), dead(94)]},
         'opens': ['door:throne_w', 'door:throne_s'],
         'effects': [{'shake': {'strength': 0.8, 'seconds': 1.5}},
                     {'text': 'The last conduit dies. Deep in the keel, the throne irises unclench.'}]},
        {'id': 'evt:iris_w', 'preset': 'door', 'source': 'door:throne_w', 'title': 'Throne iris',
         'condition': {'all': [dead(91), dead(92), dead(93), dead(94)]}, 'action': 'open',
         'locked_text': "The iris is clenched shut. The throne's cables hold it, fed by the four Conduit Roots."},
        {'id': 'evt:iris_s', 'preset': 'door', 'source': 'door:throne_s', 'title': 'Throne iris',
         'condition': {'all': [dead(91), dead(92), dead(93), dead(94)]}, 'action': 'open',
         'locked_text': "The iris is clenched shut. The throne's cables hold it, fed by the four Conduit Roots."},
        {'id': 'evt:heart_enter', 'preset': 'script', 'trigger': 'step', 'source': 'plate:heart_w',
         'sources': ['plate:heart_s'], 'once': True,
         'effects': [{'set': {'var': {'map_var': 'in_heart'}, 'value': 1}},
                     {'message': "The Hierarch rises. 'You cut my ship's roots. Now face its crown.'"}]},
        # The duel's Noble summons (cap 4) are the Hierarch's own behaviour (world/behaviors/hierarch.lua, V-W); at a
        # third of his health it runs Hesper.hierarchFalter -> Hesper.callMapHook('hierarch_falter') -> this event.
        {'id': 'evt:hierarch_falter', 'preset': 'script', 'trigger': 'call', 'title': 'hook:hierarch_falter',
         'effects': [{'set': {'var': {'map_var': 'falter'}, 'value': 1}},
                     {'text': 'The Hierarch tears his cables free.'}],
         'notes': 'V-W map hook (lanes/V-D2.md): haste and melee are the behaviour\'s; the map shows the line.'},
        {'id': 'evt:hierarch_dead', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'once': True,
         'condition': dead(90), 'opens': ['door:regalia', 'mover:cage'],
         'effects': [{'set': {'var': {'map_var': 'in_heart'}, 'value': 0}},
                     {'breakable': 'destructible:reactor'},
                     {'shake': {'strength': 0.8, 'seconds': 1.5}}]},   # lane VO: the Lantern's Hierarch line
        {'id': 'evt:regalia_locked', 'preset': 'door', 'source': 'door:regalia', 'title': 'Iris',
         'condition': dead(90), 'action': 'open', 'locked_text': 'The iris answers only to the Hierarch.'},
        {'id': 'evt:root_locked', 'preset': 'door', 'source': 'door:reactor_root', 'title': 'Iris',
         'condition': {'map_var': 'reactor_dead'}, 'action': 'open',
         'locked_text': "The reactor's roots hold the keel shut. They let go only when the reactor itself breaks."},
        {'id': 'evt:reactor_dies', 'preset': 'script', 'trigger': 'call',
         'effects': [{'set': {'var': {'map_var': 'reactor_dead'}, 'value': 1}},
                     {'cinematic': {'id': 'cinematic:reactor_dies', 'then': 'evt:reactor_after'}}]},
        {'id': 'evt:reactor_cue', 'preset': 'script', 'trigger': 'call',
         'effects': [{'lights_off': ['light:reactor', 'light:pit_1', 'light:pit_2', 'light:pit_3', 'light:pit_4',
                                     'light:socket_1', 'light:socket_2', 'light:socket_3', 'light:socket_4']},
                     {'lights_on': ['light:pit_dim_1', 'light:pit_dim_2', 'light:pit_dim_3', 'light:pit_dim_4']}]},
        {'id': 'evt:reactor_after', 'preset': 'script', 'trigger': 'call', 'opens': ['door:reactor_root'],
         'effects': [{'text': "The reactor tears itself apart. Under the Reactor Root, the ship's keel splits open: "
                              'the Descent.'},
                     {'lua': 'Hesper.shipKilled()'}],
         'notes': 'V-W (hesper_crown.lua): Kill the Ship, d13_cleared 120043, the crater shaft opens.'},
        {'id': 'evt:ship_spent', 'preset': 'script', 'trigger': 'load', 'condition': {'qbit': CLEARED_BIT},
         'effects': [{'destroy': 'destructible:reactor'},
                     {'set': {'var': {'map_var': 'reactor_dead'}, 'value': 1}},
                     {'lights_off': ['light:reactor', 'light:pit_1', 'light:pit_2', 'light:pit_3', 'light:pit_4']},
                     {'lights_on': ['light:pit_dim_1', 'light:pit_dim_2', 'light:pit_dim_3', 'light:pit_dim_4']}]},
        # The Spawning Vats' sphincter: stepping on its rim drops the trapdoor; the party falls to the Brood Pit.
        {'id': 'evt:vats_rim', 'preset': 'script', 'trigger': 'step', 'source': 'plate:rim', 'once': True,
         'closes': ['lift:sphincter'], 'effects': [{'text': 'The floor ripples.'}]},
        {'id': 'evt:lift_lever', 'preset': 'switch', 'source': 'switch:lift', 'title': 'Lift button',
         'toggles': ['lift:sinew'], 'opens': ['door:lift_top'],
         'effects': [{'set': {'var': {'map_var': 'lift_up'}, 'value': 1}}],
         'text': 'Muscle tightens in the shaft; the platform moves.'},
        {'id': 'evt:lift_lever_top', 'preset': 'switch', 'source': 'switch:lift_top', 'title': 'Lift button',
         'toggles': ['lift:sinew'], 'text': 'Muscle tightens in the shaft; the platform moves.'},
        {'id': 'evt:lift_locked', 'preset': 'door', 'source': 'door:lift_top', 'title': 'Iris',
         'condition': {'map_var': 'lift_up'}, 'action': 'open',
         'locked_text': 'A clenched iris, worked from below: a button by the Sinew Lift in the Brood Pit.'},
        {'id': 'evt:hammer', 'preset': 'script', 'trigger': 'timer', 'every': 5, 'opens': ['mover:hammer'],
         'effects': [{'set': {'var': {'map_var': 'hammer'}, 'value': 1}}],
         'notes': 'The Bio-forge hammer\'s idle stroke (it returns by itself).'},
        # Liquids: on stepping into one the burn starts; the timer ends it once the party's feet leave its level.
        {'id': 'evt:ichor_on', 'preset': 'script', 'trigger': 'step', 'source': ichor_levels[0],
         'sources': ichor_levels[1:], 'effects': [{'set': {'var': {'map_var': 'in_ichor'}, 'value': 1}},
                                                  {'text': 'The ichor burns!'}]},
        liquid_timer('in_ichor', ICHOR_FLOORS, 'Fire', 10),
        {'id': 'evt:bile_on', 'preset': 'script', 'trigger': 'step', 'source': 'level:bile',
         'effects': [{'set': {'var': {'map_var': 'in_bile'}, 'value': 1}}, {'text': 'The bile eats at you!'}]},
        liquid_timer('in_bile', BILE_FLOORS, 'Body', 10),
        {'id': 'evt:tar_on', 'preset': 'script', 'trigger': 'step', 'source': 'level:tar',
         'effects': [{'set': {'var': {'map_var': 'in_tar'}, 'value': 1}}, {'text': 'The tar drags at you and burns!'}]},
        liquid_timer('in_tar', TAR_FLOORS, 'Body', 12),
        {'id': 'evt:black_pool', 'preset': 'script', 'source': 'deco:x_pool_black',
         'effects': [{'lua': f"Hesper.drinkFont('black_pool', {cog('deco:x_pool_black')}, 2, {BROOD_GROUP})"}],
         'notes': 'K10 hook: Hive Sight for 2 hours and a brood wave of 6-8 (slot 2), once a day.'},
        {'id': 'evt:ship_font', 'preset': 'script', 'source': 'deco:fount',
         'effects': [{'lua': f"Hesper.drinkFont('ship_fount', {cog('deco:fount')})"}]},
    ]
    # Egg clutches hatch when the party walks in: two Brood per living cluster, once.
    for key, plate, eggs, group, at in (('nursery', 'plate:nursery', 4, 50, (-4080, 1650, -768)),
                                        ('spawning', 'plate:spawning', 3, 54, (-4080, -1700, -768)),
                                        ('incubator', 'plate:incubator', 3, 56, (4080, -1300, -1536))):
        extra = {'sources': ['plate:spawning_e']} if key == 'spawning' else {}
        ev.append({'id': f'evt:{key}_hatch', 'preset': 'script', 'trigger': 'step', 'source': plate, 'once': True,
                   **extra,
                   'condition': {'not': dead(group)},
                   'effects': [{'summon': {'slot': 2, 'at': list(at), 'count': 2 * eggs, 'tier': 'b',
                                           'group': 60}},
                               {'text': 'The egg clusters split. Brood spill out of the vats.'}]})
    for c in chests:
        key = c['id'].split(':')[1]
        ev.append({'id': f'evt:chest_{key}', 'preset': 'chest', 'source': c['id'], 'title': 'Chest'})
    for key, _, _, stat in casks:
        ev.append({'id': f'evt:cask_{key}', 'preset': 'script', 'source': f'deco:cask_{key}',
                   'effects': [{'lua': f"Hesper.drinkCask('{stat}', {cog('deco:cask_' + key)})"}]})
    for lk in P.links:
        a, b = lk.a.split(':')[1], lk.b.split(':')[1]
        if lk.kind == 'iris':
            ev.append({'id': f'evt:door_{a}_{b}', 'preset': 'door', 'source': f'door:{a}_{b}', 'title': 'Iris'})
        elif lk.kind == 'secret':
            ev.append({'id': f'evt:door_{b}', 'preset': 'door', 'source': f'door:{b}', 'title': 'Soft leaf'})
    o, z0 = ORB, -1536
    shots = [
        {'at': [-1300, 0, z0 + 170], 'look_at': [o[0], o[1], z0 + 560], 'seconds': 1.4, 'fov': 70},
        {'at': [0, 1320, 180], 'look_at': [0, 0, z0 + 300], 'seconds': 1.3, 'fov': 74},
        {'at': [-200, -500, z0 + 300], 'look_at': [420, 420, 1600], 'seconds': 1.1, 'fov': 74},
        {'at': [-620, -520, z0 + 260], 'look_at': [o[0], o[1], z0 + 400], 'seconds': 1.6, 'easing': 'smooth',
         'keys': [{'at': [-560, -420, z0 + 220], 'look_at': [o[0], o[1], z0 + 160], 'seconds': 1.6}]},
        {'party': True, 'seconds': 0.4},
    ]
    return {'format': 0,
            'variables': ['conduits', 'in_heart', 'seen_hierarch', 'falter', 'reactor_dead', 'in_ichor', 'in_bile',
                          'in_tar', 'lift_up', 'hammer'],
            'events': ev,
            'cinematics': [{'id': 'cinematic:reactor_dies', 'shots': shots,
                            'cues': [{'at': 0.02, 'shake': 1.0, 'seconds': 3.0},
                                     {'at': 0.6, 'event': 'evt:reactor_cue'}]}]}


def plan_yml():
    return {'format': 0, 'spaces': [{'id': pr.id, 'name': pr.name} for pr in P.rooms],
            'entrances': [{'id': 'entrance:from_d14', 'space': 'room:descent_mouth', 'kind': 'arrival',
                           'facing': 'w', 'how': 'Up the Brood Throne\'s funnel from D14\'s Reactor Breach.'}]}


if __name__ == '__main__':
    rooms_data = rooms()
    objs, casks, chests, conduit_lights = objects(rooms_data['rooms'])
    objs['decorations'] += [d for d in RIB_DECOS if d]
    vdl.save('d13')
    dump(os.path.join(HERE, 'rooms.yml'), rooms_data)
    dump(os.path.join(HERE, 'objects.yml'), objs)
    dump(os.path.join(HERE, 'wiring.yml'), wiring(casks, chests, conduit_lights))
    dump(os.path.join(HERE, 'atmosphere.yml'),
         {'format': 0, 'open_sky': {'mode': 'open', 'sky_texture': 'hh_crown'},
          'notes': 'The atrium\'s tear and the Shell Crack show the eclipsed Crown sky; every other room keeps its roof.'})
    dump(os.path.join(HERE, 'plan.yml'), plan_yml())
    used = standins_used()
    print('wrote rooms.yml objects.yml wiring.yml atmosphere.yml;', f'{len(rooms_data["rooms"])} rooms;',
          'stand-ins:', ', '.join(f'{k} -> {v}' for k, v in sorted(used.items())) or 'none')
