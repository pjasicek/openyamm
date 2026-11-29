#!/usr/bin/env python3
"""D03 The Derelict (hh_d03.blv): writes rooms.yml, objects.yml, wiring.yml of this Studio project.

An Ancient ship's hull being digested by the hive: cold blue light and pale alloy on one side of each room, warm red
rot on the other. Generated files: change this script, then run it, `oymap fmt` and `oymap validate`.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from common import (ROOM_AMBIENT, opening_finishes, exit_frame, ngon, rect, surf, dump, hive_walls, alcove,  # noqa: E402
                    rot_rect, q)
from hull import dress_hull

# Hesper face art; each repeat is measured in native map units.
SURF = {
    'alloy': surf('hh_alloywl', 256, 256),
    'alloy_plain': surf('hh_alloywl', 256, 256),
    'alloy_machine': surf('hh_wariron', 256, 256),
    'alloy_grille': surf('hh_alloyfl', 256, 256),
    'girder': surf('hh_alloytr', 256, 64),
    'light_strip': surf('hh_alloytr', 256, 64),
    'deck': surf('hh_alloyfl', 256, 256),
    'deck_ring': surf('hh_alloyfl', 256, 256),
    'ceiling': surf('hh_alloywl', 256, 256),
    'flesh': surf('hh_fleshwl', 256, 256),
    'flesh_floor': surf('hh_fleshfl', 256, 256),
    'flesh_ceiling': surf('hh_skin', 256, 256),
    'hatch': surf('hh_wariron', 256, 256),
    'return_hatch': surf('hh_hatch', 256, 256, fit=True),
    'growth': surf('hh_graft', 512, 256),
    'rack': {**surf('hh_alloylt', 256, 256), 'offset': [64, 48]},
    'calm': surf('hh_fleshcm', 256, 256),
    'bone': surf('hh_bone', 256, 256),
    'basalt': surf('hh_basraw', 256, 256),
    'rail': surf('hh_alloytr', 256, 80),
}
BLUE = [40, 80, 255]
RED = [255, 44, 22]

# A short straight threshold between the torn plates leaves the exit clear of the rough hull.
BREACH = [[-512, -896], [-187, -902], [-176, -920], [48, -936], [60, -920], [384, -960],
          [512, -512], [256, -160], [-256, -160], [-576, -448]]
SPINE = rect(-192, -128, 192, 2048)
HOLD = rect(-1024, 256, -224, 896)
CRYO = rect(-1024, 928, -640, 1408)
ENGINE = rect(224, 384, 1344, 1408)
JUNCTION = [[-384, 2080], [384, 2080], [384, 2464], [256, 2592], [-256, 2592], [-384, 2464]]
ARMOURY = rect(-1152, 2144, -416, 2432)
MEDBAY = rect(416, 2144, 1024, 2432)
CMD_R = 768
CMD_A = round(CMD_R * math.cos(math.pi / 8))
CMD_C = (0, 2624 + CMD_A)
CMD = ngon(CMD_C, CMD_R, 8)


def side_box(poly, angle_deg, gap, depth, width):
    """A room `width` wide, centred behind the polygon's side at angle_deg, `gap` behind it and `depth` deep (its near
    wall parallel to the side: whole-unit offsets of the side's own points)."""
    full = alcove(poly, angle_deg, gap, depth)
    (ax, ay), (bx, by) = full[0], full[1]
    ln = math.hypot(bx - ax, by - ay)
    cut = round((ln - width) / 2 / ln * (bx - ax)), round((ln - width) / 2 / ln * (by - ay))
    (dx, dy), (ex, ey) = full[2], full[3]
    return [[ax + cut[0], ay + cut[1]], [bx - cut[0], by - cut[1]], [dx - cut[0], dy - cut[1]],
            [ex + cut[0], ey + cut[1]]]


# Revision (maps/REVISION_D01_D03.md): the Captain's Locker, a secret room behind the deck's north-west side. The deck's
# floor tilts, and a door needs a rectangular opening (an opening on an uneven floor follows it), so a short level
# vestibule stands between the deck and the locker's secret panel.
LOCKER_VEST = side_box(CMD, 135, 32, 64, 256)
LOCKER = side_box(CMD, 135, 128, 320, 448)
LOCKER_F = 24
# The Spine as the ship's corridor section: a chamfered tube (grille banks, alloy sides, the blue rail on the
# chamfers), square ends to the Breach and the Junction, side doorways to the Hold and the Engine Bay in its middle
# stretch.
SPINE_PATH = [[0, -128], [0, 160], [0, 1600], [0, 2048]]
# The banks lean a little (28 out over 112 up: still wall to the eye and to the party), the chamfers a lot.
SPINE_SECTION = [[-164, 0], [164, 0], [192, 112], [192, 176], [128, 288], [-128, 288], [-192, 176], [-192, 112]]
# The hull broke over the ridge: the Command Deck's floor tilts 64 across the room (west up, east down, level at its
# middle, so the Junction door and the Custodian's dais stay at 0). A crack runs from beside the Junction door to the
# north-east: the deck plate beyond it heaved up 16 (a step of 24 at its west end to 48 at the east wall over the
# tilted floor) and the hive's flesh wells up in the seam; the same crack runs on through the Med Bay as a 32 step down
# to the east. (A level lower than an uneven floor is refused by the Studio, so the plate rises instead of sinking.)
CRACK_PLATE = [[176, 2624], [294, 2624], [710, 3040], [710, 3500], [590, 3120]]
CRACK_SEAM = [[136, 2624], [176, 2624], [590, 3120], [710, 3500], [672, 3512], [556, 3144]]


