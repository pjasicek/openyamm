#!/usr/bin/env python3
"""D11 The Demon Gate (hh_d11.blv, map 9221): writes rooms.yml, objects.yml, wiring.yml of this Studio project.

Lane V-D1 (map 2), from lane K3b's plan (PLAN.md, plan.py: outlines, floors, ceilings, links) and the paintings
concept/map2/art/d11_a..d (the gate yard, an anchor, the cradle hall, the portal dais). Built with lane KD's kit
(maps/kit.py): the Crown is pure Kreegan (H-68): chitin piers and plates, red panels framed by girders, basalt at the
foot, horn and bone; the Hive's flesh only in the cradle works. The yard, the portal stair and the dais are open to
the eclipsed sky. The Demon Gate itself is built geometry: a ring of horn segments round a molten vortex (a lava
liquid panel standing in for lane V-T's `hh_portal`), two great horns and a crest, four chitin cables to the anchors.

Changes against plan.py (cheapest to undo, NOTES.md): the Portal Stair room is 2,048 wide (the flight stays 896) so
the yard sees the whole ring, as painting d11_a; the Gate Kennels' bone pens are three small rooms off its west
wall (their barred doors need openings); the Hatch Ramp's flat top is its own landing room.

Generated files: change this script, then run it, `oymap fmt` and `oymap validate`.
"""
import math
import os
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from common import hive_button, button_light  # noqa: E402
from common import ROOM_AMBIENT, opening_finishes, exit_frame, ngon, rect, surf, dump, q  # noqa: E402
from kit import (CHITIN, GIRDER, CALM, FLESH, SKIN, BONE, HORN, BASALT, DRESSED, FLOOR, OBSIDIAN, CRUST,  # noqa
                 FLESH_FLOOR, IRIS, JAW, LAVA, TAR, door_spans, hive_bays, rib_vault, horn, arch, IVORY, VEINED)
import vdl  # noqa: E402

RIB_DECOS = []      # lane V-DL: curved rib decorations form() places (objects.yml)
CRADLE = vdl.other('hh_vdl_spawn_cradle', 'hh_vdl_spawn_cradle', 200,
                   collision_model='worlds/hesper/models/collision/hh_spawn_cradle.gltf',
                   light={'radius': 300, 'color': [160, 210, 70]})
import map2_rows  # noqa: E402
from map2_rows import row  # noqa: E402

SKY = {'texture': 'hh_chitpan', 'size': [256, 256], 'sky': True}
IRON = surf('hh_wariron', 256, 256)
# The vortex face: lane V-T's `hh_portal` (a fire vortex round a green-sky world), shown whole on the dead arch's
# door leaf (MAP2_PLAN.md "Tiling and seams": a special piece is never cut).
PORTAL = {'texture': 'hh_portal', 'size': [256, 256], 'fit': True}
D11_CLEARED = 120041              # Shut the Gate's done bit (PLAN.md Directive hooks; lane V-W's kill hook sets it)

SOCKETS = {1: (-2448, 1664), 2: (2448, 1664), 3: (-2320, 5472), 4: (2320, 5472)}
ANCHOR_ROOM = {1: 'bastion_sw', 2: 'bastion_se', 3: 'bastion_nw', 4: 'bastion_ne'}
# The Demon Gate is V-P's `hh_demon_gate` (lanes/V-P.md: 2,048 high, 2,633 wide, 1,072 deep, origin bottom centre,
# front glTF +Z; its ring opening 1,136 x 1,250 inside the rim teeth, centred 757 above its base) standing on the dais
# with its ring in the north wall's plane. The dead arch is that opening: the vortex leaf (hh_portal, whole) fills it,
# its sill 144 over the dais (the ring's lower rim); a short flight climbs to it and the Hold's floor is that high.
GATE_Y = 6136                      # the gate's origin, on the wall's plane
HOLD_SILL = 144
HOLD_W, HOLD_H = 1152, 1248        # the opening behind the ring's teeth (z 528..1776)
RING_C = (0, 384 + 757)            # the ring opening's centre (x, z)
MOUTH = (0, 5300, 384)             # the portal mouth on the dais below the flight, where the surges step out
CRADLES_YARD = [(x0, y) for x0 in (-1664, 1280) for y in (2304, 2688, 3072, 3456)]
# V-P's hh_spawn_cradle (lanes/V-P.md): 372 wide x 462 deep (its front, glTF +Z, the deep side), model collision.
# Three ranks of three down the hall (painting d11_c), each facing the walkway beside it; 390 apart.
CRADLES_HALL = [(x, y) for y in (-640, -16, 608) for x in (2880, 3260, 3640)]
LIVE_CRADLES = [(3260, -640), (3640, -640), (3260, 608), (2880, -16)]
CRADLE_DECOS = []                 # (room key, x, y, facing, live), filled by form(); objects() places them
# Decoration facing (measured on V-P's gate, vd1d11-16): facing 0 turns a model's front (glTF +Z) to the south (-y),
# 90 to the east, 180 north, 270 west.
WALKWAYS = (-328, 296)


def monster_id(descriptor):
    """A descriptor's monster_data row (world/source/monsters.yml: tier rows at block + letter, bosses their id)."""
    data = yaml.safe_load(open(map2_rows.MONSTERS))
    for fam in data['families'].values():
        pic = fam.get('picture')
        for letter in fam.get('tiers') or {}:
            if f'{pic} {letter}' == descriptor:
                return fam['block'] + ord(letter) - ord('A')
        for boss in fam.get('bosses') or []:
            if boss.get('picture') == descriptor:
                return boss['id']
    raise SystemExit(f'no monster row {descriptor}')


def cog(key, kind='decorations'):
    """A thing's number in the built map (ids.lock.yml keeps it once given)."""
    path = os.path.join(HERE, 'ids.lock.yml')
    lock = (yaml.safe_load(open(path)) if os.path.exists(path) else None) or {}
    return (lock.get(kind) or {}).get(key, 0)


def room(key, name, outline, floor, ceiling, theme, **details):
    return {'id': 'room:' + key, 'name': name, 'outline': outline, 'floor': floor, 'ceiling': ceiling,
            'theme': 'theme:' + theme, **details}


def op(a, b, width, height=288, **details):
    return {'id': f'open:{a}_{b}', 'from': 'room:' + a, 'to': 'room:' + b, 'width': width, 'height': height,
            **details}


def wall_entry(r, i):
    walls = r.setdefault('walls', [])
    w = next((w for w in walls if w['wall'] == i), None)
    if w is None:
        w = {'wall': i, 'panels': []}
        walls.append(w)
    return w.setdefault('panels', [])


def tusk(at, height, base, foot=0):
    """A bone tusk with a dark horn tip (kit.horn's two blocks in two surfaces, so their near-coplanar sides never
    meet in one texture at two phases)."""
    low, tip = horn(at, height=height, base=base, surface=BONE, foot=foot)
    tip['surface'] = tip['top_surface'] = HORN
    return [low, tip]


def cradle(key, x, y, facing, live=False):
    """A spawning cradle: V-P's `hh_spawn_cradle` decoration (model collision), front toward `facing`."""
    CRADLE_DECOS.append((key, x, y, facing, live))


def ring(dais):
    """The Demon Gate on the dais's north wall: V-P's model (objects(): deco:gate, and the hidden deco:gate_dead), a
    short flight up to the dead arch's sill, and four chitin cables from the ring to the side walls toward the
    anchors (each a beam that falls with its anchor). The vortex itself is the dead arch's door leaf (door:hold)."""
    floor = dais['floor']
    wall_y = 6144
    ps = dais.setdefault('platforms', [])
    beams = dais.setdefault('beams', [])
    dais.setdefault('flights', []).append({'from': [0, 5440], 'to': [0, wall_y], 'to_height': floor + HOLD_SILL,
                                           'width': HOLD_W, 'steps': 4, 'riser': DRESSED})
    cables = {3: ((-660, 1300), (-1532, 5472, 1100)), 4: ((660, 1300), (1532, 5472, 1100)),
              1: ((-660, 900), (-1532, 4860, 800)), 2: ((660, 900), (1532, 4860, 800))}
    for k, ((rx, rz), (wx, wy, wz)) in cables.items():
        beams.append({'path': [[q(rx), wall_y - 300], [wx, wy]], 'width': 64, 'depth': 64, 'bottom': rz,
                      'bottom_end': wz, 'surface': GIRDER, 'part_of': f'platform:cable_{k}'})
        # The cable's anchor block in the side wall (the slot the party sees it run into).
        ps.append({'id': f'platform:cable_{k}', 'at': [wx + (8 if wx < 0 else -8), wy], 'size': [16, 128],
                   'base': wz - floor - 32, 'rise': 128, 'surface': GIRDER, 'top_surface': GIRDER,
                   'end_surface': GIRDER})
    return []


