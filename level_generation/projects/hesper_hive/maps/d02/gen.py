#!/usr/bin/env python3
"""D02 The Kennels (hh_d02.blv): writes rooms.yml, objects.yml, wiring.yml of this Studio project.

Generated files: change this script, then run it, `oymap fmt` and `oymap validate`.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from common import hive_button, button_light  # noqa: E402
from common import (ROOM_AMBIENT, opening_finishes, exit_frame, ngon, rect, surf, dump,  # noqa: E402
                    hive_walls, cone_ribs)
from kit import rib_vault  # noqa: E402

# Hesper face art; each repeat is measured in native map units.
SURF = {
    'flesh': surf('hh_fleshwl', 256, 256),
    'chitin': surf('hh_chitpan', 256, 256),
    'chitin_red': surf('hh_bone', 256, 256),
    'membrane': surf('hh_bone', 256, 256),
    'floor_tri': surf('hh_chitfl', 256, 256),
    'floor_crust': surf('hh_basraw', 256, 256),
    'floor_hex': surf('hh_obsflr', 256, 256),
    'straw': surf('hh_fleshfl', 256, 256),
    'ceiling': surf('hh_basraw', 256, 256),
    'trim': surf('hh_chitgir', 256, 64),
    'trim_tile': surf('hh_chitgir', 256, 64),
    'door': surf('hh_iris', 256, 256, fit=True),
    'cage_door': surf('hh_bone', 256, 256),
    'jaw_gate': surf('hh_jawdoor', 256, 256, fit=True),
    'flesh_calm': surf('hh_fleshcm', 256, 256),
    'basalt': surf('hh_basraw', 256, 256),
    'bone': surf('hh_bone', 256, 256),
}

F0 = 0
WALK = 288            # overseer walkway floor (cage roofs at 256)
HALL = rect(-384, -608, 384, 2560)
CAGE_Y = (256, 832, 1408, 1984)
CAGE = 448
PEN_R = 640
PEN_A = round(PEN_R * math.cos(math.pi / 12))
PEN_C = (0, 2592 + PEN_A)
# Revision (REVISION_D01_D03.md): the second cage on each side is twice as deep (the Hellmaws'), every cage has its
# back corners chamfered and a bed of bone and straw at the back; the alpha's rock in the pen; Vharg's Stash.
CHAMFER = 96
ROCK_C = (0, PEN_C[1] + 300)
STASH = rect(768, 672, 1152, 1024)
CROSSING = rect(-384, 1248, 384, 1376)


# Fire bowls (decoration lights): between the cages, flanking the jaw gate, in the entry, side rooms and pen.
# Lane BZ (2026-11-28): hall_w1/e1 stood in the third cages' doorways, entry_e before the feed door and
# quarters before the stash door; moved clear (tests/deco_clearance.py).
BOWLS = [('hall_w1', 'room:hall', [-254, 1384]), ('hall_w2', 'room:hall', [-294, 1920]),
         ('hall_e0', 'room:hall', [294, 768]), ('hall_e1', 'room:hall', [254, 1384]),
         ('hall_sw', 'room:hall', [-294, 192]),
         ('hall_se', 'room:hall', [294, 192]),
         ('gate_w', 'room:hall', [-262, 2380]), ('gate_e', 'room:hall', [262, 2380]),
         ('entry_w', 'room:entry', [-500, -1010]), ('entry_e', 'room:entry', [-246, -722]),
         ('feed', 'room:feed', [1730, -740]), ('quarters', 'room:quarters', [862, 216]),
         ('pen_s', 'room:pen', [330, 2800]), ('pen_n', 'room:pen', [330, 3560]),
         ('walk_w', 'room:walk_w', [-590, 2480]), ('walk_e', 'room:walk_e', [590, 2480])]


# Ember pits in the floor: before the jaw gate (it glows from below, as in the painting) and in the feed store.
PITS = {'gate': ('room:hall', 0, 2250, 96), 'feed': ('room:feed', 700, -860, 48)}


def cage_depth(i):
    return 2 * CAGE - 256 if i == 1 else CAGE


def cage_back(side, i):
    """The x of a cage's back wall."""
    return -416 - cage_depth(i) if side == 'w' else 416 + cage_depth(i)