# Round 4: the drive core is built machinery, not a riveted box. A plinth, a two-stage alloy drum girdled by a cold
# light ring, a heavy cap and the cracked core with the hive's flesh welling out of it; conduits run from the drum
# to three walls and four coolant pipes stand round it.
CORE = (784, 896)


def reactor():
    def tier(r, n, base, rise, side, top, key=None):
        p = {'outline': ngon(CORE, r, n), 'base': base, 'rise': rise, 'surface': side, 'top_surface': top}
        if key:
            p['id'] = key
        return p
    return [
        {'id': 'platform:reactor', 'outline': ngon(CORE, 288, 8), 'rise': 40, 'surface': SURF['alloy_machine'],
         'top_surface': SURF['alloy_grille'], 'notes': 'The drive core\'s plinth.'},
        tier(200, 16, 40, 120, SURF['alloy_machine'], SURF['alloy_machine']),
        tier(212, 16, 160, 24, SURF['light_strip'], SURF['alloy_machine']),
        tier(180, 16, 184, 120, SURF['alloy_plain'], SURF['alloy_machine']),
        tier(224, 16, 304, 24, SURF['alloy_machine'], SURF['alloy_machine']),
        # Revision: the core stands as a tall machine under the raised ceiling: an alloy drum, a second cold light
        # ring and the cracked crown, with the hive's flesh swelling out of a split down its east face (rise 40 over
        # the ring) and spilling to the floor.
        tier(176, 16, 328, 168, SURF['alloy_plain'], SURF['alloy_machine']),
        tier(188, 16, 496, 24, SURF['light_strip'], SURF['alloy_machine']),
        tier(150, 12, 520, 72, SURF['alloy_machine'], SURF['alloy_grille']),
        {'outline': [[CORE[0] + 96, CORE[1] - 120], [CORE[0] + 196, CORE[1] - 72], [CORE[0] + 212, CORE[1] + 40],
                     [CORE[0] + 168, CORE[1] + 128], [CORE[0] + 80, CORE[1] + 96]],
         'rise': 560, 'surface': SURF['flesh'], 'top_surface': SURF['flesh_floor'],
         'notes': 'The flesh welling out of the core\'s crack, 40 over its crown ring.'},
        {'outline': [[CORE[0] + 40, CORE[1] - 64], [CORE[0] + 110, CORE[1] - 90], [CORE[0] + 120, CORE[1] + 60],
                     [CORE[0] + 50, CORE[1] + 70]],
         'base': 560, 'rise': 72, 'surface': SURF['flesh'], 'top_surface': SURF['flesh_floor'],
         'notes': 'The swollen flesh over the crown.'},
    ]


def engine_conduits():
    x, y = CORE
    beams = [{'path': [[x + 180, y], [1336, y]], 'width': 40, 'depth': 40, 'bottom': 372,
              'surface': SURF['alloy_machine']},
             {'path': [[x - 180, y + 60], [232, y + 60]], 'width': 32, 'depth': 32, 'bottom': 392,
              'surface': SURF['alloy_machine']},
             {'path': [[x, y + 180], [x, 1400]], 'width': 40, 'depth': 40, 'bottom': 372,
              'surface': SURF['alloy_machine']}]
    pillars = [{'at': [x + dx, y + dy], 'size': [48, 48], 'surface': SURF['alloy_machine']}
               for dx, dy in ((-250, -250), (250, 250), (-250, 250))]
    return beams, pillars


