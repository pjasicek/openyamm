"""The Hall of Sins' wings (rooms 29-69 of maps/d05/PLAN.md, lane K3's plan.py): built by lane KD round slice 1's core.

DECISIONS H-46 (the core stays), H-55 (the Pyre Gate and the Pyre Bridge; its parapet from the jump test), H-56 (the
Sin-Harvester's four cradles), H-58 (the floor area kept). The look is maps/kit.py's MM6 Hive pattern: chitin plates
and waisted piers, calm flesh only in framed panels, basalt at the foot, bone ribs over raised vaults; the paintings of
concept/kreegfall_art/hall_a (h01 gallery ring, h02 pyre chapel, h03 catacombs) and hall_b (h04 brood cloister,
h05 sanctum, h06 archive).

gen.py calls rooms(), openings(), themes() and form() for rooms.yml, objects() for objects.yml and wiring() for
wiring.yml. Ids of new things sort after the core's (`deco:w_*`, `monster:w_*`, `chest:w_*`), as the walking tests
name the core's things by their BLV numbers.
"""
import math

import pools
from common import q, rect, ngon, surf
from kit import (CHITIN, GIRDER, CALM, FLESH, SKIN, BONE, HORN, BASALT, DRESSED, FLOOR, OBSIDIAN, CRUST, GRATE,
                 FLESH_FLOOR, IRIS, ICHOR, TAR, door_spans, hive_bays, rib_vault, dome_ribs, ngon_piers,
                 ngon_side_index, horn, arch)

JAW = surf('hh_jawdoor', 256, 256, fit=True)
SKY = {'texture': 'hh_chitpan', 'size': [256, 256], 'sky': True}

SANCTUM_C = (0, 7829)
SANCTUM = ngon(SANCTUM_C, 1024, 12)
DAIS_C = (0, 8400)
CRADLES = [(560, 8300), (-560, 8300), (-560, 7360), (560, 7360)]
HARVEST_WALK = [[1021, 7616], [3584, 7616], [3584, 6880], [4096, 6880], [4096, 8000], [1021, 8000]]
POOL_C = (-4944, 4640)

# The Pyre Bridge over the altar (H-55): its top level with the choir landings (384), its underside 168 over the altar
# floor (the party is 160 tall, so it walks under to the apse), parapets on both edges, PARAPET high.
# The jump test (jump_test.yml) climbed onto a 160 parapet from a jamb corner; 224 holds. Keep solid props off the
# bridge: from a fire bowl on it the party jumped the parapet onto the Ward cage.
BRIDGE = (4560, 4816)
PARAPET = 224

# The four pyre chapels: key, room, keeper group, pyre point, the dais' top, the keeper's descriptor and his guards.
PYRES = [
    ('wrath', 'wrath', 51, (-3856, 1392), 64, 'HH Pyre-Gog C', 'Keeper of Wrath', 'HH Pyre-Gog B', 2),
    ('pride', 'pride', 52, (4736, 1136), 64, 'HH Kreegan C', 'Keeper of Pride', 'HH Kreegan A', 2),
    ('hunger', 'hunger', 53, (-4000, 4640), 64, 'HH Gloamer C', 'Keeper of Hunger', 'HH Gloamer A', 4),
    ('greed', 'greed', 54, (7312, 5216), 64, 'HH Brood D', 'Keeper of Greed', 'HH Brood C', 2),
]
# Lane DT (the user, 2026-11-28: "I would reduce it to just 2, 4 are like way too much and a chore"; DECISIONS H-112):
# only the two pyres of the south wings, Wrath and Pride, open the Pyre Gate. Hunger (the catacombs) and Greed (the
# cloister) stay as optional chapels with their keepers, guards and coffers; their pyres burn from the start (no
# click, no map variable), and the Sanctum's side doors still lead into both wings after the Sin-Harvester.
GATE_PYRES = ('wrath', 'pride')
HARVESTER = 80
BONE_PIT_GROUP = 55
TAR_LINE = 'The tar drags at you and burns!'
COURT_MOTHER = 60
COURT_EGGS = [(3970, 4650), (4220, 4880), (5000, 4650), (5250, 4880), (3970, 5900), (5250, 5900)]
NURSERY_EGGS = [(4300, 3000), (4920, 3000)]


def room(key, name, outline, floor, ceiling, theme, **details):
    return {'id': 'room:' + key, 'name': name, 'outline': outline, 'floor': floor, 'ceiling': ceiling,
            'theme': 'theme:' + theme, **details}


def op(a, b, width, height=288, suffix='', **details):
    return {'id': f'open:{a}_{b}{suffix}', 'from': 'room:' + a, 'to': 'room:' + b, 'width': width,
            'height': height, **details}


def dais(r, rect0, rect1, surface=CHITIN, top=OBSIDIAN):
    """A two-step dais (h02): 32 and 64 over the floor."""
    r.setdefault('platforms', []).extend([
        {'outline': rect(*rect0), 'rise': 32, 'surface': surface, 'top_surface': top},
        {'outline': rect(*rect1), 'base': 32, 'rise': 32, 'surface': surface, 'top_surface': top}])


def cold_pyre(r, key, at, foot, across='x'):
    """The cold pyre (K6's hh_pyre_cold does not exist yet, TODO(K6)): a basalt bowl flaring from its foot with two
    horn tusks either side (painting h02); the lit fire bowl appears on its top when the keeper is dead."""
    x, y = at
    r.setdefault('platforms', []).extend([
        {'id': f'platform:pyre_{key}', 'at': [x, y], 'size': [112, 112], 'top_size': [192, 192], 'base': foot,
         'rise': 96, 'surface': DRESSED, 'top_surface': CRUST, 'notes': 'The cold pyre: clicked to light it.'},
        *horn([x - 150, y] if across == 'x' else [x, y - 150], height=360, base=64, foot=foot),
        *horn([x + 150, y] if across == 'x' else [x, y + 150], height=360, base=64, foot=foot)])


def pedestal(r, at, rise=96):
    r.setdefault('platforms', []).append({'at': list(at), 'size': [160, 160], 'top_size': [128, 128], 'rise': rise,
                                         'surface': CHITIN, 'top_surface': OBSIDIAN, 'end_surface': CHITIN})