def cage_vent(c):
    """The ember vent in front of a cage's bed: x, y of its middle."""
    side, i = c[0], int(c[1]) - 1
    sgn = -1 if side == 'w' else 1
    return cage_back(side, i) - sgn * 264, CAGE_Y[i] + CAGE // 2


def cage_bed(side, i):
    """A bed of bone and straw against a cage's back wall, clear of its chamfers."""
    y0, back = CAGE_Y[i], cage_back(side, i)
    if side == 'w':
        return rect(back + 32, y0 + 72, back + 208, y0 + CAGE - 72)
    return rect(back - 208, y0 + 72, back - 32, y0 + CAGE - 72)


def ember_vent(x, y, half=48):
    return {'outline': rect(x - half, y - half, x + half, y + half), 'rise': 6, 'surface': SURF['trim'],
            'top_surface': surf('hh_grate', 2 * half, 2 * half, fit=True), 'notes': 'Ember vent: the light here.'}


def cage(side, i):
    """Six corners: the two at the back chamfered."""
    y0, y1, c = CAGE_Y[i], CAGE_Y[i] + CAGE, CHAMFER
    b = cage_back(side, i)
    if side == 'w':
        return [[b + c, y0], [-416, y0], [-416, y1], [b + c, y1], [b, y1 - c], [b, y0 + c]]
    return [[416, y0], [b - c, y0], [b, y0 + c], [b, y1 - c], [b - c, y1], [416, y1]]


