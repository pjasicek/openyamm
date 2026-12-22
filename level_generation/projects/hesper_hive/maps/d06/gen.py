#!/usr/bin/env python3
"""D06 The Gullet (hh_d06.blv, map 9216): writes rooms.yml, objects.yml, wiring.yml of this Studio project.

Built by lane KD from lane K3's plan (PLAN.md, plan.py) and lane K2's paintings (concept/kreegfall_art/d06: the
throat, the bile hall, the Maw chamber), in the Hive pattern of maps/kit.py: chitin plates, girders and piers frame
flesh panels; bone rib arches cross the vaults; yellow-green bile is the main light. Generated files: change this
script, then run it, `oymap fmt` and `oymap validate`.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from common import ROOM_AMBIENT, opening_finishes, exit_frame, ngon, rect, surf, dump, q  # noqa: E402
import kit  # noqa: E402
import pools  # noqa: E402
from kit import (CHITIN, GIRDER, CALM, FLESH, SKIN, BONE, HORN, BASALT, DRESSED, FLOOR, CRUST, IRIS, BILE,  # noqa
                 ICHOR, TAR, FLESH_FLOOR, door_spans, rib_vault, dome_ribs, ngon_piers, ngon_side_index, horn,
                 arch)

LIPS = [[-768, -384], [768, -384], [704, 256], [256, 448], [-256, 448], [-704, 256]]
STOMACH = [[-960, 5492], [960, 5492], [1408, 5940], [1408, 7348], [960, 7796], [-960, 7796], [-1408, 7348],
           [-1408, 5940]]
COIL = [[640, 8244, -1152], [640, 9216, -1376], [-1600, 9216, -1376], [-1600, 8800, -1536]]
PHARYNX_C = (0, 2442)
CARDIA_C = (0, 5076)
NODE_W, NODE_E = (-2636, 6100), (2636, 6100)
GANGLIA = [('w', 'node_w', NODE_W), ('nw', 'liver_node', (-2640, 8288)), ('e', 'node_e', NODE_E),
           ('ne', 'gall_node', (2640, 8288))]
MAW = (0, 7560)
POOL_C = (2640, 7344)
ALVEOLI = [(-2900, 2400), (-2200, 2500), (-2600, 3150), (-3000, 3800), (-2050, 3700)]
# The Stomach's bile pools (sunken under the walkable floor at -1152), crossed by the rib bridges.
POOLS = {'w': rect(-816, 6116, -208, 6984), 'e': rect(208, 6116, 816, 6984),
         'sw': [[-944, 5508], [-608, 5508], [-608, 5956], [-1392, 5956]],
         'se': [[608, 5508], [944, 5508], [1392, 5956], [608, 5956]]}


def cog(key):
    """A decoration's number in the built map (ids.lock.yml keeps it once given): the cog the Lua hooks take."""
    import yaml
    lock = yaml.safe_load(open(os.path.join(HERE, 'ids.lock.yml'))) or {}
    return (lock.get('decorations') or {})[key]


def room(key, name, outline, floor, ceiling, theme, **details):
    return {'id': 'room:' + key, 'name': name, 'outline': outline, 'floor': floor, 'ceiling': ceiling,
            'theme': 'theme:' + theme, **details}


def op(a, b, width, height=256, **details):
    return {'id': f'open:{a}_{b}', 'from': 'room:' + a, 'to': 'room:' + b, 'width': width, 'height': height,
            **details}


def coil_walls():
    """Lane KD2: the coil climbs (its path points carry heights), so it takes no bands, only panels over the walls'
    whole height: upright flesh and membrane strips with bone ribs between them, chitin showing in the gaps (the
    walls' lengths are the built outline's, from `oymap validate`; the two 256 ends are walls 3 and 7)."""
    # The strips cover each wall end to end and are few and broad: each strip's corners are corners of the floor and
    # ceiling faces too (a face takes at most 20). One unit of four strips per wall, two on the long middle stretch.
    unit = [(128, CALM), (48, BONE), (128, SKIN), (64, CHITIN)]
    walls = []
    for wall, length in ((0, 1100), (1, 2496), (2, 544), (4, 288), (5, 1984), (6, 844)):
        units = 2 if length > 1500 else 1
        scale = length / (units * sum(w for w, _ in unit))
        panels, x = [], 0
        for k in range(units * len(unit)):
            width, surface = unit[k % len(unit)]
            width = length - x if k == units * len(unit) - 1 else q(width * scale)
            panels.append({'offset': x, 'length': width, 'surface': surface})
            x += width
        walls.append({'wall': wall, 'panels': panels})
    return walls