def rooms():
    rs = [
        room('south_loft', 'South Loft', rect(-1008, -480, 1008, -32), 768, 1104, 'gallery',
             parapets=[{'path': [[-264, -48], [264, -48]], 'height': 52, 'thickness': 16, 'surface': BONE}],
             notes='Gallery Ring, upper: over the procession, a balcony into the nave.'),
        room('amb_w', 'West Ambulatory', rect(-3008, -1376, -1056, -1056), 0, 448, 'gallery'),
        room('penitents', 'Hall of Penitents', rect(-4480, -1984, -3040, 256), 0, 640, 'penance'),
        room('cell', 'Penitent Cell', rect(-4896, -1408, -4512, -1024), 0, 288, 'cell'),
        room('cell2', 'Penitent Cell', rect(-4896, -1920, -4512, -1536), 0, 288, 'cell'),
        room('flagellants', "Flagellants' Store", rect(-4896, -512, -4512, -64), 0, 288, 'cell', notes='Secret.'),
        room('wrath', 'Chapel of Wrath', rect(-4432, 288, -3280, 1568), 0, 768, 'chapel', ambient=20,
             notes='Pyre chapel 1 (painting h02).'),
        room('scorched', 'Scorched Stair', rect(-3248, 746, -1856, 1130), 0, 768, 'wstair',
             slope={'to': 384, 'toward': 'e', 'steps': 12}),
        room('outer_w', 'West Outer Gallery', rect(-1824, 448, -1440, 4480), 384, 768, 'gallery'),
        room('outer_e', 'East Outer Gallery', rect(1440, 448, 1824, 4480), 384, 768, 'gallery'),
        room('amb_e', 'East Ambulatory', rect(1056, -1376, 3008, -1056), 0, 448, 'gallery'),
        room('bell', 'Bell Stair', rect(3040, -1440, 4064, -992), 0, 768, 'wstair',
             slope={'to': 384, 'toward': 'e', 'steps': 12}),
        room('trophy', 'Trophy Hall', rect(4096, -1792, 5376, 0), 384, 1024, 'trophy'),
        room('trophy_vault', 'Trophy Vault', rect(5408, -1344, 6048, -832), 384, 704, 'cell', notes='Secret.'),
        room('pride', 'Chapel of Pride', rect(4160, 32, 5312, 1312), 384, 1152, 'chapel', ambient=20,
             notes='Pyre chapel 2 (painting h02).'),
        room('pride_gallery', 'Gallery of Pride', rect(1856, 522, 4128, 842), 384, 704, 'gallery'),
        room('charnel', 'Charnel Stair', rect(-1824, 4512, -1440, 6176), 384, 768, 'wstair',
             slope={'to': -768, 'toward': 'n', 'steps': 32}, ceiling_slope={'to': 0, 'toward': 'n'}, bands=[]),
        room('cat_n', 'North Catacomb', rect(-6016, 6208, -1440, 6656), -768, -256, 'catacomb'),
        room('cat_w', 'West Catacomb', rect(-6016, 2624, -5568, 6176), -768, -256, 'catacomb'),
        room('cat_s', 'South Catacomb', rect(-5536, 2624, -2016, 3072), -768, -256, 'catacomb'),
        room('cat_e', 'East Catacomb', rect(-2464, 3104, -2016, 6176), -768, -256, 'catacomb'),
        room('hunger', 'Chapel of Hunger', rect(-4320, 3104, -3680, 6176), -768, 0, 'chapel',
             notes='Pyre chapel 3: the crypt chapel through the catacombs.'),
        room('black_pool', 'Pool Crossing', rect(-5536, 4192, -4352, 5088), -768, 0, 'crossing', ambient=20,
             # Lane FN (the user's HS_2): the pool was 64 deep inside a 40 kerb; monsters stepped over the kerb,
             # fell in and never climbed the 104 back out. Now 16 deep inside a 24 kerb: in and out are steps a
             # monster takes (the planner's 40, the movement's 50). The party drinks at the rim prop.
             levels=[{'id': 'level:pool', 'outline': ngon(POOL_C, 288, 12), 'floor': -784, 'surface': TAR,
                      'edge': CHITIN}],
             parapets=[{'path': [list(p) for p in ngon(POOL_C, 312, 12)] + [list(ngon(POOL_C, 312, 12)[0])],
                        'height': 24, 'thickness': 32, 'surface': CHITIN}],
             notes='Painting h03: the Black Ichor Pool under a square vault, burial niches round it.'),
        room('bone_pit', 'Bone Pit', rect(-3168, 3936, -2496, 5344), -1152, -320, 'pit',
             levels=[{'id': 'level:ledge', 'outline': rect(-2752, 3936, -2496, 5344), 'floor': -768,
                      'edge': DRESSED, 'surface': FLOOR}],
             flights=[{'from': [-3136, 4040], 'to': [-2752, 4040], 'to_height': -768, 'width': 160,
                       'sides': {'height': 32, 'thickness': 16, 'surface': BONE}}],
             platforms=[{'id': 'platform:mound', 'outline': rect(-3040, 4900, -2848, 5216), 'rise': 96,
                         'surface': BONE, 'top_surface': BONE}],
             notes='A tar pit full of bones under the ledge.'),
        room('first_eaten', 'Crypt of the First Eaten', rect(-3072, 6688, -2432, 7264), -768, -384, 'crypt',
             notes='Secret.'),
        room('ash_crypt', 'Crypt of Ash', rect(-5120, 1984, -4480, 2592), -768, -384, 'crypt'),
        room('cloister_stair', 'Cloister Stair', rect(1856, 3968, 3008, 4352), 0, 768, 'wstair',
             slope={'to': 384, 'toward': 'w', 'steps': 12}),
        room('walk_w', 'West Walk', rect(3040, 3712, 3552, 6848), 0, 512, 'cloister'),
        room('walk_s', 'South Walk', rect(3584, 3712, 5632, 4224), 0, 512, 'cloister'),
        room('walk_e', 'East Walk', rect(5664, 3712, 6176, 6848), 0, 512, 'cloister'),
        room('walk_n', 'North Walk', rect(3584, 6336, 5632, 6848), 0, 512, 'cloister'),
        room('court', 'Brood Court', rect(3584, 4256, 5632, 6304), 0, 1024, 'court',
             levels=[{'id': f'level:bed_{k}', 'outline': rect(x0, y0, x0 + 512, y0 + 512), 'floor': 32,
                      'surface': FLESH_FLOOR, 'edge': CHITIN}
                     for k, (x0, y0) in enumerate([(3840, 4512), (4864, 4512), (3840, 5536), (4864, 5536)])],
             notes='Painting h04: open to the red sky; four egg beds round the fount.'),
        room('nursery', 'Brood Nursery', rect(4096, 2880, 5120, 3680), 0, 448, 'nest'),
        room('greed', 'Chapel of Greed', rect(6208, 4640, 7488, 5792), 0, 768, 'chapel', ambient=20,
             notes='Pyre chapel 4, turned east.'),
        room('way', 'Way of the Eaten', rect(-256, 6008, 256, 6264), 192, 576, 'wstair',
             slope={'to': 0, 'toward': 'n', 'steps': 6}),
        room('antechamber', 'Harvest Antechamber', rect(-768, 6296, 768, 6808), 0, 640, 'sanctum'),
        room('sanctum', 'The Sanctum', SANCTUM, 0, 896, 'sanctum',
             ceiling_levels=[{'ceiling': 1408, 'top_scale': 0.3}],
             notes='Painting h05: the rib dome and the harvest dais.'),
        room('archive', 'Archive of the Eaten', rect(-352, 8850, 2208, 9490), 0, 704, 'archive',
             # Lane FN: the channels 32 deep (were 64, a riser no monster climbs out of).
             levels=[{'id': 'level:channel_s', 'outline': rect(240, 8916, 2184, 8996), 'floor': -32,
                      'surface': ICHOR, 'edge': CHITIN},
                     {'id': 'level:channel_n', 'outline': rect(-328, 9344, 2184, 9424), 'floor': -32,
                      'surface': ICHOR, 'edge': CHITIN}],
             notes='Painting h06: cradle racks over ichor channels, the lectern at the east end.'),
        room('west_door', "Harvesters' West Door", rect(-1984, 7616, -1021, 8000), 0, 448, 'sanctum'),
        room('bone_stair', 'Bone Stair', rect(-1984, 6688, -1472, 7584), 0, 384, 'wstair',
             slope={'to': -768, 'toward': 's', 'steps': 24}, ceiling_slope={'to': -256, 'toward': 's'}, bands=[]),
        room('harvest_walk', "Harvesters' Walk", HARVEST_WALK, 0, 448, 'sanctum'),
    ]
    by = {r['id']: r for r in rs}

    # The pyre chapels (h02): a two-step dais at the far end with the cold pyre between horn tusks, two guardian
    # pedestals before it.
    dais(by['room:wrath'], (-4176, 1184, -3536, 1536), (-4112, 1248, -3600, 1536))
    cold_pyre(by['room:wrath'], 'wrath', (-3856, 1392), 64)
    for p in ((-4176, 1040), (-3536, 1040)):
        pedestal(by['room:wrath'], p)
    dais(by['room:pride'], (4416, 928, 5056, 1280), (4480, 992, 4992, 1280))
    cold_pyre(by['room:pride'], 'pride', (4736, 1136), 64)
    for p in ((4416, 784), (5056, 784)):
        pedestal(by['room:pride'], p)
    dais(by['room:greed'], (7104, 4896, 7456, 5536), (7168, 4960, 7456, 5472))
    cold_pyre(by['room:greed'], 'greed', (7312, 5216), 64, across='y')
    for p in ((6960, 4896), (6960, 5536)):
        pedestal(by['room:greed'], p)
    hunger = by['room:hunger']
    hunger.setdefault('platforms', []).extend([
        {'outline': ngon((-4000, 4640), 192, 8), 'rise': 32, 'surface': CHITIN, 'top_surface': OBSIDIAN},
        {'outline': ngon((-4000, 4640), 144, 8), 'base': 32, 'rise': 32, 'surface': CHITIN,
         'top_surface': OBSIDIAN}])
    hunger['platforms'].extend([
        {'id': 'platform:pyre_hunger', 'at': [-4000, 4640], 'size': [112, 112], 'top_size': [192, 192], 'base': 64,
         'rise': 96, 'surface': DRESSED, 'top_surface': CRUST, 'notes': 'The cold pyre: clicked to light it.'},
        *horn([-4240, 4640], height=300, base=56, foot=0), *horn([-3760, 4640], height=300, base=56, foot=0)])
    # The Black Ichor Pool's horn tusks (h03).
    for a in (45, 135, 225, 315):
        x = q(POOL_C[0] + 360 * math.cos(math.radians(a)))
        y = q(POOL_C[1] + 360 * math.sin(math.radians(a)))
        by['room:black_pool'].setdefault('platforms', []).extend(horn([x, y], height=260, base=56))
    # The Sanctum's harvest dais (h05): a glowing ring of crust round a two-step octagon.
    by['room:sanctum']['platforms'] = [
        {'outline': ngon(DAIS_C, 416, 8), 'rise': 8, 'surface': CHITIN, 'top_surface': CRUST},
        {'outline': ngon(DAIS_C, 320, 8), 'base': 8, 'rise': 32, 'surface': CHITIN, 'top_surface': OBSIDIAN},
        {'outline': ngon(DAIS_C, 256, 8), 'base': 40, 'rise': 24, 'surface': CHITIN, 'top_surface': OBSIDIAN}]
    for a in range(0, 360, 90):
        x = q(DAIS_C[0] + 360 * math.cos(math.radians(a + 45)))
        y = q(DAIS_C[1] + 360 * math.sin(math.radians(a + 45)))
        by['room:sanctum']['platforms'].extend(horn([x, y], height=200, base=40, foot=8))
    # The Archive's lectern plinth at the east end.
    by['room:archive']['platforms'] = [
        {'id': 'platform:plinth', 'outline': rect(1920, 9074, 2176, 9266), 'rise': 64, 'surface': CHITIN,
         'top_surface': OBSIDIAN}]
    # The court's central fount kerb.
    by['room:court']['platforms'] = [
        {'outline': ngon((4608, 5280), 176, 8), 'rise': 24, 'surface': CHITIN, 'top_surface': CRUST}]
    return rs