def rooms():
    rs = [
        {'id': 'room:entry', 'name': 'Kennel Gate', 'outline': rect(-672, -1088, 384, -640), 'floor': F0,
         'ceiling': 384, 'theme': 'theme:chitin', 'notes': 'Arrival; the exit to Cinder Reach is the south door.'},
        {'id': 'room:stair', 'name': 'Overseer Stair', 'outline': rect(-672, -608, -416, 96), 'floor': F0,
         'slope': {'to': WALK, 'toward': 'n', 'steps': 18}, 'ceiling': 640, 'theme': 'theme:chitin',
         'notes': 'Eighteen 16-high steps up to the west walkway.'},
        {'id': 'room:hall', 'name': 'Cage Hall', 'outline': HALL, 'floor': F0, 'ceiling': 704,
         'theme': 'theme:hall',
         'platforms': [
             {'id': 'platform:bridge', 'outline': rect(-384, 2304, 384, 2560), 'base': 256, 'rise': 32,
              'surface': SURF['chitin'], 'top_surface': SURF['floor_tri'], 'bottom_surface': SURF['chitin'],
              'notes': 'The overseers\' crossing over the jaw gate, joining the two walkways.'},
             {'id': 'platform:crossing', 'outline': CROSSING, 'base': 256, 'rise': 32,
              'surface': SURF['chitin'], 'top_surface': SURF['floor_tri'], 'bottom_surface': SURF['bone'],
              'notes': 'Revision: a second overseers\' crossing at mid-hall (a loop, a firing position).'},
             ember_vent(0, PITS['gate'][2], PITS['gate'][3]),
             {'outline': rect(-360, 600, -264, 760), 'rise': 48, 'surface': SURF['chitin'],
              'top_surface': SURF['floor_crust'], 'notes': 'Feeding trough.'},
             {'outline': rect(264, 1700, 360, 1860), 'rise': 48, 'surface': SURF['chitin'],
              'top_surface': SURF['floor_crust'], 'notes': 'Feeding trough.'},
         ],
         'notes': 'The long hall between two rows of bone cages, under the overseer walkways.'},
        {'id': 'room:walk_w', 'name': 'West Walkway', 'outline': rect(-672, 128, -416, 2560), 'floor': WALK,
         'ceiling': 704, 'theme': 'theme:chitin',
         'parapets': [{'path': [[-424, 136], [-424, 2296]], 'height': 48, 'thickness': 16,
                       'surface': SURF['bone']}]},
        {'id': 'room:walk_e', 'name': 'East Walkway', 'outline': rect(416, 128, 672, 2560), 'floor': WALK,
         'ceiling': 704, 'theme': 'theme:chitin',
         'parapets': [{'path': [[424, 136], [424, 2296]], 'height': 48, 'thickness': 16,
                       'surface': SURF['bone']}]},
        {'id': 'room:pen', 'name': "Alpha's Pen", 'outline': ngon(PEN_C, PEN_R, 12), 'floor': F0,
         'ceiling': 448, 'theme': 'theme:hall',
         'ceiling_levels': [{'outline': ngon(PEN_C, PEN_R - 64, 12), 'ceiling': 640, 'top_scale': 0.4}],
         'rough': {'step': 128, 'depth': 32},
         'platforms': [ember_vent(PEN_C[0], PEN_C[1] - 300, 64),
                       {'outline': ngon(ROCK_C, 272, 8), 'rise': 48, 'surface': surf('hh_lavacrt', 256, 256),
                        'top_surface': SURF['floor_crust']},
                       {'id': 'platform:alpha_rock', 'outline': ngon(ROCK_C, 224, 8), 'base': 48, 'rise': 48,
                        'surface': SURF['basalt'], 'top_surface': SURF['straw']}],
         'notes': 'A den, not a room: rough walls; Three-Jaws lies on the alpha\'s rock at the north side.'},
        {'id': 'room:quarters', 'name': "Kennelmaster's Den", 'outline': rect(704, 128, 1216, 640),
         'floor': WALK, 'ceiling': 576, 'theme': 'theme:chitin', 'notes': 'Off the east walkway; a chest. Its north wall hides Vharg\'s Stash.'},
        {'id': 'room:stash', 'name': "Vharg's Stash", 'outline': STASH, 'floor': WALK, 'ceiling': 576,
         'theme': 'theme:chitin', 'notes': 'Secret, behind the den\'s north wall: the Accuracy cask, a cage.'},
        {'id': 'room:feed', 'name': 'Feed Store', 'outline': rect(416, -1568, 1856, -640), 'floor': F0,
         'ceiling': 320, 'theme': 'theme:hall',
         'platforms': [{'outline': rect(560, -1056, 880, -960), 'rise': 64, 'surface': SURF['chitin'],
                        'top_surface': SURF['floor_crust'], 'notes': 'Meat trough.'},
                       ember_vent(PITS['feed'][1], PITS['feed'][2], PITS['feed'][3])],
         'notes': 'Carcasses for the hounds; drudges on feeding duty.'},
    ]
    for side in ('w', 'e'):
        for i in range(4):
            rs.append({'id': f'room:cage_{side}{i + 1}', 'name': 'Bone cage', 'outline': cage(side, i),
                       'floor': F0, 'ceiling': 256, 'theme': 'theme:cage',
                       'platforms': [ember_vent(*cage_vent(f'{side}{i + 1}')),
                                     {'outline': cage_bed(side, i), 'rise': 48, 'surface': SURF['bone'],
                                      'top_surface': SURF['straw'], 'notes': 'Bed of bone and straw.'}]})
    themes = [
        {'id': 'theme:hall', 'wall': SURF['flesh'], 'floor': SURF['floor_tri'], 'ceiling': SURF['ceiling'],
         'bands': [{'height': 96, 'surface': SURF['chitin_red']}], 'reveal': SURF['trim'], 'door': SURF['door']},
        {'id': 'theme:chitin', 'wall': SURF['chitin'], 'floor': SURF['floor_tri'], 'ceiling': SURF['membrane'],
         'reveal': SURF['trim'], 'door': SURF['door']},
        {'id': 'theme:cage', 'wall': SURF['membrane'], 'floor': SURF['straw'], 'ceiling': SURF['chitin'],
         'reveal': SURF['trim'], 'door': SURF['cage_door']},
    ]
    ops = [
        op('open:entry_hall', 'room:entry', 'room:hall', 256, 256),
        op('open:entry_stair', 'room:entry', 'room:stair', 192, 256),
        op('open:stair_walk', 'room:stair', 'room:walk_w', 192, 256),
        dict(op('open:walk_w_hall', 'room:walk_w', 'room:hall', 'full', 'full')),
        dict(op('open:walk_e_hall', 'room:walk_e', 'room:hall', 'full', 'full')),
        op('open:hall_pen', 'room:hall', 'room:pen', 288, 256),
        op('open:walk_e_quarters', 'room:walk_e', 'room:quarters', 160, 256),
        op('open:entry_feed', 'room:entry', 'room:feed', 192, 256),
        op('open:quarters_stash', 'room:quarters', 'room:stash', 160, 224),
    ]
    for side in ('w', 'e'):
        for i in range(4):
            ops.append(op(f'open:cage_{side}{i + 1}', 'room:hall', f'room:cage_{side}{i + 1}', 288, 224))
    opening_finishes(rs, themes, ops, SURF['floor_tri'], 32)
    exit_frame(next(r for r in rs if r['id'] == 'room:entry'), 'south',
               surf('hh_basblk', 256, 256), {**SURF['trim'], 'offset': [16, 24]}, width=256, jamb_width=16)
    form(rs)
    retheme(themes)
    return {'format': 0, 'themes': themes, 'defaults': {'theme': 'theme:hall', 'ambient': ROOM_AMBIENT},
            'rooms': rs, 'openings': ops}