def anchor(r, k):
    """An anchor horn's lava socket (painting d11_b): a bone plinth in a lava ring with a bone lip of tusks and the
    cable up to the gate; the horn is V-P's `hh_anchor_horn` on the plinth (objects())."""
    cx, cy = SOCKETS[k]
    floor = r['floor']
    r.setdefault('levels', []).append({'id': f'level:socket_{k}', 'outline': ngon((cx, cy), 320, 8),
                                       'floor': floor - 32, 'surface': LAVA, 'edge': BONE})
    # V-P's horn brings its own socket ring and teeth (744 across): no built plinth or tusks under it.
    # The horn itself is V-P's `hh_anchor_horn` decoration on the plinth (objects(): deco:anchor_<k>).
    lean = 1 if cx < 0 else -1
    # The cable from the horn up to the slot high in the corner toward the gate.
    xs = [p[0] for p in r['outline']]
    ys = [p[1] for p in r['outline']]
    wx = max(xs) - 8 if cx < 0 else min(xs) + 8
    wy = max(ys) - 160 if k in (1, 2) else (ys[0] + ys[2]) // 2 + 320
    top = r['ceiling'] - 96
    r.setdefault('beams', []).append({'path': [[cx + lean * 120, cy], [wx, wy]], 'width': 72, 'depth': 72,
                                      'bottom': floor + 640, 'bottom_end': top - 72, 'surface': GIRDER})


def rooms():
    yard_runnels = [{'id': f'level:runnel_{j + 1}', 'outline': rect(x, 1216, x + 64, 4064), 'floor': -32,
                     'surface': LAVA, 'edge': CRUST} for j, x in enumerate((-704, -320, 256, 640))]
    rs = [
        room('gate', 'Outer Gatehouse', rect(-640, -640, 640, 256), 0, 640, 'gatehouse',
             notes='Arrival; the exit to Vharakesh is the south wall under a raised horn portcullis.'),
        room('passage', 'Gate Passage', rect(-256, 288, 256, 992), 0, 448, 'gatehouse'),
        room('guard_w', 'West Guardroom', rect(-1408, -384, -672, 192), 0, 448, 'gatehouse'),
        room('guard_e', 'East Guardroom', rect(672, -384, 1408, 192), 0, 448, 'gatehouse'),
        room('yard', 'The Gate Yard', rect(-1792, 1024, 1792, 4096), 0, 1536, 'yard', levels=yard_runnels,
             notes='Painting d11_a: open to the eclipse; lava runnels between obsidian paths, cradle ranks, the '
                   'stair rising to the vortex.'),
        room('portal_stair', 'Portal Stair', rect(-1024, 4128, 1024, 4768), 0, 1920, 'portal',
             flights=[{'from': [0, 4160], 'to': [0, 4768], 'to_height': 384, 'width': 1024, 'steps': 12,
                       'riser': DRESSED,          # dressed basalt steps (the risers count as wall: KD2)
                       'sides': {'height': 128, 'thickness': 32, 'surface': BONE}}],
             notes='The twelve steps of painting d11_a; the room is wider than the flight so the yard sees the ring.'),
        room('dais', 'The Portal Dais', rect(-1536, 4800, 1536, 6144), 384, 1920, 'portal',
             notes='Boss room under the eclipse: the Demon Gate fills the north wall.'),
        room('bastion_sw', 'South-West Anchor', rect(-3072, 1024, -1824, 2304), 0, 1024, 'anchor'),
        room('bastion_se', 'South-East Anchor', rect(1824, 1024, 3072, 2304), 0, 1024, 'anchor'),
        room('stair_w', 'West Tower Stair', rect(-2240, 2336, -1824, 3104), 0, 768, 'rampart',
             slope={'to': 384, 'toward': 'n', 'steps': 12}),
        room('rampart_w', 'West Rampart', rect(-2240, 3136, -1824, 4768), 384, 768, 'rampart'),
        room('bastion_nw', 'North-West Anchor', rect(-3072, 4800, -1568, 6144), 384, 1408, 'anchor'),
        room('stair_e', 'East Tower Stair', rect(1824, 2336, 2240, 3104), 0, 768, 'rampart',
             slope={'to': 384, 'toward': 'n', 'steps': 12}),
        room('rampart_e', 'East Rampart', rect(1824, 3136, 2240, 4768), 384, 768, 'rampart'),
        room('bastion_ne', 'North-East Anchor', rect(1568, 4800, 3072, 6144), 384, 1408, 'anchor'),
        room('kennels', 'Gate Kennels', rect(-2592, -384, -1440, 992), 0, 640, 'kennel', ambient=12),
        room('pen_1', 'Bone Pen', rect(-3072, -352, -2624, 64), 0, 448, 'pen', ambient=20),
        room('pen_2', 'Bone Pen', rect(-3072, 96, -2624, 512), 0, 448, 'pen', ambient=20),
        room('pen_3', 'Bone Pen', rect(-3072, 544, -2624, 960), 0, 448, 'pen', ambient=20),
        room('den', "Houndmaster's Den", rect(-3616, 96, -3104, 512), 0, 384, 'pen', notes='Secret.'),
        room('cradle_stair', 'Cradle Stair', rect(1440, -384, 2400, 0), 0, 448, 'cradle',
             slope={'to': -384, 'toward': 'e', 'steps': 12}),
        room('cradles', 'Cradle Hall', rect(2432, -896, 4096, 992), -384, 448, 'cradle', ambient=12,
             floor_surfaces=None,
             notes='Painting d11_c: twelve cradles in three ranks, cords into the flesh ceiling, chitin walkways.'),
        room('pool', 'Spawning Font', rect(4128, -896, 5024, 128), -384, 192, 'cradle',
             # Lane FN (2026-11-28): sunken pools here are 32 deep (were 64): a monster that falls in climbs out
             # (tests/floor_traps.py).
             levels=[{'id': 'level:black_pool', 'outline': ngon((4576, -384), 320, 12), 'floor': -416,
                      'surface': TAR, 'edge': BONE}]),
        room('hatchery', 'Hatchery', rect(4128, 160, 5024, 992), -384, 192, 'cradle'),
        room('hatch_ramp', 'Hatch Ramp', rect(3104, 1024, 3488, 2016), -384, 448, 'cradle',
             slope={'to': 0, 'toward': 'n'}),
        room('hatch_top', 'Hatch Landing', rect(3104, 2048, 3488, 2304), 0, 448, 'cradle'),
        room('cache', 'Cradle Cache', rect(5056, 320, 5568, 832), -384, -64, 'cradle', notes='Secret.'),
        room('hold', "The Gatekeeper's Hold", rect(-768, 6176, 768, 7200), 384 + HOLD_SILL, 1920, 'hold',
             ambient=22),
        room('armoury', 'Host Armoury', rect(3104, 4800, 3968, 5760), 384, 768, 'rampart'),
        room('muster', 'Muster Hall', rect(-3968, 4800, -3104, 5760), 384, 768, 'rampart'),
    ]
    for r in rs:
        r.pop('floor_surfaces', None)
    by = {r['id']: r for r in rs}
    ops = [
        op('gate', 'passage', 384, 352),
        op('gate', 'guard_w', 256, 256),
        op('gate', 'guard_e', 256, 256),
        arch(op('passage', 'yard', 384, 336), 96),
        op('yard', 'portal_stair', 'full', 'full'),
        op('portal_stair', 'dais', 'full', 'full'),
        op('yard', 'bastion_sw', 256, 320),
        op('yard', 'bastion_se', 256, 320),
        op('bastion_sw', 'stair_w', 256, 320),
        op('stair_w', 'rampart_w', 256, 320),
        op('rampart_w', 'yard', 768, 'full', sill=128),
        op('rampart_w', 'bastion_nw', 256, 320),
        op('bastion_nw', 'dais', 256, 320),
        op('bastion_se', 'stair_e', 256, 320),
        op('stair_e', 'rampart_e', 256, 320),
        op('rampart_e', 'yard', 768, 'full', sill=128),
        op('rampart_e', 'bastion_ne', 256, 320),
        op('bastion_ne', 'dais', 256, 320),
        op('guard_w', 'kennels', 256, 256),
        op('kennels', 'yard', 256, 320),
        op('kennels', 'pen_1', 256, 288),
        op('kennels', 'pen_2', 256, 288),
        op('kennels', 'pen_3', 256, 288),
        op('pen_2', 'den', 256, 256),
        op('guard_e', 'cradle_stair', 256, 288),
        op('cradle_stair', 'cradles', 256, 320),
        op('cradles', 'pool', 256, 288),
        op('cradles', 'hatchery', 256, 288),
        op('pool', 'hatchery', 256, 256),
        op('cradles', 'hatch_ramp', 256, 320),
        op('hatch_ramp', 'hatch_top', 'full', 'full'),
        op('hatch_top', 'bastion_se', 224, 288),
        op('hatchery', 'cache', 256, 256),
        op('dais', 'hold', HOLD_W, HOLD_H),
        op('bastion_ne', 'armoury', 256, 256),
        op('bastion_nw', 'muster', 256, 256),
    ]
    themes = [
        {'id': 'theme:gatehouse', 'wall': DRESSED, 'floor': OBSIDIAN, 'ceiling': CHITIN,
         'bands': [{'height': 128, 'surface': BASALT}], 'reveal': GIRDER, 'door': JAW},
        {'id': 'theme:yard', 'wall': CHITIN, 'floor': OBSIDIAN, 'ceiling': SKY,
         'bands': [{'height': 256, 'surface': BASALT}], 'reveal': HORN, 'door': JAW},
        {'id': 'theme:portal', 'wall': CHITIN, 'floor': OBSIDIAN, 'ceiling': SKY,
         'bands': [{'height': 256, 'surface': BASALT}], 'reveal': HORN, 'door': JAW},
        {'id': 'theme:anchor', 'wall': CHITIN, 'floor': CRUST, 'ceiling': CHITIN,
         'bands': [{'height': 128, 'surface': BASALT}], 'reveal': GIRDER, 'door': JAW},
        {'id': 'theme:rampart', 'wall': DRESSED, 'floor': FLOOR, 'ceiling': CHITIN,
         'bands': [{'height': 128, 'surface': BASALT}], 'reveal': GIRDER, 'door': JAW},
        {'id': 'theme:kennel', 'wall': CHITIN, 'floor': FLESH_FLOOR, 'ceiling': CHITIN,
         'bands': [{'height': 128, 'surface': BASALT}], 'reveal': BONE, 'door': JAW},
        {'id': 'theme:pen', 'wall': CHITIN, 'floor': FLESH_FLOOR, 'ceiling': CHITIN,   # VD3: rock band 192 (share)
         'bands': [{'height': 192, 'surface': BASALT}], 'reveal': BONE, 'door': JAW},
        {'id': 'theme:cradle', 'wall': CHITIN, 'floor': FLESH_FLOOR, 'ceiling': VEINED,
         'bands': [{'height': 128, 'surface': BASALT}], 'reveal': GIRDER, 'door': IRIS},
        {'id': 'theme:hold', 'wall': CHITIN, 'floor': OBSIDIAN, 'ceiling': CHITIN,
         'bands': [{'height': 96, 'surface': DRESSED}], 'reveal': HORN, 'door': JAW},
    ]
    opening_finishes(rs, themes, ops, FLOOR, 32)
    exit_frame(by['room:gate'], 'south', HORN, {**GIRDER, 'offset': [16, 24]}, width=256, jamb_width=16)
    vortex = form(rs, ops)
    return {'format': 0, 'themes': themes, 'defaults': {'theme': 'theme:gatehouse', 'ambient': ROOM_AMBIENT},
            'rooms': rs, 'openings': ops}, vortex