def openings():
    a = arch
    ops = [
        op('south_loft', 'west_south_2', 208), op('south_loft', 'east_south_2', 208),
        op('south_loft', 'nave', 512, 288, notes='The balcony into the nave, 768 over its floor.'),
        op('west_landing', 'altar', BRIDGE[1] - BRIDGE[0], 288, along=(sum(BRIDGE) / 2 - 4512) / 320,
           notes='The Pyre Bridge doorway.'),
        op('altar', 'east_landing', BRIDGE[1] - BRIDGE[0], 288, along=(sum(BRIDGE) / 2 - 4512) / 320,
           notes='The Pyre Bridge doorway.'),
        op('reliquary', 'way', 224, 288),
        a(op('narthex', 'amb_w', 256)), a(op('amb_w', 'penitents', 256)),
        op('penitents', 'cell', 192, 224), op('penitents', 'cell2', 192, 224),
        op('penitents', 'flagellants', 192, 224),
        a(op('penitents', 'wrath', 320)), op('wrath', 'scorched', 256), op('scorched', 'outer_w', 256),
        a(op('outer_w', 'west_passage', 256, 256), 48), a(op('outer_e', 'east_passage', 256, 256), 48),
        a(op('narthex', 'amb_e', 256)), op('amb_e', 'bell', 256), op('bell', 'trophy', 256),
        op('trophy', 'trophy_vault', 192, 224), a(op('trophy', 'pride', 320)),
        a(op('outer_e', 'pride_gallery', 256, 256), 48), a(op('pride_gallery', 'pride', 256, 256), 48),
        op('outer_w', 'charnel', 320), op('charnel', 'cat_n', 320),
        a(op('cat_w', 'cat_n', 320)), a(op('cat_w', 'cat_s', 320)), a(op('cat_s', 'cat_e', 320)),
        a(op('cat_e', 'cat_n', 320)), a(op('cat_n', 'hunger', 320)), a(op('cat_s', 'hunger', 320)),
        a(op('cat_w', 'black_pool', 320)), a(op('black_pool', 'hunger', 320)),
        op('cat_e', 'bone_pit', 256), op('cat_n', 'first_eaten', 192, 224), a(op('cat_s', 'ash_crypt', 224, 224)),
        op('outer_e', 'cloister_stair', 256), op('cloister_stair', 'walk_w', 256),
        a(op('walk_w', 'walk_s', 448, 288)), a(op('walk_e', 'walk_s', 448, 288)),
        a(op('walk_w', 'walk_n', 448, 288)), a(op('walk_e', 'walk_n', 448, 288)),
        a(op('walk_s', 'nursery', 256, 256)), a(op('walk_e', 'greed', 320, 288)),
        op('way', 'antechamber', 384, 288), a(op('antechamber', 'sanctum', 384, 384)),
        op('sanctum', 'archive', 320, 320), op('sanctum', 'west_door', 256, 288),
        op('west_door', 'bone_stair', 320, 288), op('bone_stair', 'cat_n', 320, 320),
        op('sanctum', 'harvest_walk', 256, 288), a(op('harvest_walk', 'walk_n', 384, 288)),
    ]
    # The cloister's arcades (h04): three arched openings in each walk's court wall.
    for walk in ('walk_w', 'walk_s', 'walk_e', 'walk_n'):
        for k, t in enumerate((0.25, 0.5, 0.75)):
            ops.append({'id': f'open:{walk}_court_{k + 1}', 'from': f'room:{walk}', 'to': 'room:court',
                        'width': 384, 'height': 320, 'shape': 'arch', 'apex': 432, 'along': t})
    return ops


def themes():
    def t(key, wall, floor, ceiling, bands=None, door=IRIS, reveal=GIRDER):
        out = {'id': 'theme:' + key, 'wall': wall, 'floor': floor, 'ceiling': ceiling, 'reveal': reveal,
               'door': door}
        if bands:
            out['bands'] = [{'height': h, 'surface': s} for h, s in bands]
        return out
    return [
        t('gallery', CHITIN, OBSIDIAN, CALM, [(128, DRESSED)]),
        t('wstair', CHITIN, OBSIDIAN, CHITIN, [(96, DRESSED)]),
        t('penance', DRESSED, OBSIDIAN, CHITIN, [(128, BASALT)]),
        t('cell', DRESSED, OBSIDIAN, CHITIN, [(96, BASALT)]),
        t('chapel', CHITIN, FLOOR, CHITIN, [(176, DRESSED)], door=JAW),
        t('trophy', CHITIN, FLOOR, SKIN, [(176, DRESSED)]),
        t('catacomb', CHITIN, FLOOR, CALM, [(176, DRESSED)], reveal=BONE),
        t('crossing', CHITIN, FLOOR, CALM, [(176, DRESSED)], reveal=BONE),
        t('crypt', DRESSED, FLOOR, CHITIN, [(96, BASALT)], reveal=BONE),
        t('pit', CHITIN, TAR, CALM, [(320, DRESSED)], reveal=BONE),
        t('cloister', CHITIN, FLOOR, CALM, [(176, DRESSED)], reveal=BONE),
        t('court', CHITIN, FLOOR, SKY, [(128, BASALT), (512, DRESSED), (560, GIRDER), (800, CALM)]),
        t('nest', SKIN, FLESH_FLOOR, CALM, [(96, DRESSED)]),
        t('sanctum', CHITIN, FLOOR, FLESH, [(176, DRESSED)]),
        t('archive', CHITIN, FLOOR, CALM, [(176, DRESSED)]),
    ]


def cross_ribs(r, axis, every, width=56, depth=40, drop=48):
    """Bone ribs straight across a corridor under its flat ceiling, every `every` units along `axis` (the corridor's
    long direction), springing from the piers' line."""
    xs = [p[0] for p in r['outline']]
    ys = [p[1] for p in r['outline']]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    lo, hi = (y0, y1) if axis == 'y' else (x0, x1)
    n = max(1, round((hi - lo) / every))
    step = (hi - lo) / n
    bottom = r['ceiling'] - depth - drop
    beams = r.setdefault('beams', [])
    for k in range(n):
        t = q(lo + step * (k + 0.5))
        path = [[x0 + 2, t], [x1 - 2, t]] if axis == 'y' else [[t, y0 + 2], [t, y1 - 2]]
        beams.append({'path': path, 'width': width, 'depth': depth, 'bottom': bottom, 'surface': BONE})