# ---------------------------------------------------------------- round 4: surfaces and form
def form(rs):
    """CALIBRATION.md round 4: the Hive pattern on every level-floored room (chitin pilasters, calm flesh between,
    basalt foot, chitin frieze); the cages get close bone bars; bone rib arches span the cage hall under a raised
    vault; the pen's cone gets ribs."""
    by = {r['id']: r for r in rs}
    for key in ('entry', 'hall', 'walk_w', 'walk_e', 'feed', 'stash'):
        hive_walls(by['room:' + key], SURF['chitin'], SURF['trim'], ribs=SURF['bone'])
    # The den's north wall (edge 2) stays plain: the stash's secret door is the wall itself.
    hive_walls(by['room:quarters'], SURF['chitin'], SURF['trim'], ribs=SURF['bone'], skip=(2,))
    by['room:stair']['theme'] = 'theme:stair'
    for key in ('walk_w', 'walk_e'):
        # The walkways ride above the hall's fires and catch their glow: a little less dark than the rooms.
        by['room:' + key].update(theme='theme:walk', ambient=12)
    # K5's open item (60 % calm flesh): closer pilasters and wider bone ribs bring the flesh under 45 %.
    hive_walls(by['room:stair'], SURF['chitin'], SURF['trim'], spacing=176, width=80, ribs=SURF['bone'],
               rib_width=64, full=True)
    for side in ('w', 'e'):
        for i in range(4):
            hive_walls(by[f'room:cage_{side}{i + 1}'], SURF['bone'], SURF['trim'], spacing=112, width=40,
                       frieze_height=32)
    hall = by['room:hall']
    # Revision: a rib vault to 960 over x -256..256 (kit), bone arches every 384 springing from the walkway
    # parapets (48 over the walkway floor) up and over; none over the two crossings.
    rib_vault(hall, 256, range(-416, 2240, 384), axis='y', gap=128, scale=0.6, width=48, depth=40,
              spring=704 - WALK - 48)
    by['room:pen']['beams'] = cone_ribs(PEN_C, PEN_R - 64, 12, 448, 640, 0.4, SURF['bone'], width=44, depth=36)
    # Rough walls take no panels: the pen's texture mix comes from its theme's bands (basalt, chitin, flesh).
    by['room:pen']['theme'] = 'theme:pen'