def form(rs):
    """Round 4: hull frames (scorched-iron ribs every 256) and a blue light rail under the ceiling on every ship
    room's walls, a grille dado; the engine's built drive core, conduits and coolant pipes."""
    for room in rs:
        if room['id'] in ('room:breach', 'room:spine'):
            continue
        hive_walls(room, SURF['alloy_machine'], SURF['light_strip'], spacing=256, width=48, frieze_height=32)
    engine = next(r for r in rs if r['id'] == 'room:engine')
    engine['platforms'] = [p for p in engine['platforms'] if p.get('id') != 'platform:reactor'] + reactor()
    engine['beams'], engine['pillars'] = engine_conduits()
    # Revision: the east third of the floor is the hive's flesh, raised 16, a tongue of it climbing to the core's crack.
    engine['levels'] = [{'outline': [[1104, 400], [1328, 400], [1328, 1392], [1104, 1392], [1104, 970], [1064, 940],
                                     [1064, 850], [1104, 820]],
                         'floor': 16, 'surface': SURF['flesh_floor'], 'edge': SURF['flesh']}]
    engine['ceiling_levels'] = [{'outline': rect(CORE[0] - 216, CORE[1] - 216, CORE[0] + 216, CORE[1] + 216),
                                 'ceiling': 768, 'top_scale': 0.6}]
    breach_form(next(r for r in rs if r['id'] == 'room:breach'))


def breach_form(breach):
    """K5's texture share in the Hull Breach (64 % busy flesh): the torn hull plates show through on the long east
    and west walls, the calm flesh on the two raking walls by the spine, the ship's machine plating round the door into
    it; bone ribs of the hive span the roof and torn plates lean against the walls."""
    looks = {5: SURF['alloy'], 9: SURF['alloy'], 6: SURF['calm'], 8: SURF['calm'], 7: SURF['alloy_machine']}
    for wall in breach['walls']:
        if wall['wall'] in looks:
            wall['surface'] = {**looks[wall['wall']], 'offset': wall['surface'].get('offset', [0, 0])}
    breach['beams'] = [{'path': path, 'width': 48, 'depth': 40, 'bottom': 272, 'bottom_end': 300,
                        'surface': SURF['bone']}
                       for path in ([[-520, -700], [420, -760]], [[-460, -420], [470, -520]],
                                    [[-300, -230], [330, -250]])]
    # Torn hull plates lying against the walls (alloy faces, scorched edges).
    breach.setdefault('platforms', []).extend([
        {'outline': [[400, -860], [452, -820], [500, -620], [452, -600]], 'rise': 208,
         'surface': SURF['alloy'], 'top_surface': SURF['alloy_machine'], 'notes': 'A torn hull plate.'},
        {'outline': [[-540, -760], [-500, -800], [-470, -560], [-520, -540]], 'rise': 176,
         'surface': SURF['alloy'], 'top_surface': SURF['alloy_machine'], 'notes': 'A torn hull plate.'},
        {'outline': [[-430, -330], [-370, -380], [-330, -340], [-390, -280]], 'rise': 96,
         'surface': SURF['bone'], 'top_surface': SURF['bone'], 'notes': 'A rib of the hive breaking through.'},
    ])


def spine_room():
    """The Spine Corridor as a tunnel. A tunnel takes no wall panels, so its two sides come from things standing on
    its floor: cold lamp columns against the west bank, the hive's flesh heaped along the east bank."""
    platforms = []
    for y in (300, 1320, 1840):
        platforms.append({'outline': rect(-160, y - 64, -136, y + 64), 'rise': 200, 'surface': SURF['rack'],
                          'top_surface': SURF['alloy_machine'], 'notes': 'An emergency lamp column.'})
    for y0, y1, h in ((24, 180, 120), (280, 540, 200), (1060, 1340, 180), (1640, 1900, 200)):
        platforms.append({'outline': [[40, y0], [160, y0 - 32], [160, y1 + 32], [40, y1]], 'rise': h,
                          'top_slope': {'to': 8, 'toward': 'w'}, 'surface': SURF['flesh'],
                          'top_surface': SURF['flesh_floor'], 'notes': 'The hive\'s flesh creeping along the bank.'})
    # Paint-over (output/hesper_hive/KD/paint/d03/07-painting_derelict.png): bone shards of the hive thrust out of
    # the flesh at the heaps' ends.
    for y in (560, 1360, 1920):
        platforms.append({'outline': rect(124, y - 14, 152, y + 14), 'top_size': [8, 8], 'rise': 210,
                          'surface': SURF['bone'], 'top_surface': SURF['bone'], 'notes': 'A bone shard.'})
    return {'id': 'room:spine', 'name': 'Spine Corridor', 'path': SPINE_PATH, 'floor': 0, 'ceiling': 288,
            'theme': 'theme:ship', 'steep_floor': True,
            'section': {'outline': SPINE_SECTION, 'floor': SURF['deck'], 'lower': SURF['alloy_grille'],
                        'wall': SURF['alloy'], 'upper': SURF['rail'], 'ceiling': SURF['ceiling'],
                        'start': {'length': 96, 'width': 256}, 'end': {'length': 96, 'width': 256}},
            'platforms': platforms,
            'notes': 'The ship\'s main corridor: lamps on the west bank, the hive\'s rot heaped on the east.'}