def form(rs, ops):
    """The Hive pattern on every wing room; the rib vaults, the Sanctum's dome."""
    by = {r['id']: r for r in rs}
    spans = door_spans(rs, ops)

    band_of = {t['id']: t['bands'][0]['height'] for t in themes() if t.get('bands')}

    def bays(key, **kw):
        r = by['room:' + key]
        if 'slope' not in r:
            kw['band'] = band_of.get(r['theme'], 0)
        # Lane KD2: the piers' lower blocks in dressed basalt (chitin under about 45 % of a room's walls).
        kw.setdefault('pier_base', DRESSED)
        return hive_bays(r, spans, **kw)

    # The Gallery Ring and the ambulatories: piers and flesh bays, bone cross ribs under a flat ceiling (corridors
    # keep the BLV under the game's 7000 map outlines: rib vaults stay in the halls).
    for key in ('south_loft', 'amb_w', 'amb_e', 'outer_w', 'outer_e', 'pride_gallery'):
        bays(key, bay=512, frieze=48, panel=CALM)
    for key, axis in (('outer_w', 'y'), ('outer_e', 'y'), ('amb_w', 'x'), ('amb_e', 'x'), ('south_loft', 'x'),
                      ('pride_gallery', 'x')):
        cross_ribs(by['room:' + key], axis, 768)
    # Penance: dressed basalt walls, raw basalt at the foot; chitin piers and flesh strips; a high ribbed middle.
    bays('penitents', bay=448, frieze=64, panel=FLESH, pier=(112, 48))
    rib_vault(by['room:penitents'], 256, [-1464, -864, -264], axis='y', gap=288, scale=0.35, width=64,
              spring=96, edge=CALM)
    for key in ('cell', 'cell2', 'flagellants', 'trophy_vault'):
        bays(key, bay=160, frieze=32, piers=False, panel=SKIN, panel_inset=12, split=True, pier=(16, 40),
             panel_top=by['room:' + key]['ceiling'] - by['room:' + key]['floor'] - 64)
    # The chapels (h02): chitin piers framing flesh membrane, bone ribs over a raised vault.
    for key, axis, ribs in (('wrath', 'y', [608, 928, 1248]), ('pride', 'y', [352, 672, 992]),
                            ('greed', 'x', [6528, 6848, 7168])):
        bays(key, bay=384, frieze=64, panel=FLESH, pier=(112, 48), panel_inset=16)
        rib_vault(by['room:' + key], 256, ribs, axis=axis, gap=160, scale=0.3, width=64, spring=128, edge=CALM)
    hunger = by['room:hunger']
    bays('hunger', bay=384, frieze=64, panel=FLESH, pier=(96, 40))
    rib_vault(hunger, 256, list(range(3488, 6176, 768)), axis='y', gap=96, scale=0.35, width=56, spring=96,
              edge=CALM)
    # Trophy Hall: chitin and horn, the raised middle on bone ribs.
    bays('trophy', bay=384, frieze=64, panel=FLESH, pier=(112, 48))
    rib_vault(by['room:trophy'], 256, [-1408, -896, -384], axis='y', gap=256, scale=0.3, width=64,
              spring=128, edge=CALM)
    # The catacombs (h03): niche galleries, chitin piers, bone ribs under a calm flesh vault.
    for key, axis, ribs in (('cat_n', 'x', range(-5760, -1440, 512)), ('cat_w', 'y', range(2880, 6176, 512)),
                            ('cat_s', 'x', range(-5280, -2016, 512)), ('cat_e', 'y', range(3360, 6176, 512))):
        bays(key, bay=512, frieze=48, panel=SKIN, pier=(96, 40), panel_top=352)
        cross_ribs(by['room:' + key], axis, 1024)
    bays('black_pool', bay=296, frieze=64, panel=SKIN, pier=(96, 40))
    # Burial niches in three tiers (h03): bone shelves across each bay of the long walls.
    pool = by['room:black_pool']
    for k in (1, 2):
        x0, x1 = -5536 + 296 * k + 72, -5536 + 296 * (k + 1) - 72
        for y0, y1 in ((4193, 4249), (5031, 5087)):
            for z in (208, 432):
                pool['platforms'].append({'outline': rect(x0, y0, x1, y1), 'base': z, 'rise': 16,
                                          'surface': BONE, 'top_surface': BONE})
    rib_vault(by['room:black_pool'], 192, [-5296, -4944, -4592], axis='x', gap=128, scale=0.35, width=56,
              spring=96, edge=CALM)
    for key in ('first_eaten', 'ash_crypt'):
        bays(key, bay=160, frieze=32, piers=False, panel=SKIN, panel_inset=12, split=True, pier=(16, 40),
             panel_top=by['room:' + key]['ceiling'] - by['room:' + key]['floor'] - 64)
    bays('bone_pit', bay=352, frieze=64, piers=False, panel=CALM, pier=(16, 40), split=True)
    # The cloister walks (h04): arcades on the court, piers between them, a ribbed ceiling.
    for key, axis, ribs in (('walk_w', 'y', range(3904, 6848, 448)), ('walk_e', 'y', range(3904, 6848, 448)),
                            ('walk_s', 'x', range(3776, 5632, 448)), ('walk_n', 'x', range(3776, 5632, 448))):
        bays(key, bay=512, frieze=48, panel=CALM, pier=(96, 40), panel_inset=16, split=True)
        cross_ribs(by['room:' + key], 'y' if axis == 'y' else 'x', 896)
        by['room:' + key]['ambient'] = 13      # a little lighter than the halls (higher is darker)
    bays('court', bay=512, frieze=0, panel=FLESH, pier=(128, 56), panel_top=448, panels=False)
    bays('nursery', bay=256, frieze=48, piers=False, panel=FLESH)
    for key in ('scorched', 'bell', 'cloister_stair', 'charnel', 'bone_stair', 'way'):
        bays(key, bay=320, panel=CALM, panel_inset=8, pier=(48, 40), split=True)
        # Alternate calm membrane and skin between the chitin strips (no texture over 45 % of a stair's walls).
        k = 0
        for w in by['room:' + key].get('walls', []):
            for pnl in w['panels']:
                if pnl['surface'] == CALM:
                    pnl['surface'] = CALM if k % 2 == 0 else SKIN
                    k += 1
    # Plain flesh bays without their girder frames in the long corridors (the map-outline budget).
    for key in ('cat_n', 'cat_w', 'cat_s', 'cat_e', 'walk_w', 'walk_s', 'walk_e', 'walk_n', 'harvest_walk'):
        for w in by['room:' + key].get('walls', []):
            w['panels'] = [p for p in w['panels'] if not (p['surface'] == GIRDER and p.get('height') == 24)]
    # The Sanctum (h05): piers between the sides, flesh panels, bone ribs up the dome.
    sanctum = by['room:sanctum']
    door_sides = {ngon_side_index(12, a) for a in (0, 90, 180, 270)}
    ngon_piers(sanctum, SANCTUM_C, 1024, 12, pier=(120, 48), frieze=96, skip=door_sides)
    hive_bays(sanctum, spans, bay=530, piers=False, band=176, frieze=96, panel=FLESH)
    sanctum['beams'] = dome_ribs(SANCTUM_C, 1024, 12, 896, 1408, 0.3, spring=120, crown=False, width=72)
    bays('antechamber', bay=384, frieze=64, panel=CALM, pier=(112, 48))
    rib_vault(by['room:antechamber'], 192, [-384, 384], axis='x', gap=128, scale=0.35, width=56,
              spring=96, edge=CALM)
    bays('west_door', bay=320, frieze=48, panel=CALM)
    bays('harvest_walk', bay=512, frieze=48, panel=CALM)
    # The Archive (h06): cradle racks (grates between chitin piers) over the channels, a rib vault running east.
    bays('archive', bay=320, frieze=64, panel=BONE, pier=(96, 48), panel_top=480, panel_inset=12)
    rib_vault(by['room:archive'], 256, list(range(-32, 2208, 640)), axis='x', gap=128, scale=0.3, width=56,
              spring=128, edge=CALM)