def retheme(themes):
    """Round 4 surfaces: calm flesh on the large walls, basalt at the foot, chitin and bone as the structure."""
    by = {t['id']: t for t in themes}
    by['theme:hall'].update(wall=SURF['flesh_calm'], bands=[{'height': 96, 'surface': SURF['basalt']}])
    by['theme:chitin'].update(wall=SURF['flesh_calm'], ceiling=SURF['basalt'],
                              bands=[{'height': 96, 'surface': SURF['basalt']}])
    by['theme:cage'].update(wall=SURF['flesh_calm'], bands=[{'height': 48, 'surface': SURF['basalt']}])
    themes.append({'id': 'theme:walk', 'wall': SURF['flesh_calm'], 'floor': SURF['straw'],
                   'ceiling': SURF['flesh_calm'],
                   'bands': [{'height': 96, 'surface': SURF['basalt']}], 'reveal': SURF['trim'], 'door': SURF['door']})
    themes.append({'id': 'theme:pen', 'wall': SURF['flesh_calm'], 'floor': SURF['floor_tri'],
                   'ceiling': SURF['ceiling'], 'reveal': SURF['trim'], 'door': SURF['door'],
                   'bands': [{'height': 112, 'surface': SURF['basalt']}, {'height': 304, 'surface': SURF['chitin']}]})
    themes.append({'id': 'theme:stair', 'wall': SURF['flesh_calm'], 'floor': SURF['floor_tri'],
                   'ceiling': SURF['basalt'], 'reveal': SURF['trim'], 'door': SURF['door']})


def op(i, a, b, w, h):
    return {'id': i, 'from': a, 'to': b, 'width': w, 'height': h}


HOUND = 'HH Hound B'                                     # lane W monsters.yml rows
VHARG = 'HH Kennelmaster Vharg'
JAWS = 'HH Three-Jaws'
CAGES = [f'{s}{i + 1}' for s in ('w', 'e') for i in range(4)]


# Revision: two ichor casks (Endurance by the feed trough, Accuracy in the secret stash).
CASKS = [{'id': 'deco:x_cask_endurance', 'room': 'room:feed', 'at': [720, -1140], 'facing': 90,
          'decoration': 'hh_ichor_cask_endurance'},
         {'id': 'deco:x_cask_accuracy', 'room': 'room:stash', 'at': [850, 940], 'facing': 270,
          'decoration': 'hh_ichor_cask_accuracy'}]


def cog(key):
    """A decoration's number in the built map: the build numbers the decorations by id."""
    return sorted(d['id'] for d in objects()['decorations']).index(key)