def strip(path, half):
    """A polygon `half` either side of a polyline (the crack)."""
    import math as m
    left, right = [], []
    for i, p in enumerate(path):
        a = path[max(i - 1, 0)]
        b = path[min(i + 1, len(path) - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = m.hypot(dx, dy)
        nx, ny = -dy / ln, dx / ln
        left.append([q(p[0] + nx * half), q(p[1] + ny * half)])
        right.append([q(p[0] - nx * half), q(p[1] - ny * half)])
    return right + left[::-1]


def rooms():
    rs = [
        {'id': 'room:breach', 'name': 'Hull Breach', 'outline': BREACH, 'floor': 0, 'ceiling': 352,
         'theme': 'theme:rot', 'rough': {'step': 128, 'depth': 40},
         'notes': 'Where the hive broke in: torn hull plates under flesh. Exit south to Cinder Reach.'},
        spine_room(),
        {'id': 'room:hold', 'name': 'Crew Hold', 'outline': HOLD, 'floor': 0, 'ceiling': 288, 'theme': 'theme:ship',
         'steep_floor': True,
         'platforms': [{'outline': rect(-992, 288 + 64 * i * 2, -800, 288 + 64 * i * 2 + 96), 'rise': 48,
                        'surface': SURF['alloy_plain'], 'top_surface': SURF['alloy_plain'],
                        'notes': 'A bunk shelf.'} for i in (0, 2)] + [
             {'outline': rot_rect((-930, 420), 0.35, -48, 48, 192), 'rise': 72, 'top_slope': {'to': 12, 'toward': 'e'},
              'surface': SURF['alloy_plain'], 'top_surface': SURF['alloy_machine'],
              'notes': 'A bunk torn off the wall when the hull broke, lying askew.'},
             {'outline': rot_rect((-880, 700), -0.5, -48, 48, 192), 'rise': 64, 'top_slope': {'to': 12, 'toward': 'n'},
              'surface': SURF['alloy_plain'], 'top_surface': SURF['alloy_machine'],
              'notes': 'A bunk torn off the wall when the hull broke, lying askew.'}],
         'notes': 'Bunks along the west wall; corrupted drones.'},
        {'id': 'room:cryo', 'name': 'Cryo Bay', 'outline': CRYO, 'floor': 0, 'ceiling': 288, 'theme': 'theme:ship',
         'notes': 'Burst sleeper pods; a chest.'},
        {'id': 'room:engine', 'name': 'Engine Bay', 'outline': ENGINE, 'floor': 0, 'ceiling': 512,
         'theme': 'theme:rot',
         'platforms': [{'id': 'platform:reactor', 'outline': ngon((784, 896), 224, 8), 'rise': 320,
                        'surface': SURF['alloy_machine'], 'top_surface': SURF['alloy_plain'],
                        'notes': 'The dead drive core, flesh grown over its east face.'}],
         'notes': 'Half eaten: the east is rot, the west still alloy. A sentinel guards it.'},
        {'id': 'room:junction', 'name': 'Junction', 'outline': JUNCTION, 'floor': 0, 'ceiling': 320,
         'theme': 'theme:ship',
         'notes': 'Chamfered junction before the command deck.'},
        {'id': 'room:armoury', 'name': 'Burst Armoury', 'outline': ARMOURY, 'floor': 0, 'ceiling': 288,
         'theme': 'theme:ship',
         'walls': [{'wall': 'south', 'panels': [{'at': 'centre', 'length': 96, 'bottom': 48, 'height': 192,
                                                'surface': SURF['rack']}]},
                   {'wall': 'north', 'panels': [{'at': 'centre', 'length': 96, 'bottom': 48, 'height': 192,
                                                 'surface': SURF['rack']}]}],
         'platforms': [{'outline': [[-560, 2208], [-432, 2192], [-416, 2352], [-544, 2368]], 'rise': 12,
                        'surface': SURF['alloy_plain'], 'top_surface': SURF['hatch'],
                        'notes': 'The blown-in hatch lying on the deck.'}],
         'notes': 'The racks the party came for: its hatch was blown in from outside.'},
        {'id': 'room:medbay', 'name': 'Med Bay', 'outline': MEDBAY, 'floor': 0, 'ceiling': 288, 'theme': 'theme:rot',
         # The sunk slab keeps 16 clear of the walls (a level may not touch them): a thin rim of deck stays.
         'levels': [{'outline': [[744, 2160], [1008, 2160], [1008, 2416], [804, 2416]], 'floor': -32,
                     'edge': SURF['flesh']}],
         'notes': 'Overgrown; a chest. The deck\'s crack runs through it: the east part dropped 32, flesh in the gap.'},
        {'id': 'room:command', 'name': 'Command Deck', 'outline': CMD, 'floor': 0,
         'ceiling': 448, 'theme': 'theme:ship', 'ceiling_levels': [{'ceiling': 576, 'top_scale': 0.5}],
         'floor_plane': [[-CMD_A, CMD_C[1], 32], [CMD_A, CMD_C[1], -32], [0, CMD_C[1] + 256, 0]],
         # The graft's flesh middle (u 256) meets the seam's flesh at x 176, their pictures continuous (lane KT,
         # tests/texture_joins.py): each level side starts its picture at its own corner, hence the offsets.
         'levels': [{'outline': CRACK_PLATE, 'floor': 16, 'edge': {**SURF['growth'], 'offset': [256, 0]}},
                    # Paint-over 09-command_crack: the seam glows like molten ichor between the plates.
                    {'outline': CRACK_SEAM, 'floor': 24, 'surface': {'texture': 'hh_ichor', 'size': [128, 128],
                                                                      'liquid': 'liquid'},
                     'edge': {**SURF['flesh'], 'offset': [216, 248]}}],
         'platforms': [{'outline': ngon(CMD_C, 160, 8), 'rise': 24, 'surface': SURF['alloy_plain'],
                        'top_surface': SURF['deck_ring'], 'notes': 'The Custodian\'s dais.'}],
         'notes': 'The Grafted Custodian still holds the bridge.'},
        {'id': 'room:locker_vest', 'name': 'Captain\'s Locker', 'outline': LOCKER_VEST, 'floor': LOCKER_F,
         'ceiling': LOCKER_F + 232, 'theme': 'theme:rot',
         'notes': 'A shallow alcove in the deck\'s north-west side: its back is the locker\'s secret alloy panel.'},
        {'id': 'room:locker', 'name': 'Captain\'s Locker', 'outline': LOCKER, 'floor': LOCKER_F,
         'ceiling': LOCKER_F + 256, 'theme': 'theme:ship',
         # The hive has crept in along the locker's north-east side (its red side; the lamp is the blue one).
         'walls': [{'wall': 1, 'panels': [{'offset': 16, 'length': 288, 'bottom': 32, 'height': 224,
                                           'surface': SURF['flesh']}]}],
         'notes': 'Secret: behind the alcove\'s alloy panel.'},
    ]
    themes = [
        {'id': 'theme:ship', 'wall': SURF['alloy'], 'floor': SURF['deck'], 'ceiling': SURF['ceiling'],
         'bands': [{'height': 32, 'surface': SURF['girder']}] + [{'height': 112, 'surface': SURF['alloy_grille']}],
         'reveal': SURF['girder'], 'door': SURF['hatch']},
        {'id': 'theme:rot', 'wall': SURF['flesh'], 'floor': SURF['flesh_floor'], 'ceiling': SURF['flesh_ceiling'],
         'reveal': SURF['girder'], 'door': SURF['hatch'],
         'bands': [{'height': 32, 'surface': SURF['girder']}, {'height': 112, 'surface': SURF['alloy_machine']}]},
    ]
    ops = [
        op('open:spine_breach', 'room:breach', 'room:spine', 'full', 'full'),
        op('open:spine_hold', 'room:spine', 'room:hold', 192, 224),
        op('open:hold_cryo', 'room:hold', 'room:cryo', 192, 224),
        op('open:spine_engine', 'room:spine', 'room:engine', 224, 256),
        op('open:spine_junction', 'room:spine', 'room:junction', 'full', 'full'),
        op('open:junction_armoury', 'room:junction', 'room:armoury', 192, 224),
        op('open:junction_medbay', 'room:junction', 'room:medbay', 192, 224),
        op('open:junction_command', 'room:junction', 'room:command', 256, 256),
        op('open:command_locker', 'room:command', 'room:locker_vest', 192, 208),
        op('open:locker_door', 'room:locker_vest', 'room:locker', 160, 208),
    ]
    for key, _, _, (rx, ry) in LAMPS:
        room = next(r for r in rs if r['id'] == 'room:' + key)
        room.setdefault('platforms', []).append(vent_platform(rx, ry))
    dress_hull(rs, ops, SURF, proxies={'spine': SPINE})
    fit_lamps(rs)
    form(rs)
    opening_finishes(rs, themes, ops, SURF['alloy_machine'])
    exit_frame(rs[0], 2, SURF['alloy_machine'], {**SURF['girder'], 'offset': [16, -8]})
    return {'format': 0, 'themes': themes, 'defaults': {'theme': 'theme:ship', 'ambient': ROOM_AMBIENT},
            'rooms': rs, 'openings': ops}


def cog(key):
    """A decoration's number in the built map (ids.lock.yml keeps it once given): the cog the Lua hooks take."""
    import yaml
    lock = yaml.safe_load(open(os.path.join(HERE, 'ids.lock.yml'))) or {}
    return (lock.get('decorations') or {}).get(key, 0)


def op(i, a, b, w, h):
    return {'id': i, 'from': a, 'to': b, 'width': w, 'height': h}


CUSTODIAN = 'HH Grafted Custodian'                  # lane W monsters.yml rows
DRONE = 'HH Machine A'


# Round 3: each room's two colours come from things the party can see (the armoury, all alloy, stays cold blue).
# Blue: an emergency lamp (the armoury's cast
# lamp plate, `rack`) on the alloy wall, its light just in front of it. Red: an ember vent in the deck by the rot.
# (room, wall edge for the lamp or None, distance of the lamp's middle from the wall's start corner, red vent x, y)
LAMPS = [
    ('breach', None, 0, (120, -420)),
    ('breach', None, 0, (-300, -330)),
    ('spine', None, 0, (100, 640)),
    ('spine', None, 0, (100, 1560)),
    ('hold', 0, 540, (-420, 840)),
    ('cryo', 1, 160, (-975, 990)),
    ('engine', 3, 160, (980, 640)),
    ('junction', 0, 124, (300, 2440)),
    ('medbay', None, 0, (480, 2200)),
    ('medbay', None, 0, (940, 2380)),
    ('command', 5, 294, (-640, 3334)),
    ('command', None, 0, (-560, 3560)),
    ('command', None, 0, (-560, 3108)),
    ('locker', 2, 224, (-600, 3990)),
]
LAMP = 96


def lamp_point(room, edge, along, inward=40):
    """The light in front of a lamp panel: the wall point `along` from its start corner, moved `inward`."""
    outline = room['outline']
    (x0, y0), (x1, y1) = outline[edge], outline[(edge + 1) % len(outline)]
    length = math.hypot(x1 - x0, y1 - y0)
    tx, ty = (x1 - x0) / length, (y1 - y0) / length
    return [round(x0 + tx * along - ty * inward), round(y0 + ty * along + tx * inward)]


def lamp_fit(room, edge, along):
    """Where a lamp panel goes so that its mount (the hull tile's u 64-160, v 48-240) lies on the hull's own picture
    there (lane KT): the hull wall starts its tile at the wall's left end and hangs from its top, so the panel's left
    side falls 64 into a tile and its top 48 under a tile's top. Returns (offset along the wall, bottom), as near the
    asked middle `along` and the old bottom 64 as the hull's tiles allow."""
    outline = room['outline']
    (x0, y0), (x1, y1) = outline[edge], outline[(edge + 1) % len(outline)]
    length = math.hypot(x1 - x0, y1 - y0)
    height = room['ceiling'] - room.get('floor', 0)
    # u at the panel's left side: length - offset - LAMP (plus the hull's own offset on that wall) == 64 (mod 256).
    wall = next((w for w in room.get('walls', []) if w['wall'] == edge and 'surface' in w), None)
    du, dv = (wall['surface'].get('offset', [0, 0]) if wall else [0, 0])
    lo = along - LAMP // 2
    lo += ((length - lo - LAMP + du - 64) % 256 + 128) % 256 - 128
    # v at the panel's top: height - (bottom + 192) == 48 (mod 256).
    bottom = 64 + ((height - 256 + dv - 48) % 256 + 128) % 256 - 128
    if bottom < 0:
        bottom += 256
    return round(lo), round(bottom)


def fit_lamps(rooms):
    """Cut the lamp panels into their walls (rooms() calls this after the hull is dressed)."""
    by_id = {r['id']: r for r in rooms}
    for key, edge, along, _ in LAMPS:
        if edge is None:
            continue
        room = by_id['room:' + key]
        wall = next((w for w in room.setdefault('walls', []) if w['wall'] == edge), None)
        if wall is None:
            wall = {'wall': edge}
            room['walls'].append(wall)
        lo, bottom = lamp_fit(room, edge, along)
        wall.setdefault('panels', []).append({'offset': lo, 'length': LAMP, 'bottom': bottom,
                                              'height': 192, 'surface': SURF['rack']})


def vent_platform(x, y, half=48):
    return {'outline': rect(x - half, y - half, x + half, y + half), 'rise': 4, 'surface': SURF['girder'],
            'top_surface': surf('hh_grate', 2 * half, 2 * half, fit=True), 'notes': 'Hive vent: the red rot light.'}


def objects():
    rooms_by_id = {r['id']: r for r in rooms()['rooms']}
    lights = []
    seen = {}
    for key, edge, along, (rx, ry) in LAMPS:
        n = seen.get(key, 0)
        seen[key] = n + 1
        suffix = '' if n == 0 else f'_{n + 1}'
        room = 'room:' + key
        if edge is not None:
            lo, bottom = lamp_fit(rooms_by_id[room], edge, along)
            lights.append({'id': f'light:{key}{suffix}_blue', 'room': room,
                           'at': lamp_point(rooms_by_id[room], edge, lo + LAMP // 2), 'height': bottom + 106,
                           'radius': 260, 'color': BLUE})
        lights.append({'id': f'light:{key}{suffix}_red', 'room': room, 'at': [rx, ry], 'height': 20,
                       'radius': {'command': 820, 'engine': 800, 'breach': 760, 'locker': 400, 'medbay': 540}.get(key, 560),
                       'color': RED, 'pulse': {'intensity': [0.6, 1], 'frequency': 0.4,
                                                               'phase': (len(lights) % 5) / 5}})
    # The return hatch's blue pilot and the armoury's two cast lamps are blue sources of their own.
    lights += [{'id': 'light:breach_blue', 'room': 'room:breach', 'at': [-64, -870], 'height': 210, 'radius': 600,
                'color': BLUE},
               {'id': 'light:armoury_blue', 'room': 'room:armoury', 'at': [-784, 2184], 'height': 150,
                'radius': 360, 'color': [40, 80, 200]},
               {'id': 'light:armoury_2_blue', 'room': 'room:armoury', 'at': [-784, 2392], 'height': 150,
                'radius': 360, 'color': [40, 80, 200]}]
    # The flesh welling in the Command Deck's crack and heaped on the Spine's east bank glows.
    lights += [{'id': 'light:crack_red', 'room': 'room:command', 'at': [470, 3020], 'height': 40, 'radius': 540,
                'color': RED, 'pulse': {'intensity': [0.6, 1], 'frequency': 0.35}}]
    lights += [{'id': f'light:spine_rot{k}_red', 'room': 'room:spine', 'at': [60, y], 'height': 150, 'radius': 420,
                'color': RED, 'pulse': {'intensity': [0.6, 1], 'frequency': 0.4, 'phase': k / 3}}
               for k, y in ((1, 410), (2, 1200), (3, 1770))]
    # The Spine's lamp columns on its west bank (a tunnel takes no lamp panels in its sides).
    lights += [{'id': f'light:spine_lamp{k}_blue', 'room': 'room:spine', 'at': [-120, y], 'height': 170,
                'radius': 300, 'color': BLUE} for k, y in ((1, 300), (2, 1320), (3, 1840))]
    # The drive core: its cracked top bleeds the hive's red, its girdle the ship's last cold light.
    lights += [{'id': 'light:core_red', 'room': 'room:engine', 'at': list(CORE), 'height': 700,
                'radius': 1000, 'color': RED, 'pulse': {'intensity': [0.55, 1], 'frequency': 0.3}},
               {'id': 'light:core_crack_red', 'room': 'room:engine', 'at': [CORE[0] + 300, CORE[1]], 'height': 280,
                'radius': 560, 'color': RED, 'pulse': {'intensity': [0.6, 1], 'frequency': 0.45}},
               {'id': 'light:cask_cryo', 'room': 'room:cryo', 'at': [-740, 1300], 'height': 64, 'radius': 320,
                'color': [235, 52, 36]},
               {'id': 'light:cask_locker', 'room': 'room:locker', 'at': [-600, 4090], 'height': 64, 'radius': 340,
                'color': [235, 52, 36]},
               {'id': 'light:core_blue', 'room': 'room:engine', 'at': [CORE[0] - 240, CORE[1] - 120],
                'height': 172, 'radius': 520, 'color': BLUE}]
    monsters = [
        {'id': 'monster:custodian', 'room': 'room:command', 'offset': [0, 0], 'monster': CUSTODIAN,
         'name': 'The Grafted Custodian', 'group': 40, 'hostile': True, 'leash': 700, 'facing': 's',
         'carries': 867},  # H-106: the Blaster Rifle, in his corpse (MM8's carried item)
        {'id': 'monster:drone_w', 'room': 'room:command', 'offset': [-420, 120], 'monster': DRONE, 'group': 41,
         'hostile': True},
        {'id': 'monster:drone_e', 'room': 'room:command', 'offset': [420, 120], 'monster': DRONE, 'group': 41,
         'hostile': True},
    ]
    spawns = [
        {'id': 'spawn:breach', 'room': 'room:breach', 'offset': [0, 120], 'slot': 2},
        {'id': 'spawn:hold', 'room': 'room:hold', 'offset': [0, 0], 'slot': 1},
        {'id': 'spawn:engine_a', 'room': 'room:engine', 'at': [450, 600], 'slot': 1},
        {'id': 'spawn:engine_b', 'room': 'room:engine', 'at': [1150, 1250], 'slot': 2},
        {'id': 'spawn:spine', 'room': 'room:spine', 'at': [0, 700], 'slot': 1},
        {'id': 'spawn:medbay', 'room': 'room:medbay', 'offset': [100, 0], 'slot': 1},
    ]
    chests = [
        {'id': 'chest:cryo', 'room': 'room:cryo', 'offset': [-68, 122], 'decoration': 'hh_breach_cache', 'facing': 180,
         'treasure_level': 5, 'random_items': 2, 'gold': 1000},
        {'id': 'chest:medbay', 'room': 'room:medbay', 'offset': [186, 24], 'decoration': 'hh_breach_cache', 'facing': 90,
         'treasure_level': 5, 'random_items': 3},
        {'id': 'chest:command', 'room': 'room:command', 'offset': [0, 560], 'decoration': 'hh_breach_cache', 'facing': 180,
         'treasure_level': 6, 'random_items': 4, 'gold': 4000},
        {'id': 'chest:locker', 'room': 'room:locker', 'at': [-760, 4060], 'decoration': 'hh_breach_cache',
         'facing': 135, 'treasure_level': 6, 'random_items': 2, 'gold': 2500},
        # H-105 (the user, 2026-11-27): the armoury's open weapon locker holds one Blaster Shotgun (11201), given once.
        {'id': 'chest:rack', 'room': 'room:armoury', 'at': [-1080, 2288], 'decoration': 'hh_weapon_locker',
         'facing': 's', 'random_items': 0, 'items': [11201]},
    ]
    doors = [{'id': 'door:locker', 'opening': 'open:locker_door', 'secret': True, 'surface': SURF['alloy'],
              'tile': True, 'notes': 'The Captain\'s Locker: an alloy panel in the deck\'s overgrown north-west side.'}]
    return {'format': 0, 'start': {'room': 'room:breach', 'at': [-32, -823], 'facing': 'n'},
            'lights': lights, 'monsters': monsters, 'spawns': spawns, 'chests': chests, 'doors': doors,
            'decorations': [
                {'id': 'deco:bridge_panel', 'room': 'room:command', 'offset': [-375, 340],
                 'decoration': 'hh_ancient_console', 'facing': 's'},
                # Revision: two ichor casks (Intellect in the Cryo Bay, Luck in the secret locker). Ids sort after
                # slice 1's (`x_`), so the BLV decoration numbers the tests use stay the same.
                {'id': 'deco:x_cask_cryo', 'room': 'room:cryo', 'at': [-704, 1340],
                 'decoration': 'hh_ichor_cask_intellect'},
                {'id': 'deco:x_cask_locker', 'room': 'room:locker', 'at': [-560, 4120],
                 'decoration': 'hh_ichor_cask_luck'},
            ],
            'sounds': [{'id': 'sound:derelict', 'room': 'room:engine', 'at': [900, 1100], 'height': 240,
                        'sound': 'hesper/hh_amb_derelict.wav', 'radius': 2650, 'inner_radius': 700, 'volume': 0.64}],
            'exits': [{'id': 'exit:door', 'room': 'room:breach', 'at': [-64, -928],
                       'surface': SURF['return_hatch'], 'to': 'exit:cinder'}]}


def wiring():
    ev = [
        {'id': 'evt:arrive', 'preset': 'text', 'trigger': 'load', 'once': True,
         'text': 'The Derelict: an Ancient ship the hive is eating. Its armoury is forward, past the junction.'},
        {'id': 'evt:exit', 'preset': 'exit', 'source': 'exit:door', 'title': 'Kreegfall'},
        {'id': 'evt:armoury', 'preset': 'script', 'trigger': 'step', 'source': 'room:armoury', 'once': True,
         # Lane VO: no text; the Lantern's Strip the Derelict line describes the armoury.
         'lua': 'Hesper.armouryReached()',
         'notes': 'Directive "Strip the Derelict" (reach the armoury).'},
        {'id': 'evt:custodian_dead', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'once': True,
         'condition': {'kills': {'group': 40}},
         # Lane VO: no text; the Lantern's line for the Custodian plays at its death.
         'effects': [{'lights_off': ['light:command_blue']}]},
    ]
    for c in ('cryo', 'medbay', 'command', 'locker'):
        ev.append({'id': f'evt:chest_{c}', 'preset': 'chest', 'source': f'chest:{c}', 'title': 'Chest'})
    ev.append({'id': 'evt:chest_rack', 'preset': 'chest', 'source': 'chest:rack', 'title': 'Cabinet'})
    ev.append({'id': 'evt:locker_door', 'preset': 'door', 'source': 'door:locker', 'title': 'Alloy panel'})
    for key, stat in (('cryo', 'intellect'), ('locker', 'luck')):
        ev.append({'id': f'evt:cask_{key}', 'preset': 'script', 'source': f'deco:x_cask_{key}',
                   'effects': [{'lua': f"Hesper.drinkCask('{stat}', {cog('deco:x_cask_' + key)})"}],
                   'notes': 'Lane K10\'s cask hook (+4 to the drinker, once; the drained row hh_ichor_cask after). '
                            'No title: the decoration row\'s hover names the cask.'})
    for e in ev:
        if e.get('lua') is None:
            e.pop('lua', None)
    return {'format': 0, 'events': ev}


if __name__ == '__main__':
    dump(os.path.join(HERE, 'rooms.yml'), rooms())
    dump(os.path.join(HERE, 'objects.yml'), objects())
    dump(os.path.join(HERE, 'wiring.yml'), wiring())
    print('wrote rooms.yml objects.yml wiring.yml')