def core_additions(by):
    """The core rooms' new parts: the Pyre Bridge across the altar (H-55) with its parapets."""
    # Lane KD2: the bridge's two landings end in an ichor seep on the wall facing the bridge (the basalt pilaster on
    # the bridge's line becomes a girder-framed glowing pane), so the bridge's view has a lit subject without a prop
    # the party could climb (H-55). Their lights are in objects().
    for key, wall in (('east_landing', 1), ('west_landing', 3)):
        for w in by['room:' + key]['walls']:
            if w['wall'] != wall:
                continue
            for pnl in w['panels']:
                if pnl['offset'] == 128 and pnl['length'] == 96 and pnl.get('bottom') == 0:
                    height = pnl['height']
                    pnl.update(bottom=32, height=height - 64, surface=ICHOR)
                    w['panels'] += [{'offset': 128, 'length': 96, 'bottom': 0, 'height': 32, 'surface': GIRDER},
                                    {'offset': 128, 'length': 96, 'bottom': height - 32, 'height': 32,
                                     'surface': GIRDER}]
                    break
    altar = by['room:altar']
    y0, y1 = BRIDGE
    altar.setdefault('platforms', []).extend([
        {'id': 'platform:bridge', 'outline': rect(-575, y0, 575, y1), 'base': 168, 'rise': 24, 'surface': BONE,
         'top_surface': FLOOR, 'bottom_surface': BONE, 'notes': 'The Pyre Bridge at the gallery level (384).'},
        {'id': 'platform:parapet_s', 'outline': rect(-575, y0, 575, y0 + 16), 'base': 192, 'rise': PARAPET,
         'surface': CHITIN, 'top_surface': GIRDER},
        {'id': 'platform:parapet_n', 'outline': rect(-575, y1 - 16, 575, y1), 'base': 192, 'rise': PARAPET,
         'surface': CHITIN, 'top_surface': GIRDER}])
    # Lane KD2: the chitin parapets left the bridge's view black; the runnels below light them (horn read as drapes,
    # pale bone lit the altar's views too much).
    # Ichor runnels along the parapets' feet: glowing liquid strips drawn on the bridge (not solid, so walking and the
    # H-55 jumps are unchanged), the bridge's own light (objects(): light:runnel_*).
    altar['platforms'].extend([
        {'id': f'platform:runnel_{k}', 'outline': rect(-559, a, 559, b), 'base': 192, 'rise': 6, 'solid': False,
         'surface': CHITIN, 'top_surface': ICHOR} for k, (a, b) in (('s', (y0 + 16, y0 + 40)),
                                                                   ('n', (y1 - 40, y1 - 16)))])


# Fire bowls of the wings (hh_horn_fire_bowl): each lights its own pool. Lane BZ (2026-11-28): the ones that stood
# before doorways, stair heads or a chest, or narrowed the ambulatories and the Pride gallery, moved clear
# (tests/deco_clearance.py).
BOWLS = [
    ('loft_w', 'south_loft', [-900, -380]), ('loft_e', 'south_loft', [900, -380]),
    ('ambw_1', 'amb_w', [-2600, -1300]), ('ambw_2', 'amb_w', [-1664, -1146]),
    ('pen_1', 'penitents', [-3760, -1700]), ('pen_2', 'penitents', [-3760, -1000]),
    ('pen_3', 'penitents', [-3760, -300]), ('pen_4', 'penitents', [-4380, 130]),
    ('wrath_w', 'wrath', [-4132, 400]), ('wrath_e', 'wrath', [-3578, 400]),
    ('outw_1', 'outer_w', [-1546, 1192]), ('outw_2', 'outer_w', [-1740, 2500]), ('outw_3', 'outer_w', [-1740, 4100]),
    ('oute_1', 'outer_e', [1740, 1000]), ('oute_2', 'outer_e', [1740, 2500]), ('oute_3', 'outer_e', [1546, 3844]),
    ('ambe_1', 'amb_e', [1600, -1130]), ('ambe_2', 'amb_e', [2664, -1300]),
    ('trophy_1', 'trophy', [4300, -1600]), ('trophy_2', 'trophy', [5138, -1600]),
    ('trophy_3', 'trophy', [4300, -500]), ('trophy_4', 'trophy', [5170, -500]),
    ('pride_w', 'pride', [4448, 140]), ('pride_e', 'pride', [5022, 140]),
    ('prg_1', 'pride_gallery', [2528, 600]), ('prg_2', 'pride_gallery', [3600, 770]),
    ('catn_1', 'cat_n', [-5500, 6290]), ('catn_2', 'cat_n', [-4600, 6580]), ('catn_3', 'cat_n', [-3300, 6290]),
    ('catn_4', 'cat_n', [-2200, 6580]),
    ('catw_1', 'cat_w', [-5930, 3300]), ('catw_2', 'cat_w', [-5930, 5600]),
    ('cats_1', 'cat_s', [-5180, 2732]), ('cats_2', 'cat_s', [-2900, 2990]),
    ('cate_1', 'cat_e', [-2100, 3700]), ('cate_2', 'cat_e', [-2100, 5700]),
    ('hunger_w', 'hunger', [-4156, 5844]), ('hunger_e', 'hunger', [-3780, 5836]),
    ('pool_1', 'black_pool', [-5440, 4290]), ('pool_2', 'black_pool', [-4450, 4990]),
    ('pit', 'bone_pit', [-2560, 5240]), ('ash', 'ash_crypt', [-5020, 2080]),
    ('walkw', 'walk_w', [3120, 3800]), ('walke', 'walk_e', [6100, 6760]),
    ('walks', 'walk_s', [5560, 3790]), ('walkn', 'walk_n', [5560, 6770]),
    ('court_1', 'court', [4352, 5280]), ('court_2', 'court', [4864, 5280]),
    ('court_3', 'court', [4608, 4600]), ('court_4', 'court', [4608, 5960]),
    ('greed_s', 'greed', [6320, 4760]), ('greed_n', 'greed', [6320, 5670]),
    ('ante_w', 'antechamber', [-660, 6400]), ('ante_e', 'antechamber', [660, 6400]),
    ('dais_w', 'sanctum', [-470, 8640]), ('dais_e', 'sanctum', [470, 8640]),
    ('sanctum_sw', 'sanctum', [-300, 7000]), ('sanctum_se', 'sanctum', [300, 7000]),
    ('westdoor', 'west_door', [-1452, 7884]),
    ('hwalk_1', 'harvest_walk', [1500, 7700]), ('hwalk_2', 'harvest_walk', [3000, 7920]),
    ('hwalk_3', 'harvest_walk', [4020, 7200]),
    # Round 2: the chapels' dais corners, the bridge landings, the Bone Pit, the cloister walks.
    ('wrath_dw', 'wrath', [-4300, 1240]), ('wrath_de', 'wrath', [-3412, 1240]),
    ('pride_dw', 'pride', [4300, 984]), ('pride_de', 'pride', [5172, 984]),
    ('greed_ds', 'greed', [7160, 4760]), ('greed_dn', 'greed', [7160, 5672]),
    ('landing_w', 'west_landing', [-1016, 4790]), ('landing_e', 'east_landing', [980, 4774]),
    ('pit_2', 'bone_pit', [-2560, 4300]), ('walkw_2', 'walk_w', [3120, 6760]), ('walke_2', 'walk_e', [6100, 3800]),
    ('walks_2', 'walk_s', [4300, 3790]), ('walkn_2', 'walk_n', [4300, 6770]),
]

CASKS = [('cell', 'cell', [-4820, -1330], 'might'), ('flag', 'flagellants', [-4820, -140], 'speed'),
         ('vault', 'trophy_vault', [5960, -920], 'accuracy'), ('pride', 'pride', [5200, 1200], 'personality'),
         ('pit', 'bone_pit', [-2990, 5150], 'endurance'), ('first', 'first_eaten', [-2520, 7180], 'intellect'),
         ('court', 'court', [4608, 5500], 'luck'), ('archive', 'archive', [2100, 9040], 'accuracy')]

CHESTS = [('cell', 'cell', [-4820, -1100], 0, 'hh_hoard_gizzard', 5, 2, 0),
          ('flag', 'flagellants', [-4800, -430], 90, 'hh_hoard_gizzard', 6, 3, 3000),
          ('wrath', 'wrath', [-4350, 1480], 0, 'hh_war_coffer', 6, 3, 0),
          ('trophy', 'trophy', [5280, -1700], 180, 'hh_war_coffer', 6, 3, 0),
          ('vault', 'trophy_vault', [5960, -1260], 180, 'hh_hoard_gizzard', 6, 3, 4000),
          ('pride', 'pride', [4260, 1220], 0, 'hh_war_coffer', 6, 3, 0),
          ('hunger', 'hunger', [-4240, 3420], 0, 'hh_war_coffer', 6, 3, 0),
          ('pit', 'bone_pit', [-2900, 4970], 0, 'hh_hoard_gizzard', 6, 3, 0),
          ('first', 'first_eaten', [-2980, 7180], 0, 'hh_hoard_gizzard', 6, 3, 0),
          ('ash', 'ash_crypt', [-4560, 2510], 180, 'hh_hoard_gizzard', 5, 2, 0),
          ('nursery', 'nursery', [5020, 3600], 180, 'hh_hoard_gizzard', 5, 2, 0),
          ('greed', 'greed', [7400, 4730], 90, 'hh_war_coffer', 6, 3, 0),
          ('archive_w', 'archive', [1700, 9270], 270, 'hh_war_coffer', 6, 3, 0),
          ('archive_e', 'archive', [1700, 9070], 90, 'hh_war_coffer', 6, 3, 0)]