def objects():
    doors = [{'id': f'door:cage_{c}', 'opening': f'open:cage_{c}', 'kind': 'hinged',
              'hinge': 'left', 'swing': 100, 'speed': 160, 'surface': SURF['cage_door']} for c in CAGES]
    doors += [{'id': 'door:jaw', 'opening': 'open:hall_pen', 'kind': 'slide_up', 'leaves': 2, 'speed': 96,
               'surface': SURF['jaw_gate'], 'notes': 'The jaw gate: the halves part up and down.'},
              {'id': 'door:quarters', 'opening': 'open:walk_e_quarters'},
              {'id': 'door:stash', 'opening': 'open:quarters_stash', 'secret': True, 'surface': SURF['flesh_calm'],
               'tile': True, 'notes': 'D02\'s secret: the den\'s plain north wall.'},
              {'id': 'door:feed', 'opening': 'open:entry_feed'}]
    # Round 3: every light has a source. Each cage glows from an ember vent at its back (the painting's fire
    # behind the bars); bowls stand between the cages, flank the jaw gate and light the side rooms.
    lights = [
        {'id': 'light:pen', 'room': 'room:pen', 'offset': [0, -300], 'height': 40, 'radius': 700,
         'color': [255, 80, 30], 'pulse': {'intensity': [0.5, 1], 'frequency': 0.35},
         'notes': 'The den\'s ember pit behind the gate (the pen floor vent).'},
    ]
    for key, (room, x, y, _) in PITS.items():
        lights.append({'id': f'light:pit_{key}', 'room': room, 'at': [x, y], 'height': 20, 'radius': 560,
                       'color': [255, 90, 28]})
    for c in CAGES:
        x, y = cage_vent(c)
        lights.append({'id': f'light:cage_{c}', 'room': f'room:cage_{c}', 'at': [x, y], 'height': 24,
                       'radius': 420, 'color': [255, 84, 26]})
    monsters = []
    for c in CAGES:
        monsters.append({'id': f'monster:hound_{c}', 'room': f'room:cage_{c}', 'monster': HOUND, 'group': 30,
                         'hostile': True, 'facing': 'e' if c[0] == 'w' else 'w'})
    monsters += [
        {'id': 'monster:vharg', 'room': 'room:walk_e', 'offset': [0, 900], 'monster': VHARG,
         'name': 'Kennelmaster Vharg', 'group': 31, 'hostile': True, 'leash': 900, 'facing': 's'},
        {'id': 'monster:three_jaws', 'room': 'room:pen', 'at': list(ROCK_C), 'monster': JAWS,
         'name': 'Three-Jaws', 'group': 32, 'hostile': True, 'facing': 's'},
    ]
    spawns = [
        {'id': 'spawn:entry', 'room': 'room:entry', 'offset': [200, 120], 'slot': 2},
        {'id': 'spawn:feed', 'room': 'room:feed', 'at': [720, -804], 'slot': 2},
        {'id': 'spawn:hall_s', 'room': 'room:hall', 'offset': [0, -500], 'slot': 1},
        {'id': 'spawn:walk_w', 'room': 'room:walk_w', 'offset': [0, 400], 'slot': 2},
    ]
    chests = [
        {'id': 'chest:feed', 'room': 'room:feed', 'at': [858, -744], 'decoration': 'hh_spoils_cage', 'facing': 90,
         'treasure_level': 5, 'random_items': 2, 'gold': 1200},
        {'id': 'chest:quarters', 'room': 'room:quarters', 'offset': [120, 140], 'decoration': 'hh_spoils_cage', 'facing': 90,
         'treasure_level': 5, 'random_items': 3, 'gold': 2000},
        {'id': 'chest:cage', 'room': 'room:cage_e4', 'offset': [90, 118], 'decoration': 'hh_spoils_cage',
         'facing': 90, 'treasure_level': 5, 'random_items': 2},
        {'id': 'chest:pen', 'room': 'room:pen', 'at': [300, ROCK_C[1] - 160], 'decoration': 'hh_spoils_cage',
         'facing': 180, 'treasure_level': 6, 'random_items': 4, 'gold': 5000},
        {'id': 'chest:stash', 'room': 'room:stash', 'at': [1060, 930], 'decoration': 'hh_spoils_cage',
         'facing': 270, 'treasure_level': 6, 'random_items': 3, 'gold': 2500},
    ]
    # Lane BT: the Hive button's light (the button's middle is (672, 1678) on the walkway's east wall, between a
    # chitin panel and a bone rib).
    lights.append(button_light('switch:lever', 'room:walk_e', [624, 1678], 120))
    return {'format': 0, 'start': {'room': 'room:entry', 'offset': [-160, -200], 'facing': 'n'},
            'doors': doors, 'lights': lights, 'monsters': monsters, 'spawns': spawns, 'chests': chests,
            'switches': [hive_button(id='switch:lever', room='room:walk_e', wall='east', along=0.6373, height=120)],
            'decorations': [
                {'id': 'deco:den', 'room': 'room:pen', 'at': [-292, 3198], 'facing': 0,
                 'decoration': 'hh_bone_kennel'},
                {'id': 'deco:skull', 'room': 'room:feed', 'at': [1392, -1104], 'facing': 8,
                 'decoration': 'hh_beast_skull'},
                {'id': 'deco:brazier', 'room': 'room:hall', 'at': [-282, -284], 'decoration': 'hh_horn_fire_bowl'},
            ] + [{'id': f'deco:fire_{key}', 'room': room, 'at': at, 'decoration': 'hh_horn_fire_bowl'}
                 for key, room, at in BOWLS] + CASKS + [
                {'id': 'deco:x_fire_stash', 'room': 'room:stash', 'at': [1080, 740], 'decoration': 'hh_horn_fire_bowl'},
            ],
            'sounds': [{'id': 'sound:kennel', 'room': 'room:hall', 'at': [185, 1450], 'height': 160,
                        'sound': 'hesper/hh_amb_kennel.wav', 'radius': 3300, 'inner_radius': 700, 'volume': 0.64}],
            'exits': [{'id': 'exit:door', 'room': 'room:entry', 'wall': 'south', 'size': [256, 256], 'surface': SURF['jaw_gate'], 'to': 'exit:cinder'}]}