def rooms():
    rs = [
        room('lips', 'The Lips', LIPS, 0, 320, 'maw',
             platforms=[p for x in (-576, -320, 320, 576) for p in horn([x, 208], height=240, base=88)],
             notes='Arrival; the exit to Kreegfall is the south wall. Four tooth ridges.'),
        room('tongue', 'Tongue Ramp', rect(-224, 480, 224, 1760), 0, 320, 'throat', ambient=12,
             slope={'to': -384, 'toward': 'n'}, ceiling_slope={'to': -64, 'toward': 'n'}, bands=[]),
        room('pharynx', 'The Pharynx', ngon(PHARYNX_C, 704, 8), -384, 256, 'throat',
             ceiling_levels=[{'ceiling': 448, 'top_scale': 0.4}]),
        room('windpipe', 'Windpipe', rect(-1600, 2234, -682, 2650), -384, -64, 'throat'),
        room('lung', 'The Lung', rect(-3392, 1920, -1632, 4224), -384, 256, 'lung',
             pillars=[{'outline': ngon(c, 192, 8), 'surface': SKIN} for c in ALVEOLI]),
        room('air_sac', 'Air Sac', rect(-4032, 2560, -3424, 3136), -384, -64, 'membrane'),
        room('sal_duct', 'Salivary Duct', rect(682, 2234, 1600, 2650), -384, -64, 'throat'),
        room('gland', 'Salivary Gland', rect(1632, 1920, 3392, 4224), -384, 256, 'acid', ambient=22,
             levels=[{'id': 'level:gland_pool', 'outline': rect(1888, 2176, 3136, 3968), 'floor': -448,
                      'surface': BILE, 'edge': CHITIN}],
             flights=[{'from': [2000, 2320], 'to': [2000, 2176], 'to_height': -384, 'width': 128},
                      {'from': [3024, 3820], 'to': [3024, 3968], 'to_height': -384, 'width': 128}],
             platforms=[{'outline': rect(1888, 2960, 2368, 3088), 'rise': 64, 'surface': BONE,
                         'top_surface': FLOOR, 'notes': 'Bone causeway over the acid.'},
                        {'outline': rect(2368, 2880, 2656, 3168), 'rise': 64, 'surface': CHITIN,
                         'top_surface': FLOOR, 'notes': 'The island: a cask and a gizzard.'}],
             ceiling_levels=[{'outline': rect(1760, 2048, 3264, 4096), 'ceiling': 448, 'top_scale': [0.5, 0.8]}]),
        room('esophagus', 'Esophagus', rect(-224, 3124, 224, 4660), -384, -64, 'throat', ambient=14,
             slope={'to': -768, 'toward': 'n'}, ceiling_slope={'to': -448, 'toward': 'n'}, bands=[],
             notes='Painting d06_a: the throat falls north under bone rib rings, bile running at the walls\' foot.'),
        room('cardia', 'Cardia', ngon(CARDIA_C, 416, 8), -768, -384, 'membrane'),
        room('shaft', 'Swallow Shaft', rect(-288, 4788, 288, 5460), -1152, -800, 'membrane'),
        room('stomach', 'The Stomach', STOMACH, -1152, 128, 'gut', ambient=20,
             # Lane FN (2026-11-28): sunken pools here are 32 deep (were 64): a monster that falls in climbs out
             # (tests/floor_traps.py).
             levels=[{'id': f'level:bile_{k}', 'outline': o, 'floor': -1184, 'surface': BILE, 'edge': CHITIN}
                     for k, o in POOLS.items()],
             platforms=[{'id': 'platform:bridge_w', 'outline': rect(-816, 6436, -208, 6564), 'base': 32, 'rise': 32,
                         'surface': BONE, 'top_surface': FLOOR, 'bottom_surface': BONE},
                        {'id': 'platform:bridge_e', 'outline': rect(208, 6436, 816, 6564), 'base': 32, 'rise': 32,
                         'surface': BONE, 'top_surface': FLOOR, 'bottom_surface': BONE}],
             flights=[{'from': [-512, 6300], 'to': [-512, 6116], 'to_height': -1152, 'width': 128},
                      {'from': [512, 6300], 'to': [512, 6116], 'to_height': -1152, 'width': 128},
                      {'from': [-512, 6800], 'to': [-512, 6984], 'to_height': -1152, 'width': 128},
                      {'from': [512, 6800], 'to': [512, 6984], 'to_height': -1152, 'width': 128}],
             notes='Paintings d06_b and d06_c: bile pools between chitin walkways, the Maw in the north wall.'),
        room('bronchus', 'Bronchus', rect(-2796, 4256, -2476, 5512), -384, -64, 'throat',
             slope={'to': -1152, 'toward': 'n', 'steps': 24}, ceiling_slope={'to': -832, 'toward': 'n'},
             bands=[]),
        room('node_w', 'West Nerve Node', ngon(NODE_W, 576, 12), -1152, -640, 'nerve',
             ceiling_levels=[{'ceiling': -448, 'top_scale': 0.35}]),
        room('nerve_w', 'West Nerve', rect(-2048, 5972, -1440, 6228), -1152, -864, 'nerve'),
        room('liver_duct', 'Hepatic Duct', rect(-1792, 7060, -1440, 7316), -1152, -896, 'throat'),
        room('liver', 'Liver Lobe', rect(-3456, 6688, -1824, 8000), -1152, -512, 'gut', ambient=12,
             levels=[{'id': 'level:liver_pool', 'outline': ngon((-2650, 7350), 208, 12), 'floor': -1184,
                      'surface': ICHOR, 'edge': CHITIN}],
             notes='Lane KD2: an ichor seep in the lobe, the room\'s lit subject.'),
        room('liver_node', 'Liver Node', rect(-2960, 8032, -2320, 8544), -1152, -576, 'nerve'),
        room('gland_duct', 'Gland Duct', rect(2476, 4256, 2796, 5512), -384, -64, 'throat',
             slope={'to': -1152, 'toward': 'n', 'steps': 24}, ceiling_slope={'to': -832, 'toward': 'n'},
             bands=[]),
        room('node_e', 'East Nerve Node', ngon(NODE_E, 576, 12), -1152, -640, 'nerve',
             ceiling_levels=[{'ceiling': -448, 'top_scale': 0.35}]),
        room('nerve_e', 'East Nerve', rect(1440, 5972, 2048, 6228), -1152, -864, 'nerve'),
        room('gall_duct', 'Bile Duct', rect(1440, 7060, 1792, 7316), -1152, -896, 'throat'),
        room('gall', 'Gall Bladder', rect(1824, 6688, 3456, 8000), -1152, -384, 'gut', ambient=13,
             levels=[{'id': 'level:black_pool', 'outline': ngon(POOL_C, 384, 12), 'floor': -1184, 'surface': TAR,
                      'edge': CHITIN},
                     {'id': 'level:gall_bile', 'outline': ngon((2320, 6900), 160, 10), 'floor': -1184,
                      'surface': BILE, 'edge': CHITIN}]),
        room('gall_node', 'Gall Node', rect(2320, 8032, 2960, 8544), -1152, -576, 'nerve'),
        room('pylorus', 'Pylorus', rect(448, 7828, 832, 8212), -1152, -832, 'membrane'),
        {'id': 'room:coil', 'name': 'Intestine Coil', 'path': COIL, 'width': 256, 'floor': -1152,
         'ceiling': -832, 'theme': 'theme:throat', 'walls': coil_walls()},
        room('divert', 'Diverticulum', rect(-1088, 9376, -512, 9856), -1376, -1056, 'membrane'),
        room('hoard', 'Swallowed Hoard', rect(-2048, 8128, -1152, 8768), -1536, -1088, 'gut'),
    ]
    by = {r['id']: r for r in rs}
    ops = [
        op('lips', 'tongue', 256, 256),
        op('tongue', 'pharynx', 256, 256),
        arch(op('pharynx', 'windpipe', 256, 224), 64),
        op('windpipe', 'lung', 256, 256),
        op('lung', 'air_sac', 192, 224),
        arch(op('pharynx', 'sal_duct', 256, 224), 64),
        op('sal_duct', 'gland', 256, 256),
        op('pharynx', 'esophagus', 256, 288),
        op('esophagus', 'cardia', 256, 288),
        {'id': 'open:cardia_shaft', 'from': 'room:cardia', 'to': 'room:shaft', 'in': 'floor',
         'outline': ngon(CARDIA_C, 192, 8)},
        op('shaft', 'stomach', 288, 288),
        op('lung', 'bronchus', 256, 256),
        op('bronchus', 'node_w', 224, 256),
        arch(op('node_w', 'nerve_w', 224, 224), 32),
        op('nerve_w', 'stomach', 224, 256),
        arch(op('node_w', 'liver', 224, 256), 96),
        arch(op('liver', 'liver_duct', 224, 192), 48),
        op('liver_duct', 'stomach', 224, 224),
        arch(op('liver', 'liver_node', 224, 256), 96),
        op('gland', 'gland_duct', 256, 256),
        op('gland_duct', 'node_e', 224, 256),
        arch(op('node_e', 'nerve_e', 224, 224), 32),
        op('nerve_e', 'stomach', 224, 256),
        arch(op('node_e', 'gall', 224, 256), 96),
        arch(op('gall', 'gall_duct', 224, 192), 48),
        op('gall_duct', 'stomach', 224, 224),
        arch(op('gall', 'gall_node', 224, 256), 96),
        op('stomach', 'pylorus', 256, 256),
        op('pylorus', 'coil', 224, 288),
        op('coil', 'divert', 192, 224),
        op('coil', 'hoard', 256, 288),
    ]
    themes = [
        {'id': 'theme:maw', 'wall': FLESH, 'floor': FLESH_FLOOR, 'ceiling': SKIN,
         'bands': [{'height': 96, 'surface': BONE}], 'reveal': GIRDER, 'door': IRIS},
        {'id': 'theme:throat', 'wall': CHITIN, 'floor': FLOOR, 'ceiling': FLESH,
         'bands': [{'height': 96, 'surface': BASALT}], 'reveal': GIRDER, 'door': IRIS},
        {'id': 'theme:lung', 'wall': CHITIN, 'floor': FLESH_FLOOR, 'ceiling': SKIN,
         'bands': [{'height': 96, 'surface': BASALT}], 'reveal': GIRDER, 'door': IRIS},
        {'id': 'theme:acid', 'wall': CHITIN, 'floor': FLOOR, 'ceiling': FLESH,
         'bands': [{'height': 96, 'surface': BASALT}], 'reveal': GIRDER, 'door': IRIS},
        {'id': 'theme:gut', 'wall': CHITIN, 'floor': FLOOR, 'ceiling': FLESH,
         'bands': [{'height': 96, 'surface': BASALT}], 'reveal': GIRDER, 'door': IRIS},
        {'id': 'theme:nerve', 'wall': CHITIN, 'floor': FLESH_FLOOR, 'ceiling': FLESH,
         'bands': [{'height': 72, 'surface': BASALT}, {'height': 96, 'surface': GIRDER}], 'reveal': GIRDER,
         'door': IRIS},
        {'id': 'theme:membrane', 'wall': CHITIN, 'floor': FLESH_FLOOR, 'ceiling': CHITIN,
         'bands': [{'height': 96, 'surface': BASALT}], 'reveal': GIRDER, 'door': IRIS},
    ]
    opening_finishes(rs, themes, [o for o in ops if o.get('in') != 'floor'], FLOOR, 32)
    exit_frame(by['room:lips'], 'south', DRESSED, {**GIRDER, 'offset': [16, 24]}, width=256, jamb_width=16)
    form(rs, ops)
    return {'format': 0, 'themes': themes, 'defaults': {'theme': 'theme:throat', 'ambient': ROOM_AMBIENT},
            'rooms': rs, 'openings': ops}