SPAWNS = [('loft_w', 'south_loft', [-560, -260], 1), ('loft_e', 'south_loft', [560, -260], 1),
          ('bridge', 'altar', [0, 4688], 1, 384),
          ('ambw', 'amb_w', [-2100, -1216], 2), ('pen_1', 'penitents', [-3500, -1300], 2),
          ('pen_2', 'penitents', [-4100, -500], 2), ('pen_3', 'penitents', [-3760, 0], 1),
          ('cell2', 'cell2', [-4704, -1728], 3), ('outw_1', 'outer_w', [-1632, 1600], 1),
          ('outw_2', 'outer_w', [-1632, 3700], 1), ('oute_1', 'outer_e', [1632, 1600], 1),
          ('oute_2', 'outer_e', [1632, 3700], 1), ('ambe', 'amb_e', [2100, -1216], 2),
          ('trophy_1', 'trophy', [4500, -1200], 2), ('trophy_2', 'trophy', [5000, -800], 2),
          ('trophy_3', 'trophy', [4736, -300], 1), ('prg', 'pride_gallery', [3000, 682], 1),
          ('catn_1', 'cat_n', [-5000, 6432], 3), ('catn_2', 'cat_n', [-2800, 6432], 3),
          ('catw', 'cat_w', [-5792, 3800], 3), ('cats', 'cat_s', [-3800, 2848], 3),
          ('cate', 'cat_e', [-2240, 4700], 3), ('ash', 'ash_crypt', [-4800, 2200], 3),
          ('walkw', 'walk_w', [3296, 5200], 3), ('walks', 'walk_s', [4200, 3968], 3),
          ('walke', 'walk_e', [5920, 5200], 3), ('walkn', 'walk_n', [5000, 6592], 3),
          ('court_1', 'court', [4100, 5280], 3), ('court_2', 'court', [5120, 5280], 3),
          ('nursery', 'nursery', [4608, 3300], 3), ('ante_1', 'antechamber', [-400, 6600], 2),
          ('ante_2', 'antechamber', [400, 6600], 2), ('hwalk', 'harvest_walk', [2400, 7808], 2)]