def wiring():
    cages = [f'door:cage_{c}' for c in CAGES]
    ev = [
        {'id': 'evt:arrive', 'preset': 'text', 'trigger': 'load', 'once': True,
         'text': 'The Kennels. Kennelmaster Vharg keeps the hounds caged; the alpha, Three-Jaws, is penned at '
                 'the far end.'},
        {'id': 'evt:exit', 'preset': 'exit', 'source': 'exit:door', 'title': 'Cinder Reach'},
        {'id': 'evt:release', 'preset': 'switch', 'trigger': 'step', 'source': 'room:hall', 'once': True,
         'condition': {'not': {'kills': {'group': 31}}}, 'opens': cages,
         'text': 'Vharg slams the cage button. Every cage swings open!',
         'notes': 'Vharg pushes the cage button when the party walks into the cage hall (while he lives).'},
        {'id': 'evt:lever', 'preset': 'switch', 'source': 'switch:lever', 'title': 'Cage button',
         'opens': cages, 'text': 'The cages are open.'},
        {'id': 'evt:jaw_gate', 'preset': 'text', 'source': 'door:jaw', 'title': 'Jaw gate',
         'text': 'Barred from the pen side. Something big breathes behind it.'},
        {'id': 'evt:alpha', 'preset': 'switch', 'trigger': 'timer', 'every': 2, 'once': True,
         'condition': {'all': [{'kills': {'group': 30}}, {'kills': {'group': 31}}]}, 'opens': ['door:jaw'],
         'text': 'The jaw gate grinds open. Three-Jaws comes out.'},
        {'id': 'evt:jaws_dead', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'once': True,
         'condition': {'kills': {'group': 32}},
         # Lane VO: no text; the Lantern's Empty the Kennels line says it.
         'effects': [{'lua': '-- the Lantern speaks (Empty the Kennels)'}],
         'notes': 'Empty the Kennels completes by itself (lane W kill hook).'},
        {'id': 'evt:quarters_door', 'preset': 'door', 'source': 'door:quarters', 'title': 'Door'},
        {'id': 'evt:feed_door', 'preset': 'door', 'source': 'door:feed', 'title': 'Door'},
        {'id': 'evt:stash_door', 'preset': 'door', 'source': 'door:stash', 'title': 'Wall'},
    ]
    for c in ('feed', 'quarters', 'cage', 'pen', 'stash'):
        ev.append({'id': f'evt:chest_{c}', 'preset': 'chest', 'source': f'chest:{c}', 'title': 'Chest'})
    for stat in ('endurance', 'accuracy'):
        ev.append({'id': f'evt:cask_{stat}', 'preset': 'script', 'source': f'deco:x_cask_{stat}',
                   'effects': [{'lua': f"Hesper.drinkCask('{stat}', {cog('deco:x_cask_' + stat)})"}],
                   'notes': 'Lane K10\'s cask hook (+4 to the drinker, once); no title: the decoration\'s hover '
                            'shows known/drained.'})
    for e in ev:
        if e.get('lua') is None:
            e.pop('lua', None)
    return {'format': 0, 'events': ev}


if __name__ == '__main__':
    dump(os.path.join(HERE, 'rooms.yml'), rooms())
    dump(os.path.join(HERE, 'objects.yml'), objects())
    dump(os.path.join(HERE, 'wiring.yml'), wiring())
    print('wrote rooms.yml objects.yml wiring.yml')