def hive_bays(room, spans, **kw):
    """kit.hive_bays with this map's fuller flesh panels (texture share: chitin under about 45 %)."""
    floor = room.get('floor', 0)
    top = room['ceiling'] - floor - kw.get('frieze', 64)
    kw.setdefault('panel_inset', 12)
    kw.setdefault('panel_top', top - kw.get('frame', 24) - 16)
    # Lane KD2: basalt at the foot (the themes' 96 band and the piers' lower blocks) and panels cut round openings
    # rather than dropped, so chitin stays under about 45 % of a room's walls.
    kw.setdefault('band', 96)
    kw.setdefault('pier_base', BASALT)
    kw.setdefault('split', True)
    return kit.hive_bays(room, spans, **kw)


def form(rs, ops):
    by = {r['id']: r for r in rs}
    spans = door_spans([r for r in rs if 'outline' in r], [o for o in ops if 'room:coil' not in (o['from'], o['to'])])
    spans.setdefault('room:lips', []).append((0, 768 - 144, 768 + 144, 0, 272))     # the exit, south wall
    hive_bays(by['room:lips'], spans, bay=320, piers=False, panel=CALM, band=96, frieze=48, panel_top=240)
    for key in ('tongue', 'esophagus', 'bronchus', 'gland_duct'):
        hive_bays(by['room:' + key], spans, bay=320, panel=FLESH, panel_alt=CALM, pier=(48, 40), panel_inset=8)
    # Lane KD2: thin bile seeps down the throat's walls (painting d06_a's glowing gutters; a liquid face, so it glows
    # and lights the walls in the bake), in every other gap between the bays. Wider ones show the lava shader's cells
    # as big cartoon blobs.
    for key in ('tongue', 'esophagus'):
        r = by['room:' + key]
        ys = [p[1] for p in r['outline']]
        length = max(ys) - min(ys)
        n = max(1, round(length / 320))
        for k in range(1, n, 2):
            at = q(length * k / n)
            for wall in r['walls']:
                if wall['wall'] in (1, 3):
                    wall['panels'].append({'offset': at - 8, 'length': 16, 'surface': BILE})
    # Bone rib rings across the throat (painting d06_a): each an arch of three bars under the sloping ceiling.
    for key, (y0, y1, c0, c1) in {'tongue': (480, 1760, 320, -64), 'esophagus': (3124, 4660, -64, -448)}.items():
        r = by['room:' + key]
        beams = r.setdefault('beams', [])
        for y in range(y0 + 160, y1 - 96, 256):
            c = c0 + (c1 - c0) * (y - y0) / (y1 - y0)
            for sgn in (-1, 1):
                beams.append({'path': [[sgn * 222, y], [sgn * 120, y]], 'width': 48, 'depth': 40,
                              'bottom': q(c - 200), 'bottom_end': q(c - 64), 'surface': BONE})
            beams.append({'path': [[-120, y], [120, y]], 'width': 48, 'depth': 40, 'bottom': q(c - 64),
                          'surface': BONE})
    for key in ('windpipe', 'sal_duct'):
        r = by['room:' + key]
        hive_bays(r, spans, bay=256, panel=FLESH, frieze=48, panel_inset=4)
        xs = [p[0] for p in r['outline']]
        r['beams'] = [{'path': [[x, 2236], [x, 2648]], 'width': 48, 'depth': 40, 'bottom': -136, 'surface': BONE}
                      for x in range(min(xs) + 128, max(xs) - 64, 256)]
    ngon_piers(by['room:pharynx'], PHARYNX_C, 704, 8, pier=(112, 48), frieze=64,
               skip={ngon_side_index(8, a) for a in (270, 180, 0, 90)})
    hive_bays(by['room:pharynx'], spans, bay=540, piers=False, panel=FLESH, frieze=64)
    by['room:pharynx']['beams'] = dome_ribs(PHARYNX_C, 704, 8, 256, 448, 0.4, spring=96)
    hive_bays(by['room:lung'], spans, bay=440, panel=FLESH, frieze=64)
    hive_bays(by['room:gland'], spans, bay=440, panel=CALM, frieze=64)
    hive_bays(by['room:air_sac'], spans, bay=300, panel=SKIN, frieze=32, piers=False)
    for key in ('cardia', 'shaft', 'pylorus', 'divert', 'nerve_w', 'nerve_e', 'liver_duct', 'gall_duct',
                'liver_node', 'gall_node'):
        hive_bays(by['room:' + key], spans, bay=288, piers=False, panel=FLESH if 'nerve' in key else CALM,
                  panel_alt=SKIN, frieze=32)
    for key in ('liver', 'gall', 'hoard'):
        hive_bays(by['room:' + key], spans, bay=384, panel=FLESH if key == 'liver' else CALM, frieze=64,
                  panel_inset=4)
    for key, c in (('node_w', NODE_W), ('node_e', NODE_E)):
        r = by['room:' + key]
        hive_bays(r, spans, bay=300, piers=False, panel=SKIN, frieze=64)
        r['beams'] = dome_ribs(c, 576, 12, -640, -448, 0.35, spring=64, width=40, depth=32)
    # The Stomach: piers on its straight sides, bone ribs over a raised vault, the Maw's ring in the north wall.
    st = by['room:stomach']
    hive_bays(st, spans, bay=448, pier=(128, 56), panel=FLESH, frieze=96, panel_inset=4)
    rib_vault(st, 384, [6000, 6400, 6800, 7200], axis='y', gap=448, scale=0.4, width=72, depth=48, spring=160,
              bounds=(-1408, 1408, 5492, 7796))
    walls = st.setdefault('walls', [])
    north = next((w for w in walls if w['wall'] == 4), None)
    if north is None:
        north = {'wall': 4, 'panels': []}
        walls.append(north)
    # Clear the north wall's middle for the Maw's ring (its bays' panels), then the ring: a flesh iris in a chitin
    # frame with horn teeth round it.
    north['panels'] = [pnl for pnl in north['panels'] if pnl['offset'] + pnl['length'] <= 448
                       or pnl['offset'] >= 1472]
    north['panels'] += [{'offset': 512, 'length': 128, 'bottom': 96, 'height': 896, 'surface': CHITIN},
                        {'offset': 1280, 'length': 128, 'bottom': 96, 'height': 896, 'surface': CHITIN},
                        {'offset': 640, 'length': 640, 'bottom': 96, 'height': 96, 'surface': CHITIN},
                        {'offset': 640, 'length': 640, 'bottom': 896, 'height': 96, 'surface': CHITIN},
                        {'offset': 640, 'length': 640, 'bottom': 192, 'height': 704, 'surface': IRIS}]
    for k in range(9):
        a = math.radians(200 + k * 17.5)
        x, y = MAW[0] + 470 * math.cos(a), 7796 - 40 - 40 * abs(math.sin(a))
        st['platforms'].extend(horn([q(x), q(7700 - (k % 2) * 40)], height=260 + (k % 3) * 40, base=72))