def objects():
    ff = 'hh_horn_fire_bowl'
    decorations = [{'id': f'deco:w_fire_{k}', 'room': 'room:' + rm, 'at': at, 'decoration': ff}
                   for k, rm, at in BOWLS]
    lights = [{'id': f'light:runnel_{k}', 'room': 'room:altar', 'at': [x, sum(BRIDGE) // 2], 'height': 236,
               'radius': 520, 'color': [235, 70, 40], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.2}}
              for k, x in (('w', -320), ('e', 320))]
    lights += [{'id': f'light:seep_{side}', 'room': f'room:{side}_landing', 'at': [x, 4688], 'height': 200,
               'radius': 1200, 'color': [235, 70, 40], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.15}}
              for side, x in (('east', 1380), ('west', -1380))]
    monsters = []
    for key, rm, group, at, top, keeper, title, guard, guards in PYRES:
        # The lit pyre: a fire bowl on the cold pyre's top, hidden until the keeper's group is dead and it is lit
        # (the two optional chapels' pyres burn from the start: GATE_PYRES).
        cold = key in GATE_PYRES
        decorations.append({'id': f'deco:w_pyre_{key}', 'room': 'room:' + rm, 'at': list(at), 'decoration': ff,
                            **({'hidden': True} if cold else {})})
        # The cold pyre's crust still smoulders: a low ember glow from its top before it is lit.
        if cold:
            lights.append({'id': f'light:ember_{key}', 'room': 'room:' + rm, 'at': list(at), 'height': top + 110,
                           'radius': 700, 'color': [230, 80, 30],
                           'pulse': {'intensity': [0.6, 0.9], 'frequency': 0.2}})
        lights.append({'id': f'light:pyre_{key}', 'room': 'room:' + rm, 'at': list(at), 'height': top + 200,
                       'radius': 1000, 'color': [255, 120, 40], **({'on': False} if cold else {}),
                       'pulse': {'intensity': [0.75, 1.0], 'frequency': 0.4}})
        monsters.append({'id': f'monster:w_keeper_{key}', 'room': 'room:' + rm,
                         'at': [at[0] + (-500 if key == 'greed' else 0), at[1] - (0 if key == 'greed' else 330)],
                         'monster': keeper, 'name': title, 'group': group, 'hostile': True,
                         'facing': 'w' if key == 'greed' else ('n' if key == 'hunger' else 's')})
    # Wrath's Pyre-Magogs stand on the guardian pedestals as sentries (immobile; they throw fire). Lane FN (the
    # user, 2026-11-28: "the two mobs on the pedestals aren't doing anything, they can't move down"): Pride's
    # Drudges and Greed's Stalkers fight hand to hand, so they stand on the floor before their pedestals and move.
    guard_at = {'wrath': [(-4176, 1040), (-3536, 1040)], 'pride': [(4416, 634), (5056, 634)],
                'hunger': [(-4200, 4200), (-3800, 4200), (-4200, 5080), (-3800, 5080)],
                'greed': [(6810, 4896), (6810, 5536)]}
    for key, rm, group, at, top, keeper, title, guard, guards in PYRES:
        for k, p in enumerate(guard_at[key][:guards]):
            m = {'id': f'monster:w_guard_{key}_{k + 1}', 'room': 'room:' + rm, 'at': list(p), 'monster': guard,
                 'group': group, 'hostile': True, 'facing': 'w' if key == 'greed' else 's'}
            if key == 'wrath':
                m['immobile'] = True
            monsters.append(m)
    # Catacomb Gloamers (placed) and the three that rise from the Bone Pit's tar.
    for k, p in enumerate([(-4400, 6432), (-2000, 6432)]):
        monsters.append({'id': f'monster:w_gloamer_n{k + 1}', 'room': 'room:cat_n', 'at': list(p),
                         'monster': 'HH Gloamer A', 'group': 56, 'hostile': True})
    for k, p in enumerate([(-4600, 2848), (-4400, 2760), (-4400, 2940)]):
        monsters.append({'id': f'monster:w_gloamer_s{k + 1}', 'room': 'room:cat_s', 'at': list(p),
                         'monster': 'HH Gloamer A', 'group': 57, 'hostile': True})
    for k, p in enumerate([(-3060, 4400), (-2900, 4700), (-3060, 5300)]):
        monsters.append({'id': f'monster:w_pit_{k + 1}', 'room': 'room:bone_pit', 'at': list(p),
                         'monster': 'HH Gloamer B', 'group': BONE_PIT_GROUP, 'hostile': True, 'hidden': True})
    # The Brood Court's egg beds and their Mother; the Nursery's clutches.
    for k, p in enumerate(COURT_EGGS):
        monsters.append({'id': f'monster:w_egg_{k + 1}', 'room': 'room:court', 'at': list(p),
                         'monster': 'HH Egg Cluster A', 'group': 61 + k, 'hostile': True})
    monsters.append({'id': 'monster:w_mother', 'room': 'room:court', 'at': [4608, 5800],
                     'monster': 'HH Brood Mother', 'group': COURT_MOTHER, 'hostile': True, 'facing': 's'})
    for k, p in enumerate(NURSERY_EGGS):
        monsters.append({'id': f'monster:w_nursery_egg_{k + 1}', 'room': 'room:nursery', 'at': list(p),
                         'monster': 'HH Egg Cluster A', 'group': 67 + k, 'hostile': True})
        lights.append({'id': f'light:nursery_{k + 1}', 'room': 'room:nursery', 'at': list(p), 'height': 90,
                       'radius': 500, 'color': [110, 255, 70]})
    # The Sin-Harvester (boss row 10148, stand-in model) on the harvest dais.
    monsters.append({'id': 'monster:w_harvester', 'room': 'room:sanctum', 'at': list(DAIS_C),
                     'monster': 'HH Sin-Harvester', 'name': 'The Sin-Harvester', 'group': HARVESTER,
                     'hostile': True, 'leash': 900, 'facing': 's'})
    # The Ancient cradles (H-56): stand-ins (hh_ancient_console, TODO(K6) the cradle prop), breakable, cold blue.
    destructibles = []
    for k, (x, y) in enumerate(CRADLES, 1):
        decorations.append({'id': f'deco:w_cradle_{k}', 'room': 'room:sanctum', 'at': [x, y],
                            'decoration': 'hh_ancient_console', 'facing': 0 if x < 0 else 180,
                            'notes': 'TODO(K6): the Ancient implant cradle with its captive husk.'})
        lights.append({'id': f'light:cradle_{k}', 'room': 'room:sanctum', 'at': [x, y], 'height': 140,
                       'radius': 500, 'color': [110, 170, 255], 'pulse': {'intensity': [0.7, 1.0],
                                                                          'frequency': 0.5}})
        destructibles.append({'id': f'destructible:cradle_{k}', 'of': f'deco:w_cradle_{k}', 'hp': 600,
                              'material': 'metal', 'on_destroyed': f'evt:cradle_{k}'})
    # The Archive's lectern (the lit cradle) and the racks' cold blue light.
    decorations.append({'id': 'deco:w_lectern', 'room': 'room:archive', 'at': [2048, 9170],
                        'decoration': 'hh_ancient_console', 'facing': 180,
                        'notes': 'TODO(K6): the lit cradle. Hesper.archiveTerminal() teaches Implants (K4/K10).'})
    for k, x in enumerate((240, 880, 1520, 2048)):
        lights.append({'id': f'light:archive_{k + 1}', 'room': 'room:archive', 'at': [x, 9170],
                       'height': 120 if k == 3 else 60, 'radius': 500 if k < 3 else 600,
                       'color': [110, 170, 255], 'pulse': {'intensity': [0.7, 1.0], 'frequency': 0.35 + 0.05 * k}})
    lights.append({'id': 'light:pool', 'room': 'room:black_pool', 'at': list(POOL_C), 'height': 32, 'radius': 700,
                   'color': [120, 200, 60], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.15}})
    lights.append({'id': 'light:dais', 'room': 'room:sanctum', 'at': list(DAIS_C), 'height': 24, 'radius': 900,
                   'color': [255, 70, 30], 'pulse': {'intensity': [0.6, 1.0], 'frequency': 0.3}})
    decorations.append({'id': 'deco:w_fount', 'room': 'room:court', 'at': [4608, 5280],
                        'decoration': 'hh_hive_fount'})
    # The Black Ichor Pool's drinking rim (K6's hh_ichor_pool; drinking swaps in the known row hh_pool_black), in the
    # crossing's free north-west corner (the fire bowls stand in the south-west and north-east ones).
    decorations.append({'id': 'deco:x_pool_black', 'room': 'room:black_pool', 'at': [-5390, 4950],
                        'decoration': 'hh_ichor_pool'})
    for key, rm, at, stat in CASKS:
        decorations.append({'id': f'deco:w_cask_{key}', 'room': 'room:' + rm, 'at': at,
                            'decoration': f'hh_ichor_cask_{stat}'})
    spawns = []
    for k, rm, at, slot, *fh in SPAWNS:
        s = {'id': f'spawn:w_{k}', 'room': 'room:' + rm, 'at': at, 'slot': slot}
        if fh:
            s['floor_height'] = fh[0]
        spawns.append(s)
    chests = [{'id': f'chest:w_{key}', 'room': 'room:' + rm, 'at': at, 'decoration': deco, 'facing': facing,
               'treasure_level': tl, 'random_items': items, **({'gold': gold} if gold else {})}
              for key, rm, at, facing, deco, tl, items, gold in CHESTS]
    doors = [
        {'id': 'door:w_cell', 'opening': 'open:penitents_cell', 'kind': 'slide_up', 'speed': 128},
        {'id': 'door:w_cell2', 'opening': 'open:penitents_cell2', 'kind': 'slide_up', 'speed': 128},
        {'id': 'door:w_flag', 'opening': 'open:penitents_flagellants', 'secret': True, 'surface': DRESSED,
         'tile': True},
        {'id': 'door:w_vault', 'opening': 'open:trophy_trophy_vault', 'secret': True, 'surface': CHITIN,
         'tile': True},
        {'id': 'door:w_first', 'opening': 'open:cat_n_first_eaten', 'secret': True, 'surface': CHITIN,
         'tile': True},
        {'id': 'door:w_archive', 'opening': 'open:sanctum_archive', 'kind': 'slide_up', 'leaves': 2,
         'surface': IRIS, 'speed': 128},
        {'id': 'door:w_sanctum_w', 'opening': 'open:sanctum_west_door', 'kind': 'slide_up', 'surface': JAW,
         'speed': 128},
        {'id': 'door:w_sanctum_e', 'opening': 'open:sanctum_harvest_walk', 'kind': 'slide_up', 'surface': JAW,
         'speed': 128},
    ]
    movers = [{'id': 'mover:pyre_gate', 'room': 'room:nave', 'at': [0, 3524], 'size': [768, 48], 'height': 1088,
               'travel': [0, 0, -1104], 'speed': 192, 'surface': CHITIN, 'top_surface': HORN,
               'end_surface': GIRDER, 'notes': 'The Pyre Gate: sinks when the two pyres burn.'}]
    plates = [
        {'id': 'plate:court_s', 'room': 'room:court', 'outline': rect(3808, 4336, 5408, 4432)},
        {'id': 'plate:court_n', 'room': 'room:court', 'outline': rect(3680, 6112, 5536, 6224)},
        {'id': 'plate:court_w', 'room': 'room:court', 'outline': rect(3680, 4480, 3792, 6080)},
        {'id': 'plate:court_e', 'room': 'room:court', 'outline': rect(5424, 4480, 5536, 6080)},
        {'id': 'plate:sanctum', 'room': 'room:sanctum', 'outline': rect(-224, 6880, 224, 7040)},
        {'id': 'plate:tar_1', 'room': 'room:bone_pit', 'outline': rect(-3152, 4136, -2768, 4880)},
        {'id': 'plate:tar_2', 'room': 'room:bone_pit', 'outline': rect(-3152, 4880, -3056, 5328)},
        {'id': 'plate:tar_3', 'room': 'room:bone_pit', 'outline': rect(-3040, 5232, -2768, 5328)},
        {'id': 'plate:tar_4', 'room': 'room:bone_pit', 'outline': rect(-2832, 4880, -2768, 5216)},
    ]
    return {'decorations': decorations, 'lights': lights, 'monsters': monsters, 'destructibles': destructibles,
            'spawns': spawns, 'chests': chests, 'doors': doors, 'movers': movers, 'plates': plates}


def cog(key):
    """A decoration's number in the built map (ids.lock.yml keeps it once given): the cog K10's cask hook takes."""
    import os
    import yaml
    lock = yaml.safe_load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ids.lock.yml'))) or {}
    # A new decoration has no number until the first `oymap fmt` locks it: run gen.py again after it.
    return (lock.get('decorations') or {}).get(key, 0)