def form(rs, ops):
    by = {r['id']: r for r in rs}
    spans = door_spans(rs, ops)
    spans['room:gate'].append((0, 640 - 160, 640 + 160, 0, 320))        # the exit, south wall (edge 0)
    dais_spans = spans['room:dais']
    dais_spans.append((2, 1536 - 1340, 1536 + 1340, 0, 1600))            # the gate fills the north wall's middle
    kreegan = dict(pier_surface=CHITIN, flank=BONE, pier_base=DRESSED, split=True)

    # Gatehouse: dressed basalt with chitin piers and red panels; a girder-beamed ceiling.
    for key in ('gate', 'guard_w', 'guard_e', 'passage'):
        hive_bays(by['room:' + key], spans, bay=320, band=128, frieze=48, panel=CALM, panel_alt=BASALT, **kreegan)
    g = by['room:gate']
    g['beams'] = [{'path': [[-638, y], [638, y]], 'width': 64, 'depth': 56, 'bottom': 640 - 56,
                   'surface': GIRDER} for y in (-400, -100, 120)]
    g['platforms'] = g.get('platforms', [])
    for x in (-448, 448):            # two bone pillars by the exit with horn tusks (clear of the guardroom doors)
        g['platforms'].append({'outline': rect(x - 64, -448, x + 64, -320), 'rise': 560, 'surface': BONE,
                               'top_surface': CHITIN, 'end_surface': BONE})
        g['platforms'].extend(horn([x, -384], height=260, base=72, foot=560 - 280))
    by['room:passage']['beams'] = [{'path': [[-254, y], [254, y]], 'width': 48, 'depth': 40, 'bottom': 448 - 48,
                                    'surface': BONE} for y in (420, 640, 860)]

    # The yard (painting d11_a): curtain walls of chitin piers with red panels, a basalt foot, horn spines on the
    # wall top; cracked lava beds between obsidian paths (the runnels are levels).
    y = by['room:yard']
    piers = hive_bays(y, spans, bay=448, band=256, frieze=128, panel=CALM, panel_alt=CALM, pier=(128, 56),
                      panel_top=1280, **kreegan)
    for _, _, px, py, a in piers:
        y['platforms'].extend(horn([q(px + 40 * math.cos(a)), q(py + 40 * math.sin(a))], height=300, base=80,
                                   foot=1440 - 300))
    # The ranks face the yard's middle (the deep side across, 384 apart along the wall); the siege engines are V-P's
    # `hh_siege_engine` decorations (objects()).
    for x0, yy in CRADLES_YARD:
        cradle('yard', x0 + 192, yy + 96, 90 if x0 < 0 else 270)
    # Crust beds: low glowing plates between the paths (the painting's cracked floor).
    for x0, x1 in ((-1700, -800), (800, 1700)):
        for y0, y1 in ((1280, 2176),):
            y['platforms'].append({'outline': rect(x0, y0, x1, y1), 'rise': 4, 'surface': CRUST,
                                   'top_surface': CRUST})

    # Portal stair: dressed basalt with chitin piers; plinths either side of the flight carry fire bowls.
    st = by['room:portal_stair']
    # (VD3: band 256 -> 192; the dressed risers and band were at 45 % of the stair's walls.)
    hive_bays(st, spans, bay=448, band=192, frieze=128, panel=CALM, panel_alt=CALM, panel_top=1408, **kreegan)
    for sx in (-1, 1):
        st['platforms'].append({'outline': rect(576, 4512, 832, 4768) if sx > 0 else
                                rect(-832, 4512, -576, 4768), 'rise': 256, 'surface': BASALT,
                                'top_surface': CHITIN, 'end_surface': BASALT})
        for yy in (4250, 4450, 4650):
            st['platforms'].extend(horn([sx * 544, yy], height=220, base=56,
                                        foot=q((yy - 4160) / 608 * 384)))

    # The Portal Dais (painting d11_d): walls of piers and red panels, braziers on plinths, the gate on the north.
    d = by['room:dais']
    hive_bays(d, dais_spans_without_north(spans), bay=512, band=128, frieze=96, panel=CALM, panel_alt=DRESSED,
              pier=(128, 56), panel_top=1100, **kreegan)
    for sx in (-1, 1):
        d['platforms'].append({'at': [sx * 1150, 5100], 'size': [192, 192], 'top_size': [160, 160], 'rise': 96,
                               'surface': CHITIN, 'top_surface': CHITIN, 'end_surface': BONE})
        d['platforms'].append({'at': [sx * 1150, 5800], 'size': [192, 192], 'top_size': [160, 160], 'rise': 96,
                               'surface': CHITIN, 'top_surface': CHITIN, 'end_surface': BONE})
    vortex = ring(d)

    # The anchor bastions (painting d11_b): chitin piers, red panels, a bone-ribbed vault, the horn in its socket.
    for k, key in ANCHOR_ROOM.items():
        r = by['room:' + key]
        h = r['ceiling'] - r['floor']
        hive_bays(r, spans, bay=384, band=128, frieze=64, panel=CALM, panel_alt=FLESH, pier=(112, 48),
                  panel_top=h - 64 - 160, **kreegan)
        xs = [p[0] for p in r['outline']]
        ys = [p[1] for p in r['outline']]
        # V-DL: smooth ivory, not the busy bone (straight: a curved rib would cut through the anchor horn).
        rib_vault(r, 192, [ys[0] + 256, (ys[0] + ys[2]) // 2, ys[2] - 256], axis='y', gap=112, scale=0.3,
                  width=64, spring=128, surface=IVORY)
        anchor(r, k)

    # Ramparts and tower stairs: dressed walls, girder bands, chitin piers; horn parapet along the balcony.
    for key in ('rampart_w', 'rampart_e', 'armoury', 'muster'):
        hive_bays(by['room:' + key], spans, bay=352, band=64, frieze=48, panel=CALM, panel_alt=CHITIN, **kreegan)
    for key in ('stair_w', 'stair_e'):
        stair_strips(by['room:' + key], spans, panels=(CALM, BONE, CHITIN))
    for key, x in (('rampart_w', -1840), ('rampart_e', 1840)):
        r = by['room:' + key]
        for yy in (3260, 3520, 3780):
            r['platforms'].extend(horn([x, yy], height=160, base=40, foot=96))

    # Kennels: bone walls with basalt band, chitin piers, flesh floor; the pens dark.
    hive_bays(by['room:kennels'], spans, bay=352, band=128, frieze=48, panel=BONE, panel_alt=CALM,
              pier_surface=CHITIN, flank=BONE, pier_base=DRESSED, split=True)
    for key in ('pen_1', 'pen_2', 'pen_3', 'den'):
        # Chitin pens with bone bars and dressed basalt panels: three materials, none over 45 %.
        # (VD3: the theme's rock band is 192 high, the pens' chitin was 48 %.)
        hive_bays(by['room:' + key], spans, bay=256, band=192, frieze=48, panel=BONE, panel_alt=DRESSED, piers=False,
                  split=True)

    # Cradle works (painting d11_c): chitin walls with framed flesh panels, flesh floor, chitin walkways, skin
    # ceiling, the cradles' cords into it.
    hive_bays(by['room:cache'], spans, bay=256, band=128, frieze=48, panel=FLESH, panel_alt=CALM, piers=False,
              split=True)
    for key in ('cradles', 'pool', 'hatchery', 'hatch_top'):
        r = by['room:' + key]
        hive_bays(r, spans, bay=384, band=128, frieze=48, panel=FLESH, panel_alt=CALM,
                  panel_top=r['ceiling'] - r['floor'] - 112, **kreegan)
    stair_strips(by['room:cradle_stair'], spans, panels=(CALM, BONE))
    stair_strips(by['room:hatch_ramp'], spans, panels=(FLESH, BONE))
    c = by['room:cradles']
    for yw in WALKWAYS:              # the two walkways between the ranks
        c['platforms'].append({'outline': rect(2560, yw - 128, 4096, yw + 128), 'rise': 8, 'surface': GIRDER,
                               'top_surface': FLOOR})
    for x, yy in CRADLES_HALL:
        cradle('cradles', x, yy, 180 if yy < -300 else 0, live=(x, yy) in LIVE_CRADLES)
        if (x, yy) in LIVE_CRADLES:
            continue                 # a live cradle's egg cluster stands under no cord
        c['platforms'].append({'at': [x, yy], 'size': [40, 40], 'top_size': [160, 160], 'base': 240,
                               'rise': 832 - 240, 'surface': FLESH, 'top_surface': FLESH})
    # The Hatchery holds one cradle north of the doorway line (the room's other quarters are the pool's and the
    # cache's ways through); its second egg cluster sits on the floor by the egg racks.
    cradle('hatchery', 4380, 784, 90, live=True)
    hive_bays(by['room:hold'], spans, bay=384, band=96, frieze=64, panel=CALM, panel_alt=DRESSED, **kreegan)
    vdl.vault_ribs(by['room:hold'], 'hold', 160, [6400, 6688, 6976], 'y', 128, RIB_DECOS)
    return vortex


def dais_spans_without_north(spans):
    return spans


def stair_strips(r, spans, panels=(CALM, DRESSED)):
    """Whole-height strips on a sloped room's walls (stair risers count as wall: KD2): whole 256 tiles from the
    wall's left end, alternating, clear of the openings; the corner remainder a bone strip (a structural line)."""
    poly = r['outline']
    for i in range(len(poly)):
        p0, p1 = poly[i], poly[(i + 1) % len(poly)]
        ln = math.dist(p0, p1)
        taken = [(a, b) for e, a, b, _, _ in spans.get(r['id'], []) if e == i]
        out = wall_entry(r, i)
        n = int(ln // 256)
        for k in range(n):
            a, b = 256 * k, 256 * (k + 1)
            if all(b <= lo or a >= hi for lo, hi in taken):
                out.append({'offset': a, 'length': 256, 'surface': panels[k % len(panels)]})
        rest = ln - 256 * n
        if rest >= 1 and all(ln <= lo or 256 * n >= hi for lo, hi in taken):
            out.append({'offset': 256 * n, 'length': q(rest), 'surface': BONE})


def objects():
    ff = 'hh_horn_fire_bowl'
    bowls = [('gate_s1', 'gate', [-300, -560]), ('gate_s2', 'gate', [300, -560]),
             ('gate_n1', 'gate', [-300, 180]), ('gate_n2', 'gate', [300, 180]),
             ('guard_w', 'guard_w', [-1172, 100]), ('guard_e', 'guard_e', [1300, 100]),
             ('yard_w1', 'yard', [-1690, 2180]), ('yard_w2', 'yard', [-1690, 3760]),
             ('yard_e1', 'yard', [1690, 2180]), ('yard_e2', 'yard', [1690, 3760]),
             ('rampart_w1', 'rampart_w', [-2126, 3588]), ('rampart_w2', 'rampart_w', [-2134, 3960]),
             ('rampart_e1', 'rampart_e', [2126, 3588]), ('rampart_e2', 'rampart_e', [2126, 4024]),
             ('kennels_1', 'kennels', [-1560, -312]), ('kennels_2', 'kennels', [-1696, 664]),
             ('kennels_3', 'kennels', [-2256, -248]), ('kennels_4', 'kennels', [-2256, 848]),
             ('den', 'den', [-3520, 420]),
             ('hold_w', 'hold', [-620, 7080]), ('hold_e', 'hold', [620, 7080]),
             ('armoury_1', 'armoury', [3200, 5660]), ('armoury_2', 'armoury', [3870, 5660]),
             ('muster_1', 'muster', [-3200, 5660]), ('muster_2', 'muster', [-3870, 5660])]
    decorations = [{'id': f'deco:fire_{k}', 'room': 'room:' + rm, 'at': at, 'decoration': ff} for k, rm, at in bowls]
    # Bowls on the stair's plinths and the dais's four plinths stand on their tops.
    for k, (x, yy, rm, hgt) in enumerate(((-704, 4640, 'portal_stair', 256), (704, 4640, 'portal_stair', 256),
                                          (-1150, 5100, 'dais', 96), (1150, 5100, 'dais', 96),
                                          (-1150, 5800, 'dais', 96), (1150, 5800, 'dais', 96))):
        decorations.append({'id': f'deco:fire_plinth_{k + 1}', 'room': 'room:' + rm, 'at': [x, yy],
                            'decoration': ff, 'height': hgt})
    for n, (key, x, yy, facing, live) in enumerate(CRADLE_DECOS, 1):
        # V-DL (#18): V-P's cradle with its base colour graded darker (its pale horns filled d11_c's view).
        decorations.append({'id': f'deco:cradle_{n}', 'room': 'room:' + key, 'at': [x, yy],
                            'decoration': CRADLE, 'facing': facing})
    for k, key in ANCHOR_ROOM.items():
        decorations.append({'id': f'deco:anchor_{k}', 'room': 'room:' + key, 'at': list(SOCKETS[k]),
                            'decoration': 'hh_anchor_horn', 'facing': 0 if k in (1, 3) else 180})
        decorations.append({'id': f'deco:anchor_{k}_broken', 'room': 'room:' + key, 'at': list(SOCKETS[k]),
                            'decoration': 'hh_anchor_horn_broken', 'hidden': True,
                            'facing': 0 if k in (1, 3) else 180})
    decorations += [{'id': 'deco:gate', 'room': 'room:dais', 'at': [0, GATE_Y], 'decoration': 'hh_demon_gate',
                     'facing': 0},
                    {'id': 'deco:gate_dead', 'room': 'room:dais', 'at': [0, GATE_Y], 'decoration': 'hh_demon_gate_dead',
                     'facing': 0, 'hidden': True}]
    decorations += [{'id': 'deco:siege_1', 'room': 'room:yard', 'at': [-960, 2560], 'decoration': 'hh_siege_engine',
                     'facing': 90},
                    {'id': 'deco:siege_2', 'room': 'room:yard', 'at': [960, 2304], 'decoration': 'hh_siege_engine',
                     'facing': 270}]
    decorations.append({'id': 'deco:pool_black', 'room': 'room:pool', 'at': [4576, -770],
                        'decoration': 'hh_ichor_pool'})
    casks = [('se', 'room:bastion_se', [2960, 1120], 'endurance'), ('kennels', 'room:kennels', [-1560, 300], 'might'),
             ('den', 'room:den', [-3520, 180], 'luck'), ('hold', 'room:hold', [0, 7100], 'personality')]
    for key, rm, at, stat in casks:
        decorations.append({'id': f'deco:cask_{key}', 'room': rm, 'at': at, 'decoration': f'hh_ichor_cask_{stat}'})

    lights = []

    def light(lid, rm, at, h, radius, color, pulse=None, on=True):
        lt = {'id': 'light:' + lid, 'room': 'room:' + rm, 'at': at, 'height': h, 'radius': radius, 'color': color}
        if pulse:
            lt['pulse'] = {'intensity': [pulse[0], 1.0], 'frequency': pulse[1]}
        if not on:
            lt['on'] = False
        lights.append(lt)
    for j, x in enumerate((-672, -288, 288, 672)):
        for k, yy in enumerate((1700, 3300)):
            light(f'runnel_{j + 1}{k + 1}', 'yard', [x, yy], 24, 520, [255, 110, 40], (0.7, 0.2 + 0.03 * j))
    # The vortex: four quarter lights (one goes out with each anchor), its core, and the white-violet tear.
    for k, (x, z) in enumerate(((-420, 950), (420, 950), (-420, 1350), (420, 1350))):
        light(f'vortex_{k + 1}', 'dais', [x, 5700], z - 384, 1100, [255, 110, 40], (0.6, 0.4 + 0.05 * k))
    light('vortex_core', 'dais', [0, 5700], 1141 - 384, 2000, [255, 90, 30], (0.7, 0.35))
    light('vortex_tear', 'dais', [0, 5700], 1141 - 384, 2000, [220, 160, 255], (0.6, 0.8), on=False)
    light('vortex_yard', 'yard', [0, 3900], 900, 1600, [255, 100, 40], (0.6, 0.4))
    for k, key in ANCHOR_ROOM.items():
        cx, cy = SOCKETS[k]
        light(f'socket_{k}', key, [cx, cy - 420], 16, 520, [255, 100, 30], (0.65, 0.25))
        light(f'horn_{k}', key, [cx, cy], 700, 300, [200, 100, 40], (0.75, 0.5))
    for k, (x, yy) in enumerate(LIVE_CRADLES):
        light(f'cradle_{k + 1}', 'cradles', [x, yy], 240, 360, [110, 160, 50], (0.6, 0.3 + 0.04 * k))
    for k, (x, yy) in enumerate(((2550, -600), (3980, -600), (2550, 700), (3980, 700))):
        light(f'sac_{k + 1}', 'cradles', [x, yy], 300, 520, [255, 70, 60], (0.75, 0.2 + 0.03 * k))
    light('pool', 'pool', [4576, -384], 64, 800, [120, 200, 60], (0.6, 0.15))
    # The yard's lava glow over the ramparts' parapets, and a red ember lamp over the gatehouse exit.
    light('rampart_w_glow', 'rampart_w', [-1860, 3616], 40, 620, [255, 80, 40], (0.7, 0.22))
    light('rampart_e_glow', 'rampart_e', [1860, 3616], 40, 620, [255, 80, 40], (0.7, 0.26))
    light('gate_glow', 'gate', [0, -560], 320, 700, [255, 60, 40], (0.75, 0.2))
    light('pool_sac_1', 'pool', [4200, -820], 260, 480, [255, 60, 50], (0.7, 0.23))
    light('pool_sac_2', 'pool', [4950, -820], 260, 480, [255, 60, 50], (0.7, 0.19))
    light('hatch_1', 'hatchery', [4300, 580], 260, 460, [255, 70, 60], (0.7, 0.22))
    light('hatch_2', 'hatchery', [4850, 580], 260, 460, [160, 210, 70], (0.7, 0.27))
    light('cache', 'cache', [5312, 576], 200, 360, [255, 70, 60], (0.7, 0.2))
    light('cradle_stair', 'cradle_stair', [2300, -192], 200, 420, [255, 70, 60], (0.7, 0.21))
    light('hatch_ramp', 'hatch_ramp', [3296, 1300], 120, 420, [255, 70, 60], (0.7, 0.24))
    light('embers', 'hold', [0, 6300], 16, 520, [200, 80, 40], (0.6, 0.2))
    for key, (x, yy) in (('passage_1', (-200, 500)), ('passage_2', (200, 800))):
        light(key, 'passage', [x, yy], 260, 400, [255, 120, 50], (0.8, 0.3))
    for key, rm, (x, yy) in (('stair_w', 'stair_w', (-2032, 2600)), ('stair_e', 'stair_e', (2032, 2600))):
        light(key, rm, [x, yy], 260, 420, [255, 120, 50], (0.8, 0.3))

    def mon(mid, rm, at, desc, group, **kw):
        return {'id': 'monster:' + mid, 'room': 'room:' + rm, 'at': at, 'monster': row(desc), 'group': group,
                'hostile': True, **kw}
    monsters = [
        mon('hellmaw_y1', 'yard', [-600, 3500], 'HH Hound II B', 114, facing='s'),
        mon('hellmaw_y2', 'yard', [600, 3500], 'HH Hound II B', 114, facing='s'),
        mon('pit_sw', 'bastion_sw', [-2448, 1150], 'HH Pit Lord II A', 110, leash=600, facing='e'),
        mon('pit_se', 'bastion_se', [2448, 1150], 'HH Pit Lord II A', 111, leash=600, facing='w'),
        mon('pit_nw', 'bastion_nw', [-2320, 4960], 'HH Pit Lord II B', 112, leash=600, facing='s'),
        mon('pit_ne', 'bastion_ne', [2320, 4960], 'HH Pit Lord II B', 113, leash=600, facing='s'),
        mon('turret_w1', 'rampart_w', [-2032, 3400], 'HH Siege Turret A', 118, facing='e'),
        mon('turret_w2', 'rampart_w', [-2032, 4400], 'HH Siege Turret A', 118, facing='e'),
        mon('turret_e1', 'rampart_e', [2032, 3400], 'HH Siege Turret A', 118, facing='w'),
        mon('turret_e2', 'rampart_e', [2032, 4400], 'HH Siege Turret A', 118, facing='w'),
        mon('kennel_1', 'pen_1', [-2850, -150], 'HH Hound II B', 116, facing='e'),
        mon('kennel_2', 'pen_2', [-2850, 300], 'HH Hound II C', 116, facing='e'),
        mon('kennel_3', 'pen_3', [-2850, 760], 'HH Hound II B', 116, facing='e'),
        mon('kennel_4', 'pen_3', [-2850, 620], 'HH Hound II B', 116, facing='e'),
        mon('overseer_c', 'cradles', [3264, 900], 'HH Kreegan II B', 119, facing='s'),
        mon('bloat', 'pool', [4576, -100], 'HH Bile Bloat II B', 119, above_floor=192, facing='w'),
        mon('overseer_m', 'muster', [-3536, 5500], 'HH Kreegan II B', 119, facing='e'),
        mon('gatekeeper', 'dais', [MOUTH[0], MOUTH[1]], 'HH Gatekeeper', 120, name='The Gatekeeper', hidden=True,
            leash=900, facing='s'),
    ]
    for k, (x, yy) in enumerate(((-2150, 3800), (-1900, 3950), (-2150, 4100))):
        monsters.append(mon(f'gog_{k + 1}', 'rampart_w', [x, yy], 'HH Pyre-Gog II B', 118, facing='e'))
    for k, (x, yy) in enumerate(((3300, 5100), (3700, 5100), (3500, 5450))):
        monsters.append(mon(f'lancer_{k + 1}', 'armoury', [x, yy], 'HH Lancer B', 119, facing='w'))
    for k, (x, yy) in enumerate(((-3300, 5100), (-3700, 5100), (-3500, 5450))):
        monsters.append(mon(f'harrower_{k + 1}', 'muster', [x, yy], 'HH Harrower B', 119, facing='e'))
    # The live egg clusters sit in their cradles (the cradle decoration's id: CRADLE_DECOS order).
    cradle_id = {(key, x, yy): f'deco:cradle_{n}' for n, (key, x, yy, _, _) in enumerate(CRADLE_DECOS, 1)}
    for k, (x, yy) in enumerate(LIVE_CRADLES):
        monsters.append(mon(f'egg_{k + 1}', 'cradles', [x, yy], 'HH Egg Cluster A', 117, facing='w',
                            inside=cradle_id[('cradles', x, yy)]))
    monsters.append(mon('egg_h1', 'hatchery', [4380, 784], 'HH Egg Cluster A', 117, facing='w',
                        inside=cradle_id[('hatchery', 4380, 784)]))
    monsters.append(mon('egg_h2', 'hatchery', [4800, 300], 'HH Egg Cluster A', 117, facing='w'))
    for k, (x, yy) in enumerate(((3300, -328), (3700, -328), (3300, 296), (3700, 296))):
        monsters.append(mon(f'brood_c{k + 1}', 'cradles', [x, yy], 'HH Brood II B', 119, facing='w'))
    for k, yy in enumerate((1300, 1550, 1800)):
        monsters.append(mon(f'brood_r{k + 1}', 'hatch_ramp', [3296, yy], 'HH Brood II B', 119, facing='s'))
    spawns = [
        {'id': 'spawn:gate', 'room': 'room:gate', 'at': [0, -100], 'slot': 1},
        {'id': 'spawn:guard_w', 'room': 'room:guard_w', 'at': [-1040, -100], 'slot': 3},
        {'id': 'spawn:guard_e', 'room': 'room:guard_e', 'at': [1040, -100], 'slot': 1},
        {'id': 'spawn:yard_w', 'room': 'room:yard', 'at': [-900, 1900], 'slot': 1},
        {'id': 'spawn:yard_e', 'room': 'room:yard', 'at': [900, 3300], 'slot': 1},
        {'id': 'spawn:yard_n', 'room': 'room:yard', 'at': [0, 2800], 'slot': 2},
        {'id': 'spawn:rampart_e', 'room': 'room:rampart_e', 'at': [2032, 3900], 'slot': 2},
        {'id': 'spawn:stair_e', 'room': 'room:portal_stair', 'at': [700, 4300], 'slot': 3},
        {'id': 'spawn:dais_w', 'room': 'room:dais', 'at': [-900, 5300], 'slot': 2},
        {'id': 'spawn:dais_e', 'room': 'room:dais', 'at': [900, 5300], 'slot': 3},
        {'id': 'spawn:kennels', 'room': 'room:kennels', 'at': [-2000, 300], 'slot': 1},
    ]
    gz, wc, sc = 'hh_hoard_gizzard', 'hh_war_coffer', 'hh_spoils_cage'
    chests = [
        {'id': 'chest:guard_w', 'room': 'room:guard_w', 'at': [-1300, -300], 'decoration': gz, 'facing': 0,
         'treasure_level': 6, 'random_items': 2},
        {'id': 'chest:kennels', 'room': 'room:kennels', 'at': [-1560, 600], 'decoration': sc, 'facing': 180,
         'treasure_level': 6, 'random_items': 2},
        {'id': 'chest:den', 'room': 'room:den', 'at': [-3520, 300], 'decoration': gz, 'facing': 0,
         'treasure_level': 6, 'random_items': 3, 'gold': 4000},
        {'id': 'chest:cradles', 'room': 'room:cradles', 'at': [3264, -820], 'decoration': wc, 'facing': 90,
         'treasure_level': 6, 'random_items': 3},
        {'id': 'chest:hatchery', 'room': 'room:hatchery', 'at': [4850, 860], 'decoration': gz, 'facing': 180,
         'treasure_level': 6, 'random_items': 2},
        {'id': 'chest:cache', 'room': 'room:cache', 'at': [5470, 576], 'decoration': 'hh_breach_cache',
         'facing': 180, 'treasure_level': 6, 'random_items': 3, 'gold': 3000},
        {'id': 'chest:armoury', 'room': 'room:armoury', 'at': [3880, 4900], 'decoration': gz, 'facing': 180,
         'treasure_level': 6, 'random_items': 2},
        {'id': 'chest:muster', 'room': 'room:muster', 'at': [-3880, 4900], 'decoration': gz, 'facing': 0,
         'treasure_level': 6, 'random_items': 2},
        {'id': 'chest:hold_coffer', 'room': 'room:hold', 'at': [-400, 6950], 'decoration': wc, 'facing': 270,
         'treasure_level': 6, 'random_items': 4, 'gold': 10000},
        {'id': 'chest:hold_cage', 'room': 'room:hold', 'at': [400, 6950], 'decoration': sc, 'facing': 270,
         'treasure_level': 6, 'random_items': 3},
    ]
    doors = [
        {'id': 'door:guard_w', 'opening': 'open:gate_guard_w', 'kind': 'slide_up', 'surface': JAW, 'speed': 160},
        {'id': 'door:guard_e', 'opening': 'open:gate_guard_e', 'kind': 'slide_up', 'surface': JAW, 'speed': 160},
        {'id': 'door:sw', 'opening': 'open:yard_bastion_sw', 'kind': 'slide_up', 'leaves': 2, 'surface': JAW,
         'speed': 160},
        {'id': 'door:se', 'opening': 'open:yard_bastion_se', 'kind': 'slide_up', 'leaves': 2, 'surface': JAW,
         'speed': 160},
        {'id': 'door:kennel_w', 'opening': 'open:guard_w_kennels', 'kind': 'slide_up', 'surface': JAW, 'speed': 160},
        {'id': 'door:kennel_gate', 'opening': 'open:kennels_yard', 'kind': 'slide_up', 'leaves': 2, 'surface': JAW,
         'speed': 160},
        # TODO(H-28): the pens' barred picture; bone leaves until a barred door texture exists.
        {'id': 'door:pen_1', 'opening': 'open:kennels_pen_1', 'kind': 'slide_up', 'surface': BONE, 'speed': 200},
        {'id': 'door:pen_2', 'opening': 'open:kennels_pen_2', 'kind': 'slide_up', 'surface': BONE, 'speed': 200},
        {'id': 'door:pen_3', 'opening': 'open:kennels_pen_3', 'kind': 'slide_up', 'surface': BONE, 'speed': 200},
        {'id': 'door:gate_nw', 'opening': 'open:bastion_nw_dais', 'kind': 'slide_up', 'surface': BONE, 'speed': 96},
        {'id': 'door:gate_ne', 'opening': 'open:bastion_ne_dais', 'kind': 'slide_up', 'surface': BONE, 'speed': 96},
        {'id': 'door:cradle_stair', 'opening': 'open:guard_e_cradle_stair', 'kind': 'slide_up', 'surface': IRIS,
         'speed': 160},
        {'id': 'door:pool', 'opening': 'open:cradles_pool', 'kind': 'slide_up', 'surface': IRIS, 'speed': 160},
        {'id': 'door:hatchery', 'opening': 'open:cradles_hatchery', 'kind': 'slide_up', 'surface': IRIS,
         'speed': 160},
        {'id': 'door:armoury', 'opening': 'open:bastion_ne_armoury', 'kind': 'slide_up', 'surface': JAW,
         'speed': 160},
        {'id': 'door:muster', 'opening': 'open:bastion_nw_muster', 'kind': 'slide_up', 'surface': JAW,
         'speed': 160},
        {'id': 'door:den', 'opening': 'open:pen_2_den', 'secret': True, 'surface': BONE, 'tile': True},
        {'id': 'door:cache', 'opening': 'open:hatchery_cache', 'secret': True, 'surface': FLESH, 'tile': True},
        # The dead arch: the vortex fills it until the collapse.
        {'id': 'door:hold', 'opening': 'open:dais_hold', 'kind': 'slide_down', 'surface': PORTAL,
         'back_surface': PORTAL, 'speed': 256},
    ]
    plates = [
        {'id': 'plate:gate', 'room': 'room:gate', 'outline': rect(-360, -540, 360, 160)},
        {'id': 'plate:yard_in', 'room': 'room:passage', 'outline': rect(-200, 860, 200, 960)},
        {'id': 'plate:kennel_yard', 'room': 'room:yard', 'outline': rect(-1720, 1100, -1500, 1240)},
        {'id': 'plate:kennels_out', 'room': 'room:kennels', 'outline': rect(-1820, 740, -1520, 930)},
        {'id': 'plate:cradle_foot', 'room': 'room:cradles', 'outline': rect(2448, -440, 2544, -210)},
        {'id': 'plate:hatch_top', 'room': 'room:hatch_top', 'outline': rect(3120, 2064, 3472, 2288)},
        {'id': 'plate:brand', 'room': 'room:hold', 'outline': rect(-128, 6976, 128, 7120)},
    ]
    switches = [
        # Lane BT: the levers stood at y 5136, behind the basalt pier there (nobody could see them); the Hive
        # buttons sit on the flesh panel south of that pier, beside the rib gate, at (+-1568, 4934).
        hive_button(id='switch:gate_nw', room='room:bastion_nw', wall='east', along=0.0997, height=200),
        hive_button(id='switch:gate_ne', room='room:bastion_ne', wall='west', along=0.9003, height=200),
    ]
    lights += [button_light('switch:gate_nw', 'room:bastion_nw', [-1616, 4934], 200),
               button_light('switch:gate_ne', 'room:bastion_ne', [1616, 4934], 200)]
    destructibles = [{'id': f'destructible:anchor_{k}', 'of': f'deco:anchor_{k}', 'hp': 1500,
                      'material': 'stone', 'effect_scale': 3, 'on_destroyed': f'evt:anchor_{k}_broken'}
                     for k in ANCHOR_ROOM]
    sounds = [{'id': 'sound:vortex', 'room': 'room:dais', 'at': [0, 5900], 'height': 700,
               'sound': 'hesper/hh_amb_ward.wav', 'radius': 5200, 'inner_radius': 900, 'volume': 0.6}]
    return {'format': 0, 'start': {'room': 'room:gate', 'at': [0, -300], 'facing': 'n'},
            'doors': doors, 'lights': lights, 'monsters': monsters, 'spawns': spawns, 'chests': chests,
            'decorations': decorations, 'plates': plates, 'switches': switches, 'destructibles': destructibles,
            'sounds': sounds,
            'exits': [{'id': 'exit:door', 'room': 'room:gate', 'wall': 'south', 'size': [256, 256], 'surface': JAW,
                       'to': 'exit:vharakesh'}]}, casks, chests




def surge_lua():
    """The portal surge (PLAN.md "The surges"): lane V-W's Hesper.gateSurge (hesper_crown.lua) with D11's own
    config: anchors left + 1 monsters at the portal mouth into group 115, at most 12 alive; Harrowers B and Kreegan C
    by turns, a Cerberus pair every third turn."""
    h, k, c = (monster_id(row(d)) for d in ('HH Harrower B', 'HH Kreegan II C', 'HH Hound II C'))
    return (f'Hesper.gateSurge{{at = {{{MOUTH[0]}, {MOUTH[1]}, {MOUTH[2]}}}, group = 115, max_alive = 12, '
            f'count = 5 - evt.GetMapVar("hh_d11_anchors", 0), monsters = {{{h}, {k}, {h}, {k}, {h}, {c}}}}}')


def flicker_lua():
    """While the Gatekeeper lives the dead-anchored gate lets two Harrowers through every 20 s, at most 4 alive."""
    h = monster_id(row('HH Harrower B'))
    return (f'Hesper.gateSurge{{at = {{{MOUTH[0]}, {MOUTH[1] - 200}, {MOUTH[2]}}}, group = 121, max_alive = 4, '
            f'count = 2, monsters = {{{h}}}}}')


def wiring(casks, chests, vortex):
    dead = lambda g: {'kills': {'group': g}}  # noqa: E731
    gate_down = [{'hide': 'deco:gate'}, {'show': 'deco:gate_dead'},
        {'lights_off': ['light:vortex_core', 'light:vortex_tear', 'light:vortex_yard', 'light:vortex_1',
                        'light:vortex_2', 'light:vortex_3', 'light:vortex_4']},
        {'set': {'var': {'map_var': 'shut'}, 'value': 1}}, {'set': {'var': {'map_var': 'in_gate'}, 'value': 0}}]
    del vortex
    ev = [
        {'id': 'evt:arrive', 'preset': 'text', 'trigger': 'load', 'once': True,
         'text': 'The Demon Gate. Its fire breathes like a furnace, and the yard shakes with every breath.'},
        {'id': 'evt:exit', 'preset': 'exit', 'source': 'exit:door', 'title': 'Vharakesh'},
        {'id': 'evt:in_gate_on', 'preset': 'script', 'trigger': 'step', 'source': 'plate:yard_in',
         'sources': ['plate:kennel_yard', 'plate:hatch_top'], 'condition': {'not': {'map_var': 'shut'}},
         'effects': [{'set': {'var': {'map_var': 'in_gate'}, 'value': 1}}]},
        {'id': 'evt:in_gate_off', 'preset': 'script', 'trigger': 'step', 'source': 'plate:gate',
         'sources': ['plate:cradle_foot', 'plate:kennels_out'],
         'effects': [{'set': {'var': {'map_var': 'in_gate'}, 'value': 0}}]},
        {'id': 'evt:surge', 'preset': 'script', 'trigger': 'timer', 'every': 30,
         'condition': {'all': [{'map_var': 'in_gate'}, {'not': {'map_var': 'shut'}},
                               {'map_var': {'name': 'anchors', 'below': 4}}]},
         'effects': [{'shake': {'strength': 0.25, 'seconds': 1, 'at': [0, 5900, 1000], 'radius': [2500, 7000]}},
                     {'lua': surge_lua()}],
         'notes': 'The gate surges every 30 s while the party is in its reach: anchors left + 1 monsters, cap 12.'},
    ]
    for k in ANCHOR_ROOM:
        ev.append({'id': f'evt:anchor_{k}_broken', 'preset': 'script', 'trigger': 'call',
                   'effects': [{'add': {'var': {'map_var': 'anchors'}, 'value': 1}},
                               {'lua': 'evt.SetMapVar("hh_d11_anchors", evt.GetMapVar("hh_d11_anchors", 0) + 1)'},
                               {'lights_off': [f'light:horn_{k}', f'light:vortex_{k}']},
                               {'show': f'deco:anchor_{k}_broken'},
                               {'hide': f'platform:cable_{k}'},
                               {'shake': {'strength': 0.6, 'seconds': 1}},
                               {'lua': 'evt.StatusText(tr("The anchor horn shatters. The gate shudders on its '
                                       'chains. ({count} of 4)", {count = evt.GetMapVar("hh_d11_anchors", 0)}))'}]})
    ev += [
        {'id': 'evt:anchors_broken', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'once': True,
         'condition': {'all': [{'map_var': {'name': 'anchors', 'at_least': 4}}, {'not': {'map_var': 'shut'}}]},
         'effects': [{'show_actors': 120}, {'lights_on': 'light:vortex_tear'},
                     {'set': {'var': {'map_var': 'gk_in'}, 'value': 1}},
                     {'shake': {'strength': 0.8, 'seconds': 2}},
                     {'text': 'With its anchors gone the gate tears wider, and something steps through it to hold it '
                              'open: the Gatekeeper.'}]},
        # His half-health phase (PLAN.md step 3): below half his hit points the gate flickers every 12 s, not 20.
        # His actor index is his place among the placed monsters (oymap orders them by id; GK_INDEX).
        {'id': 'evt:gk_half', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'once': True,
         'condition': {'all': [{'map_var': 'gk_in'}, {'not': {'map_var': 'shut'}},
                               {'lua': f'(function() local hp, top = evt.GetMapActorHp({GK_INDEX}) '
                                       'return hp ~= nil and hp > 0 and hp * 2 < top end)()'}]},
         'effects': [{'set': {'var': {'map_var': 'gk_half'}, 'value': 1}}, {'shake': {'strength': 0.5, 'seconds': 1}},
                     {'text': 'The Gatekeeper roars, and the dead gate flickers faster behind him.'}],
         'notes': 'TODO(V-W): his row could carry `frenzy: {health_below: 0.5}` (devdocs/MONSTER_MODIFIERS.md) for '
                  'the haste; monsters.yml is V-W\'s.'},
        {'id': 'evt:gk_flicker', 'preset': 'script', 'trigger': 'timer', 'every': 20,
         'condition': {'all': [{'map_var': 'gk_in'}, {'not': {'map_var': 'shut'}}, {'not': {'map_var': 'gk_half'}}]},
         'effects': [{'add': {'var': {'map_var': 'slow_flickers'}, 'value': 1}}, {'lua': flicker_lua()}]},
        {'id': 'evt:gk_flicker_fast', 'preset': 'script', 'trigger': 'timer', 'every': 12,
         'condition': {'all': [{'map_var': 'gk_in'}, {'not': {'map_var': 'shut'}}, {'map_var': 'gk_half'}]},
         'effects': [{'add': {'var': {'map_var': 'fast_flickers'}, 'value': 1}}, {'lua': flicker_lua()}]},
        {'id': 'evt:gatekeeper_dead', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'once': True,
         'condition': {'all': [dead(120), {'map_var': 'gk_in'}]},
         'effects': [{'cinematic': {'id': 'cinematic:gate_collapse', 'then': 'evt:gate_open'}}],
         'notes': "The Gatekeeper's kill hook (lane V-W) completes Shut the Gate, pays the Gorget, sets d11_cleared."},
        {'id': 'evt:gate_down', 'preset': 'script', 'trigger': 'call', 'effects': gate_down},
        {'id': 'evt:gate_open', 'preset': 'script', 'trigger': 'call', 'opens': ['door:hold'],
         'effects': [{'text': 'The Demon Gate collapses into itself. Beyond the dead ring lies the Gatekeeper\'s '
                              'hold.'}]},
        {'id': 'evt:gate_spent', 'preset': 'script', 'trigger': 'load', 'condition': {'qbit': D11_CLEARED},
         'opens': ['door:hold'], 'effects': gate_down},
        {'id': 'evt:hold', 'preset': 'door', 'source': 'door:hold', 'title': 'The vortex',
         'condition': {'map_var': 'shut'}, 'action': 'open',
         'locked_text': 'The vortex fills the arch. Nothing passes it but the Host.'},
        {'id': 'evt:lever_nw', 'preset': 'switch', 'source': 'switch:gate_nw', 'title': 'Button',
         'opens': ['door:gate_nw'], 'sets': {'map_var': 'nw_up'}, 'text': 'A rib gate grinds up onto the dais.'},
        {'id': 'evt:lever_ne', 'preset': 'switch', 'source': 'switch:gate_ne', 'title': 'Button',
         'opens': ['door:gate_ne'], 'sets': {'map_var': 'ne_up'}, 'text': 'A rib gate grinds up onto the dais.'},
        {'id': 'evt:gate_nw', 'preset': 'door', 'source': 'door:gate_nw', 'title': 'Rib gate',
         'condition': {'map_var': 'nw_up'}, 'action': 'open',
         'locked_text': "A rib gate, barred from the North-West Anchor: a button on the anchor's wall lifts it. "
                        'The west rampart leads there.'},
        {'id': 'evt:gate_ne', 'preset': 'door', 'source': 'door:gate_ne', 'title': 'Rib gate',
         'condition': {'map_var': 'ne_up'}, 'action': 'open',
         'locked_text': "A rib gate, barred from the North-East Anchor: a button on the anchor's wall lifts it. "
                        'The east rampart leads there.'},
        {'id': 'evt:kennel_gate', 'preset': 'door', 'source': 'door:kennel_gate', 'title': 'Jaw gate',
         'opens': ['door:pen_1', 'door:pen_2', 'door:pen_3'], 'sets': {'map_var': 'pens_open'},
         'text': 'The jaw gate grinds open, and the pens behind you rattle open with it.'},
        {'id': 'evt:exit_brand', 'preset': 'teleport', 'trigger': 'step', 'source': 'plate:brand',
         'condition': {'map_var': 'shut'}, 'to': [0, -400, 0], 'direction': 270,
         'text': 'The brand on the floor flares, and the hold folds you back to the gatehouse.'},
        {'id': 'evt:black_pool', 'preset': 'script', 'source': 'deco:pool_black',
         'effects': [{'lua': f"Hesper.drinkFont('black_pool', {cog('deco:pool_black')}, 2, 122)"}],
         'notes': 'Lane K10/V-W hook: Hive Sight for 2 hours and a brood wave, once a day.'},
    ]
    for key in ('guard_w', 'guard_e', 'sw', 'se', 'kennel_w', 'cradle_stair', 'pool', 'hatchery', 'armoury', 'muster'):
        ev.append({'id': f'evt:door_{key}', 'preset': 'door', 'source': f'door:{key}',
                   'title': 'Iris' if key in ('cradle_stair', 'pool', 'hatchery') else 'Jaw door'})
    for k in (1, 2, 3):
        ev.append({'id': f'evt:pen_{k}', 'preset': 'door', 'source': f'door:pen_{k}', 'title': 'Pen gate',
                   'condition': {'map_var': 'pens_open'}, 'action': 'open',
                   'locked_text': 'The pen is barred from the yard\'s jaw gate.'})
    ev.append({'id': 'evt:den', 'preset': 'door', 'source': 'door:den', 'title': 'Bone leaf'})
    ev.append({'id': 'evt:cache', 'preset': 'door', 'source': 'door:cache', 'title': 'Flesh leaf'})
    for c in chests:
        key = c['id'].split(':')[1]
        ev.append({'id': f'evt:chest_{key}', 'preset': 'chest', 'source': c['id'], 'title': 'Chest'})
    for key, _, _, stat in casks:
        ev.append({'id': f'evt:cask_{key}', 'preset': 'script', 'source': f'deco:cask_{key}',
                   'effects': [{'lua': f"Hesper.drinkCask('{stat}', {cog('deco:cask_' + key)})"}]})
    # The collapse (9 s): the ring from the yard's middle, the vortex imploding, the crest falling onto the dais.
    shots = [
        {'at': [0, 2600, 260], 'look_at': [0, 6100, 1100], 'seconds': 3.0, 'fov': 70, 'easing': 'smooth',
         'keys': [{'at': [0, 3200, 320], 'look_at': [0, 6100, 1100], 'seconds': 3.0}]},
        {'at': [0, 5100, 600], 'look_at': [0, 6140, 1100], 'seconds': 3.0, 'fov': 60, 'easing': 'smooth',
         'keys': [{'at': [0, 5400, 700], 'look_at': [0, 6140, 1100], 'seconds': 3.0}]},
        {'at': [-900, 5000, 900], 'look_at': [0, 6000, 900], 'seconds': 2.6, 'fov': 74},
        {'party': True, 'seconds': 0.4},
    ]
    cin = {'id': 'cinematic:gate_collapse', 'shots': shots,
           'cues': [{'at': 1.0, 'shake': 0.4, 'seconds': 1.5}, {'at': 4.5, 'event': 'evt:gate_down'},
                    {'at': 4.6, 'shake': 1.0, 'seconds': 2.0},
                    {'at': 4.6, 'subtitle': 'The vortex folds into a point and is gone.', 'seconds': 3}]}
    return {'format': 0,
            'variables': ['in_gate', 'shut', 'anchors', 'gk_in', 'nw_up', 'ne_up', 'pens_open', 'gk_half',
                          'slow_flickers', 'fast_flickers'],
            'events': ev, 'cinematics': [cin]}


def playtest(objs):
    """playtest.yml from playtest.in.yml: the Gatekeeper's actor index and hit points from the built tables (lane KB
    rescales monsters: never hard-code them) and the map variables' numbers from ids.lock.yml."""
    table = os.path.join(HERE, '..', '..', '..', '..', '..', 'output/hesper_hive/root/worlds/hesper/data_tables/'
                         'monster_data.txt')
    gk_id = monster_id(row('HH Gatekeeper'))
    gk_hp = next(int(line.split('\t')[4]) for line in open(table) if line.startswith(f'{gk_id}\t'))
    lock = yaml.safe_load(open(os.path.join(HERE, 'ids.lock.yml'))) or {}
    mv = lock.get('map_vars') or {}
    text = open(os.path.join(HERE, 'playtest.in.yml')).read()
    for key, value in {'GK_INDEX': GK_INDEX, 'GK_ID': gk_id, 'GK_HP': gk_hp, 'GK_HIT': gk_hp * 6 // 10,
                       'MV_HALF': mv.get('gk_half', -1), 'MV_SLOW': mv.get('slow_flickers', -1),
                       'MV_FAST': mv.get('fast_flickers', -1)}.items():
        text = text.replace('{' + key + '}', str(value))
    with open(os.path.join(HERE, 'playtest.yml'), 'w') as f:
        f.write(text.replace('# Template: gen.py writes playtest.yml from it.', '# Generated by gen.py from playtest.in.yml.'))


if __name__ == '__main__':
    rooms_data, vortex = rooms()
    objs, casks, chests = objects()
    objs['decorations'] += [d for d in RIB_DECOS if d]
    vdl.save('d11')
    GK_INDEX = sorted(m['id'] for m in objs['monsters']).index('monster:gatekeeper')
    dump(os.path.join(HERE, 'rooms.yml'), rooms_data)
    dump(os.path.join(HERE, 'objects.yml'), objs)
    dump(os.path.join(HERE, 'wiring.yml'), wiring(casks, chests, vortex))
    playtest(objs)
    print('wrote rooms.yml objects.yml wiring.yml')
    print('stand-ins:', map2_rows.standins_used() or 'none')