def objects():
    ff = 'hh_horn_fire_bowl'
    decorations = [
        {'id': 'deco:fire_exit_w', 'room': 'room:lips', 'at': [-400, -260], 'decoration': ff},
        {'id': 'deco:fire_exit_e', 'room': 'room:lips', 'at': [400, -260], 'decoration': ff},
        {'id': 'deco:fire_pharynx_w', 'room': 'room:pharynx', 'at': [-420, 2700], 'decoration': ff},
        {'id': 'deco:fire_pharynx_e', 'room': 'room:pharynx', 'at': [420, 2700], 'decoration': ff},
        {'id': 'deco:fire_ledge_w', 'room': 'room:stomach', 'at': [-700, 7400], 'decoration': ff},
        {'id': 'deco:fire_ledge_e', 'room': 'room:stomach', 'at': [700, 7400], 'decoration': ff},
        {'id': 'deco:fire_landing_w', 'room': 'room:stomach', 'at': [-450, 5620], 'decoration': ff},
        {'id': 'deco:fire_landing_e', 'room': 'room:stomach', 'at': [450, 5620], 'decoration': ff},
        {'id': 'deco:fire_liver', 'room': 'room:liver', 'at': [-2000, 7880], 'decoration': ff},
        {'id': 'deco:fire_liver2', 'room': 'room:liver', 'at': [-3300, 7200], 'decoration': ff},
        {'id': 'deco:fire_gall', 'room': 'room:gall', 'at': [3300, 7880], 'decoration': ff},
        {'id': 'deco:fire_hoard2', 'room': 'room:hoard', 'at': [-1950, 8220], 'decoration': ff},
        {'id': 'deco:fire_lips_w', 'room': 'room:lips', 'at': [-480, 300], 'decoration': ff},
        {'id': 'deco:fire_lips_e', 'room': 'room:lips', 'at': [480, 300], 'decoration': ff},
        {'id': 'deco:fire_hoard', 'room': 'room:hoard', 'at': [-1250, 8660], 'decoration': ff},
        {'id': 'deco:black_pool', 'room': 'room:gall', 'at': [3180, 7560], 'decoration': 'hh_ichor_pool'},
    ]
    casks = [('air_sac', 'room:air_sac', [-3900, 3040], 'luck'), ('gland', 'room:gland', [2600, 3100], 'accuracy'),
             ('liver', 'room:liver', [-3360, 7900], 'might'), ('divert', 'room:divert', [-1000, 9760], 'speed')]
    for key, rm, at, stat in casks:
        decorations.append({'id': f'deco:cask_{key}', 'room': rm, 'at': at, 'decoration': f'hh_ichor_cask_{stat}'})
    bile = [255, 235, 80]
    lights = [
        {'id': 'light:gland_n', 'room': 'room:gland', 'at': [2512, 3600], 'height': 20, 'radius': 500,
         'color': [170, 255, 90], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.2}},
        {'id': 'light:gland_s', 'room': 'room:gland', 'at': [2512, 2500], 'height': 20, 'radius': 500,
         'color': [170, 255, 90], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.23}},
        {'id': 'light:esophagus_s', 'room': 'room:esophagus', 'at': [0, 3500], 'height': 40, 'radius': 420,
         'color': [200, 230, 60]},
        {'id': 'light:esophagus_n', 'room': 'room:esophagus', 'at': [0, 4300], 'height': 40, 'radius': 420,
         'color': [200, 230, 60]},
        {'id': 'light:maw', 'room': 'room:stomach', 'at': [0, 7400], 'height': 200, 'radius': 650,
         'color': [210, 36, 26], 'pulse': {'intensity': [0.5, 1.0], 'frequency': 0.3}},
        {'id': 'light:liver_pool', 'room': 'room:liver', 'at': [-2650, 7350], 'height': 48, 'radius': 900,
         'color': [235, 70, 40], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.18}},
        {'id': 'light:black_pool', 'room': 'room:gall', 'at': list(POOL_C), 'height': 40, 'radius': 1100,
         'color': [120, 200, 60], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.15}},
        {'id': 'light:lung_sac', 'room': 'room:lung', 'at': [-2500, 2100], 'height': 300, 'radius': 700,
         'color': [255, 150, 150]},
        {'id': 'light:lung_sac2', 'room': 'room:lung', 'at': [-2400, 4000], 'height': 300, 'radius': 700,
         'color': [255, 150, 150]},
        {'id': 'light:air_sac', 'room': 'room:air_sac', 'at': [-3728, 2848], 'height': 200, 'radius': 450,
         'color': [255, 150, 150]},
        {'id': 'light:cardia', 'room': 'room:cardia', 'at': list(CARDIA_C), 'height': 250, 'radius': 450,
         'color': [255, 120, 110]},
        {'id': 'light:shaft', 'room': 'room:shaft', 'at': [0, 5300], 'height': 200, 'radius': 500,
         'color': [255, 120, 110]},
        {'id': 'light:coil_a', 'room': 'room:coil', 'at': [640, 8900], 'height': 200, 'radius': 500,
         'color': [255, 150, 150]},
        {'id': 'light:coil_b', 'room': 'room:coil', 'at': [-600, 9216], 'height': 200, 'radius': 500,
         'color': [255, 150, 150]},
        {'id': 'light:divert', 'room': 'room:divert', 'at': [-800, 9616], 'height': 200, 'radius': 400,
         'color': [255, 150, 150]},
        {'id': 'light:windpipe', 'room': 'room:windpipe', 'at': [-1140, 2442], 'height': 200, 'radius': 450,
         'color': [255, 130, 120]},
        {'id': 'light:sal_duct', 'room': 'room:sal_duct', 'at': [1140, 2442], 'height': 200, 'radius': 450,
         'color': [200, 230, 60]},
    ]
    for k, (key, pool) in enumerate(POOLS.items()):
        xs = [p[0] for p in pool]
        ys = [p[1] for p in pool]
        lights.append({'id': f'light:bile_{key}', 'room': 'room:stomach', 'at': [q(sum(xs) / len(xs)),
                       q(sum(ys) / len(ys))], 'height': 30, 'radius': 760, 'color': bile[:2] + [60],
                       'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.2 + 0.03 * k}})
    for k, (key, rm, c) in enumerate(GANGLIA):
        lights.append({'id': f'light:ganglion_{key}', 'room': 'room:' + rm, 'at': list(c), 'height': 300,
                       'radius': 700, 'color': [190, 80, 255], 'pulse': {'intensity': [0.4, 1.0], 'frequency': 1.2}})
    monsters = [
        {'id': 'monster:lips_w', 'room': 'room:lips', 'at': [-300, 80], 'monster': 'HH Kreegan C', 'group': 50,
         'hostile': True, 'facing': 's', 'leash': 600},
        {'id': 'monster:lips_e', 'room': 'room:lips', 'at': [300, 80], 'monster': 'HH Kreegan C', 'group': 50,
         'hostile': True, 'facing': 's', 'leash': 600},
        {'id': 'monster:pharynx', 'room': 'room:pharynx', 'at': [0, 2700], 'monster': 'HH Kreegan C', 'group': 51,
         'hostile': True, 'facing': 's'},
        {'id': 'monster:maw', 'room': 'room:stomach', 'at': list(MAW), 'monster': 'HH Gullet Maw',
         'name': 'The Gullet Maw', 'group': 60, 'hostile': True, 'immobile': True, 'facing': 's',
         'carries': 11406},  # H-106: the Reflex Mesh, in its corpse
    ]
    for k, (key, rm, c) in enumerate(GANGLIA):
        monsters.append({'id': f'monster:ganglion_{key}', 'room': 'room:' + rm, 'at': list(c),
                         'monster': 'HH Ganglion A', 'group': 61 + k, 'hostile': True})
    spawns = [
        {'id': 'spawn:pharynx', 'room': 'room:pharynx', 'offset': [-250, 0], 'slot': 1},
        {'id': 'spawn:windpipe', 'room': 'room:windpipe', 'offset': [0, 0], 'slot': 2},
        {'id': 'spawn:lung_bloat', 'room': 'room:lung', 'at': [-2500, 2900], 'slot': 3},
        {'id': 'spawn:lung_bloat2', 'room': 'room:lung', 'at': [-2300, 3400], 'slot': 3},
        {'id': 'spawn:lung_brood', 'room': 'room:lung', 'at': [-1900, 3100], 'slot': 1},
        {'id': 'spawn:sal_duct', 'room': 'room:sal_duct', 'offset': [0, 0], 'slot': 2},
        {'id': 'spawn:gland_rim_s', 'room': 'room:gland', 'at': [2500, 2040], 'slot': 2},
        {'id': 'spawn:gland_rim_n', 'room': 'room:gland', 'at': [2500, 4100], 'slot': 2},
        {'id': 'spawn:esophagus', 'room': 'room:esophagus', 'offset': [0, -200], 'slot': 1},
        {'id': 'spawn:bronchus', 'room': 'room:bronchus', 'offset': [0, -300], 'slot': 1},
        {'id': 'spawn:node_w', 'room': 'room:node_w', 'offset': [0, -300], 'slot': 1},
        {'id': 'spawn:node_e', 'room': 'room:node_e', 'offset': [0, -300], 'slot': 2},
        {'id': 'spawn:liver_bloat', 'room': 'room:liver', 'at': [-2900, 7300], 'slot': 3},
        {'id': 'spawn:liver_crawl', 'room': 'room:liver', 'at': [-2300, 7600], 'slot': 2},
        {'id': 'spawn:gall_bloat', 'room': 'room:gall', 'at': [2200, 7100], 'slot': 3},
        {'id': 'spawn:coil', 'room': 'room:coil', 'at': [640, 8800], 'slot': 2},
    ]
    gz = 'hh_hoard_gizzard'
    chests = [
        {'id': 'chest:lung', 'room': 'room:lung', 'at': [-3200, 2100], 'decoration': gz, 'facing': 0,
         'treasure_level': 5, 'random_items': 2},
        {'id': 'chest:air_sac', 'room': 'room:air_sac', 'at': [-3900, 2700], 'decoration': gz, 'facing': 0,
         'treasure_level': 6, 'random_items': 3, 'gold': 3000},
        {'id': 'chest:gland', 'room': 'room:gland', 'at': [2560, 2960], 'decoration': gz, 'facing': 180,
         'treasure_level': 6, 'random_items': 2},
        {'id': 'chest:liver', 'room': 'room:liver', 'at': [-3360, 6800], 'decoration': gz, 'facing': 0,
         'treasure_level': 6, 'random_items': 3},
        {'id': 'chest:gall', 'room': 'room:gall', 'at': [3360, 6800], 'decoration': gz, 'facing': 180,
         'treasure_level': 6, 'random_items': 3},
        {'id': 'chest:divert', 'room': 'room:divert', 'at': [-600, 9760], 'decoration': gz, 'facing': 270,
         'treasure_level': 6, 'random_items': 3},
        {'id': 'chest:hoard', 'room': 'room:hoard', 'at': [-1900, 8660], 'decoration': 'hh_war_coffer',
         'facing': 0, 'treasure_level': 6, 'random_items': 4, 'gold': 8000},
        {'id': 'chest:hoard_cage', 'room': 'room:hoard', 'at': [-1300, 8250], 'decoration': 'hh_spoils_cage',
         'facing': 90, 'treasure_level': 6, 'random_items': 3},
    ]
    doors = [
        {'id': 'door:esophagus', 'opening': 'open:pharynx_esophagus', 'kind': 'slide_up', 'leaves': 2,
         'surface': IRIS, 'speed': 160},
        {'id': 'door:nerve_w', 'opening': 'open:nerve_w_stomach', 'kind': 'slide_up', 'leaves': 2, 'surface': IRIS},
        {'id': 'door:nerve_e', 'opening': 'open:nerve_e_stomach', 'kind': 'slide_up', 'leaves': 2, 'surface': IRIS},
        {'id': 'door:pylorus', 'opening': 'open:stomach_pylorus', 'kind': 'slide_up', 'leaves': 2, 'surface': IRIS,
         'speed': 96},
        {'id': 'door:air_sac', 'opening': 'open:lung_air_sac', 'secret': True, 'surface': CHITIN, 'tile': True},
        {'id': 'door:divert', 'opening': 'open:coil_divert', 'secret': True, 'surface': CHITIN, 'tile': True},
    ]
    plates = [{'id': 'plate:cardia', 'room': 'room:cardia', 'outline': rect(-96, 4730, 96, 4840)},
              {'id': 'plate:landing', 'room': 'room:stomach', 'outline': rect(-240, 5520, 240, 5760)},
              {'id': 'plate:spit_vent', 'room': 'room:hoard', 'outline': rect(-1728, 8256, -1472, 8448)}]
    # The way out of each acid pool ends on a plate (evt:acid_off).
    exits = [('sw_out', 'room:stomach', rect(-576, 6036, -448, 6098)),
             ('nw_out', 'room:stomach', rect(-576, 7002, -448, 7064)),
             ('se_out', 'room:stomach', rect(448, 6036, 576, 6098)),
             ('ne_out', 'room:stomach', rect(448, 7002, 576, 7064)),
             ('gland_s', 'room:gland', rect(1936, 2096, 2064, 2158)),
             ('gland_n', 'room:gland', rect(2960, 3986, 3088, 4048))]
    plates += [{'id': f'plate:{k}', 'room': rm, 'outline': o} for k, rm, o in exits]
    return {'format': 0, 'start': {'room': 'room:lips', 'offset': [0, -150], 'facing': 'n'},
            'doors': doors, 'lights': lights, 'monsters': monsters, 'spawns': spawns, 'chests': chests,
            'decorations': decorations, 'plates': plates,
            'exits': [{'id': 'exit:door', 'room': 'room:lips', 'wall': 'south', 'size': [256, 256],
                       'surface': surf('hh_jawdoor', 256, 256, fit=True), 'to': 'exit:kreegfall'}]}, casks


def wiring(casks):
    dead = lambda g: {'kills': {'group': g}}  # noqa: E731
    alive = lambda g: {'not': {'kills': {'group': g}}}  # noqa: E731
    ev = [
        {'id': 'evt:arrive', 'preset': 'text', 'trigger': 'load', 'once': True,
         'text': 'The Gullet. It breathes. Every breath smells of acid.'},
        {'id': 'evt:exit', 'preset': 'exit', 'source': 'exit:door', 'title': 'Kreegfall'},
        {'id': 'evt:breath', 'preset': 'script', 'trigger': 'timer', 'every': 20, 'condition': alive(60),
         'effects': [{'shake': {'strength': 0.15, 'seconds': 1.5}}]},
        {'id': 'evt:esophagus', 'preset': 'door', 'source': 'door:esophagus', 'title': 'Iris'},
        {'id': 'evt:cardia_rim', 'preset': 'script', 'trigger': 'step', 'source': 'plate:cardia',
         'effects': [{'text': 'The floor ripples and opens. The Gullet wants to swallow.'}]},
        {'id': 'evt:enter_stomach', 'preset': 'script', 'trigger': 'step', 'source': 'plate:landing', 'once': True,
         'effects': [{'set': {'var': {'map_var': 'in_stomach'}, 'value': 1}},
                     {'text': 'Across the bile, the Gullet Maw gapes in the far wall. Four nerves pulse into it.'}]},
        {'id': 'evt:nerve_w', 'preset': 'door', 'source': 'door:nerve_w', 'title': 'Sphincter',
         'condition': dead(61), 'action': 'open',
         'locked_text': 'The sphincter is clenched. The ganglion in the West Nerve Node keeps it shut.'},
        {'id': 'evt:nerve_e', 'preset': 'door', 'source': 'door:nerve_e', 'title': 'Sphincter',
         'condition': dead(63), 'action': 'open',
         'locked_text': 'The sphincter is clenched. The ganglion in the East Nerve Node keeps it shut.'},
        {'id': 'evt:pylorus', 'preset': 'door', 'source': 'door:pylorus', 'title': 'Pylorus', 'condition': dead(60),
         'action': 'open', 'locked_text': 'The Pylorus is clenched shut.'},
        {'id': 'evt:air_sac', 'preset': 'door', 'source': 'door:air_sac', 'title': 'Soft flesh'},
        {'id': 'evt:divert', 'preset': 'door', 'source': 'door:divert', 'title': 'Soft flesh'},
        {'id': 'evt:maw_dead', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'once': True,
         'condition': dead(60), 'opens': ['door:pylorus'],
         'effects': [{'shake': {'strength': 1.0, 'seconds': 2}}, {'lights_off': 'light:maw'},
                     {'set': {'var': {'map_var': 'in_stomach'}, 'value': 0}}],   # lane VO: the Lantern speaks
         'notes': 'Cut out the Gullet completes by itself on its death (lane W/K10 kill hook).'},
        {'id': 'evt:shield_gone', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'once': True,
         'condition': {'all': [dead(61), dead(62), dead(63), dead(64), alive(60)]},
         'effects': [{'text': "The Maw's shield is gone. It is only meat now."}]},
        {'id': 'evt:spit_vent', 'preset': 'script', 'trigger': 'step', 'source': 'plate:spit_vent',
         'condition': dead(60),
         'effects': [{'text': 'The Gullet heaves and spits you out.'},
                     {'teleport': {'to': [0, 200, 0], 'direction': 270}}]},
        # The Gland's acid pool and the Stomach's bile burn: 10 Body damage every 2 s while the party's feet are on
        # their floor (pools.py; the step events only say the line at once).
        {'id': 'evt:acid_on', 'preset': 'script', 'trigger': 'step', 'source': 'level:gland_pool',
         'sources': [f'level:bile_{k}' for k in POOLS],
         'effects': [{'set': {'var': {'map_var': 'on_acid'}, 'value': 1}}, {'text': 'The bile burns!'}]},
        {'id': 'evt:acid_off', 'preset': 'script', 'trigger': 'step', 'source': 'plate:sw_out',
         'sources': ['plate:nw_out', 'plate:se_out', 'plate:ne_out', 'plate:gland_s', 'plate:gland_n',
                     'platform:bridge_w', 'platform:bridge_e'],
         'effects': [{'set': {'var': {'map_var': 'on_acid'}, 'value': 0}}]},
        {'id': 'evt:acid', 'preset': 'script', 'trigger': 'timer', 'every': 2,
         'effects': [pools.guard(rooms()['rooms'], ['level:gland_pool'] + [f'level:bile_{k}' for k in POOLS], 'on_acid',
                                 'The bile burns!'),
                     {'damage': {'amount': 10, 'kind': 'body'}}]},
        {'id': 'evt:black_pool', 'preset': 'script', 'source': 'deco:black_pool',
         'effects': [{'lua': f"Hesper.drinkFont('black_pool', {cog('deco:black_pool')}, 1, 66)"}],
         'notes': 'Lane K10 hook: Hive Sight for 2 hours and a brood wave of 6-8, once a day.'},
    ]
    gang = [('w', 'node_w', NODE_W), ('nw', 'liver_node', (-2640, 8288)), ('e', 'node_e', NODE_E),
            ('ne', 'gall_node', (2640, 8288))]
    for k, (key, _, _) in enumerate(gang):
        g = 61 + k
        ev.append({'id': f'evt:retch_{k + 1}', 'preset': 'script', 'trigger': 'timer', 'every': 15,
                   'condition': {'all': [{'map_var': 'in_stomach'}, alive(g), alive(60)]},
                   'effects': [{'summon': {'slot': 2, 'at': [-300 + 200 * k, 7300, -1152], 'count': 1,
                                           'group': 65}}],
                   'notes': 'A living ganglion makes the Maw retch up an Acid Crawler every 15 s.'})
        effects = [{'shake': {'strength': 0.8, 'seconds': 1.2}}, {'lights_off': f'light:ganglion_{key}'},
                   {'text': 'The Gullet convulses and swallows.'}]
        ev.append({'id': f'evt:ganglion_{k + 1}_dead', 'preset': 'script', 'trigger': 'timer', 'every': 2,
                   'once': True, 'condition': dead(g), 'effects': effects,
                   **({'opens': [f'door:nerve_{key}']} if key in ('w', 'e') else {})})
    for c in ('lung', 'air_sac', 'gland', 'liver', 'gall', 'divert', 'hoard', 'hoard_cage'):
        ev.append({'id': f'evt:chest_{c}', 'preset': 'chest', 'source': f'chest:{c}', 'title': 'Chest'})
    for key, _, _, stat in casks:
        ev.append({'id': f'evt:cask_{key}', 'preset': 'script', 'source': f'deco:cask_{key}',
                   'effects': [{'lua': f"Hesper.drinkCask('{stat}', {cog('deco:cask_' + key)})"}],
                   'notes': 'Lane K10 owns the cask hook (+4 to the drinker, once).'})
    return {'format': 0, 'variables': ['in_stomach', 'on_acid'], 'events': ev}


if __name__ == '__main__':
    objs, casks = objects()
    dump(os.path.join(HERE, 'rooms.yml'), rooms())
    dump(os.path.join(HERE, 'objects.yml'), objs)
    dump(os.path.join(HERE, 'wiring.yml'), wiring(casks))
    print('wrote rooms.yml objects.yml wiring.yml')