def wiring():
    alive = lambda g: {'not': {'kills': {'group': g}}}  # noqa: E731
    pyre_vars = [f'pyre_{key}' for key in GATE_PYRES]
    count = ' + '.join(f'(IsAtLeast(MapVar("{v}"), 1) and 1 or 0)' for v in pyre_vars)
    ev = []
    for key, rm, group, at, top, keeper, title, *_ in PYRES:
        if key not in GATE_PYRES:
            continue
        ev.append({'id': f'evt:w_pyre_{key}', 'preset': 'script', 'source': f'platform:pyre_{key}',
                   'title': 'Cold pyre', 'condition': {'kills': {'group': group}},
                   'locked_text': f'The {title} still holds the pyre cold.',
                   'effects': [{'show': f'deco:w_pyre_{key}'}, {'lights_on': f'light:pyre_{key}'},
                               {'set': {'var': {'map_var': f'pyre_{key}'}, 'value': 1}},
                               {'lua': f'local n = {count}\n'
                                       'if n < 2 then evt.StatusText(tr("One pyre burns. The other is still cold.")) end'}]})
        # A lit pyre stays lit on re-entry.
        ev.append({'id': f'evt:w_pyre_{key}_lit', 'preset': 'script', 'trigger': 'load',
                   'condition': {'map_var': f'pyre_{key}'},
                   'effects': [{'show': f'deco:w_pyre_{key}'}, {'lights_on': f'light:pyre_{key}'}]})
    ev.append({'id': 'evt:w_gate', 'preset': 'script', 'trigger': 'timer', 'every': 1, 'once': True,
               'condition': {'all': [{'map_var': v} for v in pyre_vars]}, 'opens': ['mover:pyre_gate'],
               'effects': [{'shake': {'strength': 1, 'seconds': 2}},
                           {'text': 'Both pyres burn. The Pyre Gate sinks: break the heart in the rib cage to '
                                    'strip the High Pyre of its ward.'}]})
    # The Bone Pit: the tar burns (12 Body every 2 s while the party's feet are on its floor, pools.py) and three
    # Gloamers rise from it.
    tar = ['plate:tar_2', 'plate:tar_3', 'plate:tar_4']
    ev += [
        {'id': 'evt:w_tar_on', 'preset': 'script', 'trigger': 'step', 'source': 'plate:tar_1', 'sources': tar,
         'effects': [{'set': {'var': {'map_var': 'on_tar'}, 'value': 1}}, {'text': TAR_LINE}, {'show_actors': BONE_PIT_GROUP}]},
        {'id': 'evt:w_tar_off', 'preset': 'script', 'trigger': 'step', 'source': 'level:ledge',
         'sources': ['platform:mound'], 'effects': [{'set': {'var': {'map_var': 'on_tar'}, 'value': 0}}]},
        {'id': 'evt:w_tar', 'preset': 'script', 'trigger': 'timer', 'every': 2,
         'effects': [pools.guard(rooms(), ['room:bone_pit'], 'on_tar', TAR_LINE),
                     {'damage': {'amount': 12, 'kind': 'body'}}]},
    ]
    # The Brood Court: entering it wakes the egg beds; each living clutch hatches two Brood once.
    ev.append({'id': 'evt:w_court', 'preset': 'script', 'trigger': 'step', 'source': 'plate:court_s',
               'sources': ['plate:court_n', 'plate:court_w', 'plate:court_e'], 'once': True,
               'effects': [{'set': {'var': {'map_var': 'in_court'}, 'value': 1}},
                           {'text': 'The egg beds split as you step into the court.'}]})
    for k, (x, y) in enumerate(COURT_EGGS):
        ev.append({'id': f'evt:w_hatch_{k + 1}', 'preset': 'script', 'trigger': 'timer', 'every': 1, 'once': True,
                   'condition': {'all': [{'map_var': 'in_court'}, alive(61 + k)]},
                   'effects': [{'summon': {'slot': 3, 'at': [4608, y, 0], 'count': 2,
                                           'tier': 'a', 'group': 69}}]})
    # The Sanctum (H-56): his entry line names the cradles as breakable; K10's hooks do the harvest and the grafts.
    ev.append({'id': 'evt:w_sanctum', 'preset': 'script', 'trigger': 'step', 'source': 'plate:sanctum',
               'once': True,
               'effects': [{'set': {'var': {'map_var': 'in_sanctum'}, 'value': 1}},
                           {'message': 'The Sin-Harvester turns on his dais. "Four cradles, four captives, four new '
                                       'limbs for me." The cradles round the walls glow cold blue: their glass will '
                                       'break.'}]})
    # H-56: K10's behaviour runs map events 64121/64122 at 2/3 and 1/3 of his health; Hesper.harvesterGraft grafts
    # him and then runs this map hook (lane V-W's evt.CallMapHook: the event titled "hook:harvester_graft", in this
    # map's program): each unbroken cradle releases its captive (a Kreegan of slot 2, tier b) between the cradle and
    # the dais. hh_graft_released records the stage it last ran for.
    lines = []
    for k, (x, y) in enumerate(CRADLES, 1):
        ax, ay = q(x + (DAIS_C[0] - x) * 0.35), q(y + (DAIS_C[1] - y) * 0.35)
        lines.append(f'if not IsAtLeast(MapVar("cradle_{k}"), 1) then '
                     f'evt.SummonMonsters(2, 2, 1, {ax}, {ay}, 0, 81, 0) end')
    lines.append('evt.SetMapVar("hh_graft_released", evt.GetMapVar("hh_hook_harvester_graft", 0))')
    ev.append({'id': 'evt:w_graft_hook', 'preset': 'script', 'trigger': 'call', 'title': 'hook:harvester_graft',
               'effects': [{'lua': '\n'.join(lines)}],
               'notes': 'Hesper.harvesterGraft (hesper_common.lua) runs it through evt.CallMapHook at each graft.'})
    for k in range(1, 5):
        ev.append({'id': f'evt:cradle_{k}', 'preset': 'script', 'trigger': 'call',
                   'effects': [{'lights_off': f'light:cradle_{k}'},
                               {'set': {'var': {'map_var': f'cradle_{k}'}, 'value': 1}},
                               {'text': 'The cradle shatters. Its captive slumps free.'}]})
    ev.append({'id': 'evt:w_harvester_dead', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'once': True,
               'condition': {'kills': {'group': HARVESTER}},
               'opens': ['door:w_archive', 'door:w_sanctum_w', 'door:w_sanctum_e'],
               # Lane VO: no text; the Lantern's Sin-Harvester line says it.
               'effects': [{'lights_off': 'light:dais'}]})
    dead = {'kills': {'group': HARVESTER}}
    for key, title, text in (('archive', 'Iris', 'The iris is sealed while the Sin-Harvester lives.'),
                             ('sanctum_w', 'Bolted door', 'Bolted from the far side.'),
                             ('sanctum_e', 'Bolted door', 'Bolted from the far side.')):
        ev.append({'id': f'evt:w_door_{key}', 'preset': 'door', 'source': f'door:w_{key}', 'title': title,
                   'condition': dead, 'action': 'open', 'locked_text': text})
    for key, title in (('cell', 'Iron door'), ('cell2', 'Iron door'), ('flag', 'Basalt'), ('vault', 'Chitin'),
                       ('first', 'Chitin')):
        ev.append({'id': f'evt:w_door_{key}', 'preset': 'door', 'source': f'door:w_{key}', 'title': title})
    ev.append({'id': 'evt:w_lectern', 'preset': 'script', 'source': 'deco:w_lectern', 'title': 'Implant Lectern',
               'effects': [{'lua': 'if Hesper.archiveTerminal then Hesper.archiveTerminal() else '
                                   'evt.StatusText("The lectern hums. Its cradle is lit, but nothing answers yet.") '
                                   'end'}],
               'notes': 'TODO(K10/K4): Hesper.archiveTerminal() teaches Implants (H-38/H-41/H-51).'})
    for key, *_ in CHESTS:
        ev.append({'id': f'evt:w_chest_{key}', 'preset': 'chest', 'source': f'chest:w_{key}', 'title': 'Chest'})
    # Casks and the pool carry no hint of their own: the decoration rows' hovers (full, drained, known) show.
    for key, rm, at, stat in CASKS:
        ev.append({'id': f'evt:w_cask_{key}', 'preset': 'script', 'source': f'deco:w_cask_{key}',
                   'effects': [{'lua': f"Hesper.drinkCask('{stat}', {cog('deco:w_cask_' + key)})"}]})
    ev.append({'id': 'evt:x_fount', 'preset': 'script', 'source': 'deco:w_fount',
               'effects': [{'lua': f"Hesper.drinkFont('hall_fount', {cog('deco:w_fount')})"}],
               'notes': 'The Brood Court fount: an Ember Font (heals the party once a day), its own day counter.'})
    ev.append({'id': 'evt:x_black_pool', 'preset': 'script', 'source': 'deco:x_pool_black',
               'effects': [{'lua': f"Hesper.drinkFont('black_pool', {cog('deco:x_pool_black')}, 3, 58)"}],
               'notes': 'Lane K10 hook: Hive Sight for 2 hours and a Brood wave (slot 3, group 58), once a day.'})
    variables = pyre_vars + ['on_tar', 'in_court', 'in_sanctum'] + [f'cradle_{k}' for k in range(1, 5)]
    return variables, ev
