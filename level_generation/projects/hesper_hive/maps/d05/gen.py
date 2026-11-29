#!/usr/bin/env python3
"""Build the Hall of Sins Studio project. The nave, chapels and gallery stairs share a single altar sightline."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import ROOM_AMBIENT, opening_finishes, exit_frame, dump, ngon, rect, surf, hive_walls


CHITIN = surf('hh_chitpan', 256, 256)
TILE = surf('hh_chitfl', 256, 256)
STONE = surf('hh_basblk', 256, 256)
OBSIDIAN = surf('hh_obsflr', 256, 256)
TRIM = surf('hh_chitgir', 256, 64)
SKIN = surf('hh_fleshwl', 256, 256)
BONE = surf('hh_bone', 256, 256)
CALM = surf('hh_fleshcm', 256, 256)

STATIONS = (480, 1344, 2208, 3072)
HEART = [0, 4336]
WARD_BIT = 120005


def room(key, name, outline, floor=0, ceiling=384, theme='stone', **details):
    return dict(id='room:' + key, name=name, outline=outline, floor=floor, ceiling=ceiling,
                theme='theme:' + theme, **details)


def opening(a, b, width=256, height=288, **details):
    return dict(id=f'open:{a}_{b}', **{'from': 'room:' + a}, to='room:' + b, width=width, height=height, **details)


def nave():
    # The paired basalt piers curve towards the centreline in three raking ribs, beneath crossed chitin vaults.
    plinths, ribs = [], []
    for y in STATIONS:
        for side in (-1, 1):
            x = side * 412
            plinths.append({'at': [x, y], 'size': [192, 224], 'top_size': [106, 144], 'rise': 188,
                            'surface': CHITIN, 'top_surface': OBSIDIAN})
            plinths.append({'at': [x, y], 'size': [106, 144], 'top_size': [78, 108], 'base': 188,
                            'rise': 638, 'surface': STONE, 'top_surface': STONE})
            profile = [(x, 796), (side * 284, 916), (side * 138, 1032), (0, 1104)]
            for j, ((x0, low), (x1, high)) in enumerate(zip(profile, profile[1:])):
                ribs.append({'path': [[x0, y], [x1, y]], 'width': [108, 82, 58][j], 'depth': 100,
                             'bottom': low, 'bottom_end': high, 'surface': STONE if j == 0 else CHITIN})
    return room('nave', 'Nave of the First Ward', rect(-576, 0, 576, 3552), ceiling=1328, theme='nave',
                platforms=plinths, beams=ribs)


def form(rs, themes):
    """Round 4 (CALIBRATION.md): the calm flesh membrane between chitin pilasters and bone ribs, dressed basalt at
    the foot, a chitin frieze; a pointed vault over the nave. The busy hh_fleshwl stays only as an accent."""
    by_theme = {t['id']: t for t in themes}
    crust = surf('hh_lavacrt', 256, 256)
    by_theme['theme:nave'].update(wall=CALM, ceiling=CALM, bands=[{'height': 40, 'surface': crust},
                                                                  {'height': 160, 'surface': STONE}])
    by_theme['theme:flesh'].update(wall=CALM, bands=[{'height': 96, 'surface': STONE}])
    by_theme['theme:bone'].update(wall=CALM, ceiling=CALM, bands=[{'height': 96, 'surface': STONE}])
    by_theme['theme:stone'].update(wall=CALM, bands=[{'height': 96, 'surface': OBSIDIAN}])
    # Lane KD: a raw basalt foot on the stairs' walls keeps the membrane under 45 % of their wall area (K5's list).
    themes.append({'id': 'theme:stair', 'wall': CALM, 'floor': OBSIDIAN, 'ceiling': CHITIN, 'reveal': TRIM,
                   'door': surf('hh_iris', 256, 256, fit=True),
                   'bands': [{'height': 128, 'surface': surf('hh_basraw', 256, 256)}]})
    for r in rs:
        if 'slope' in r:
            r['theme'] = 'theme:stair'
            short = r['id'] == 'room:altar_steps'
            # Lane KD2: skin ribs (wider) between the basalt pilasters, so the calm membrane stays under 45 %.
            hive_walls(r, STONE, TRIM, spacing=256 if short else 160, width=152 if short else 72, ribs=SKIN,
                       rib_width=64 if short else 72, full=True)
        elif r['id'] == 'room:entry':
            hive_walls(r, CHITIN, TRIM, spacing=128, width=56, ribs=BONE, frieze_height=64)
        elif r['theme'] == 'theme:bone':
            hive_walls(r, BONE, TRIM, spacing=192, width=64)
        elif r['theme'] == 'theme:stone':
            hive_walls(r, STONE, TRIM, spacing=288, width=96, ribs=SKIN, rib_width=48)
        elif r['id'] == 'room:altar':
            hive_walls(r, CHITIN, TRIM, spacing=288, width=96, ribs=BONE, rib_width=56, frieze_height=64)
        else:
            hive_walls(r, CHITIN, TRIM, spacing=288, width=72, ribs=SKIN, rib_width=48, frieze_height=64)
    # The altar lies darker than the halls round it, so the Ward's own light carries it.
    next(r for r in rs if r['id'] == 'room:altar')['ambient'] = 26
    # The galleries ride above the nave's fires and catch their glow: a little less dark than the halls.
    for r in rs:
        if r['floor'] in (384, 768) and 'slope' not in r and r['theme'] == 'theme:stone':
            r['ambient'] = 12
    nave = next(r for r in rs if r['id'] == 'room:nave')
    nave['ceiling_levels'] = [{'outline': rect(-448, 96, 448, 3456), 'ceiling': 1560, 'top_scale': 0.12}]


def architecture():
    rs = [
        room('entry', 'Ziggurat Gate', ngon((0, -1836), 360, 8), ceiling=448),
        room('narthex', 'Narthex of Horns', rect(-1024, -1472, 1024, -960), ceiling=484),
        room('procession', 'Processional Door', rect(-432, -928, 432, -32), ceiling=610, theme='nave'),
        nave(),
        room('altar_steps', 'The Twelve Steps', rect(-380, 3584, 380, 3840), ceiling=1168, theme='nave',
             slope={'to': 192, 'toward': 'n', 'steps': 12}),
        room('altar', 'Altar of the High Pyre', rect(-576, 3872, 576, 4832), 192, 1328, 'nave',
             ceiling_levels=[{'ceiling': 1512, 'top_scale': 0.35}],
             platforms=[{'id': 'platform:beam', 'outline': ngon(tuple(HEART), 18, 6), 'base': 300,
                         'rise': 834, 'solid': False, 'surface': surf('hh_wardray', 128, 256),
                         'top_surface': surf('hh_wardray', 128, 256)}]),
        room('apse', 'Apse of the Burned', rect(-576, 4864, 576, 5352), 192, 704, 'bone', ambient=10),
        room('reliquary', 'Pyre Reliquary', rect(-320, 5384, 320, 5976), 192, 576, 'stone'),
    ]
    ops = [opening('entry', 'narthex', 208), opening('narthex', 'procession', 384, 352),
           opening('procession', 'nave', 512, 512), opening('nave', 'altar_steps', 'full', 1072),
           opening('altar_steps', 'altar', 'full', 960), opening('altar', 'apse', 256, 352),
           opening('apse', 'reliquary', 224)]
    for side, sign in [('west', -1), ('east', 1)]:
        def bay_rect(x0, y0, x1, y1):
            return rect(min(sign*x0, sign*x1), y0, max(sign*x0, sign*x1), y1)

        lower_stair = side + '_first_stair'
        upper_stair = side + '_second_stair'
        passage = side + '_passage'
        landing = side + '_landing'
        rs.extend([
            room(lower_stair, side.title() + ' Processional Stair', bay_rect(608, -928, 1008, -32), ceiling=704,
                 slope={'to': 384, 'toward': 'n', 'steps': 24}),
            room(upper_stair, side.title() + ' High Stair', bay_rect(608, 3584, 1008, 4480), 384, 1088,
                 slope={'to': 768, 'toward': 's', 'steps': 24}),
            room(passage, side.title() + ' Choir Passage', bay_rect(1040, 1792, 1408, 4480), 384, 704, 'flesh'),
            room(landing, side.title() + ' Choir Landing', bay_rect(608, 4512, 1408, 4864), 384, 768),
        ])
        ops += [opening('narthex', lower_stair), opening(passage, landing), opening(landing, upper_stair)]
        for level, base in enumerate((0, 384, 768)):
            ids = [f'{side}_{bay}_{level}' for bay in ('south','north')]
            names = ([('Chapel of Embers', 'Chapel of Ash'), ('Lower Choir', 'Fire Gallery'),
                      ('Upper Choir', 'Pyre Gallery')] if side == 'west' else
                     [('Ossuary', 'Pyre Cells'), ('Watch Gallery', 'Offering Gallery'),
                      ('Upper Watch', 'High Gallery')])[level]
            for key, name, (south, north) in zip(ids, names, [(0, 1760), (1792, 3552)]):
                details = {}
                if level:
                    parapet_x = sign*618
                    details['parapets'] = [{'path': [[parapet_x, south + 16], [parapet_x, north - 16]],
                                            'height': 52, 'thickness': 12, 'surface': TRIM}]
                rs.append(room(key, name, bay_rect(608, south, 1008, north), base, base + 336,
                               'flesh' if level == 0 else 'stone', **details))
                ops.append(opening('nave', key, 'full' if level else 288, 'full' if level else 256))
            ops.append(opening(ids[0], ids[1], 208))
            if level == 1:
                ops += [opening(lower_stair, ids[0]), opening(ids[1], passage, 208)]
            if level == 2:
                ops.append(opening(upper_stair, ids[1]))
    themes = []
    for name, wall, floor, ceiling in [('nave', CHITIN, TILE, SKIN), ('stone', STONE, OBSIDIAN, CHITIN),
                                       ('flesh', SKIN, TILE, STONE), ('bone', BONE, OBSIDIAN, SKIN)]:
        themes.append({'id': 'theme:'+name, 'wall': wall, 'floor': floor, 'ceiling': ceiling,
                       'reveal': TRIM, 'door': surf('hh_iris', 256, 256, fit=True)})
    opening_finishes(rs, themes, ops, OBSIDIAN, 32)
    exit_frame(next(r for r in rs if r['id'] == 'room:entry'), 'south',
               STONE, {**TRIM, 'offset': [16, 24]}, width=256, jamb_width=8)
    form(rs, themes)
    return {'format': 0, 'defaults': {'theme': 'theme:stone', 'ambient': ROOM_AMBIENT},
            'rooms': rs, 'openings': ops, 'themes': themes}


# Lane BZ (2026-11-28): the ground chapels' pyres, the galleries' bowls, the altar's south pair and the
# reliquary's pair moved off their arches, doorways and stair heads (tests/deco_clearance.py).
# Fire bowls outside the nave (the nave's eight stand by its piers): the gate, narthex, procession, the four
# ground chapels opposite their arches, the altar's corners, the apse and the reliquary.
BOWLS = [('gate_w', 'entry', [-170, -1700]), ('gate_e', 'entry', [170, -1700]),
         ('narthex_w', 'narthex', [-940, -1380]), ('narthex_e', 'narthex', [940, -1380]),
         ('procession_w', 'procession', [-340, -480]), ('procession_e', 'procession', [340, -480]),
         ('embers', 'west_south_0', [-888, 1104]), ('ash', 'west_north_0', [-888, 2896]),
         ('ossuary', 'east_south_0', [888, 1104]), ('cells', 'east_north_0', [888, 2896]),
         ('altar_sw', 'altar', [-470, 4128]), ('altar_se', 'altar', [470, 4128]),
         ('door_w', 'narthex', [-330, -1060]), ('door_e', 'narthex', [330, -1060]),
         ('fire_gallery', 'west_north_1', [-862, 2856]), ('lower_choir', 'west_south_1', [-910, 880]),
         ('watch', 'east_south_1', [910, 880]), ('offering', 'east_north_1', [862, 2856]),
         ('upper_choir', 'west_south_2', [-910, 880]), ('pyre_gallery', 'west_north_2', [-910, 2672]),
         ('upper_watch', 'east_south_2', [910, 880]), ('high_gallery', 'east_north_2', [910, 2672]),
         ('altar_nw', 'altar', [-470, 4440]), ('altar_ne', 'altar', [470, 4440]),  # clear of the Pyre Bridge (lane KD)
         ('apse_w', 'apse', [-470, 5250]), ('apse_e', 'apse', [470, 5250]),
         ('relic_w', 'reliquary', [-228, 5560]), ('relic_e', 'reliquary', [228, 5560])]

CHESTS = [('sacristy', 'west_north_0', [-880, 3090], 180, 2200), ('ossuary', 'east_south_0', [880, 440], 0, 800),
          ('choir', 'west_north_2', [-909, 3340], 180, 4800), ('relic', 'reliquary', [0, 5776], 180, 8000)]


def objects():
    decorations = [
        # Lane TY (the user, 2026-11-27: "this one doesnt get blocked?"; as BT's D07): the rib cage hangs over the
        # Heart, its bottom (400) above the party's heads and the Heart's top (320): before, its ribs took two of three
        # arrows and the crosshair's pick ("Ward Heart rib cage"), so a shot went to the warded High Pyre instead.
        {'id': 'deco:cage', 'room': 'room:altar', 'decoration': 'hh_ward_cage', 'at': HEART, 'height': 400,
         'hangs': True},
        {'id': 'deco:heart', 'room': 'room:altar', 'decoration': 'hh_ward_heart', 'at': HEART, 'height': 192,
         'hangs': True},
    ]
    # Round 3: the Ward (beam and heart) is the altar's light; every other light is a fire bowl the party sees.
    lights = [{'id': 'light:ward', 'room': 'room:altar', 'at': HEART, 'height': 284, 'radius': 270,
               'color': [150, 18, 10], 'pulse': {'intensity': [0.3, 0.7], 'frequency': 0.68}}]
    for i,y in enumerate(STATIONS):
        for side, sign in [('w', -1), ('e', 1)]:
            decorations.append({'id': f'deco:fire_{side}{i}', 'room': 'room:nave',
                                'at': [sign*428, y-206], 'decoration': 'hh_horn_fire_bowl'})
    # Lane BZ (2026-11-28): the third pair stood before the north chapels' arches; a step out and north.
    for bz in decorations:
        if bz['id'] in ('deco:fire_w3', 'deco:fire_e3'):
            bz['at'] = [452 if bz['id'].endswith('e3') else -452, 2890]
    for key, room_key, at in BOWLS:
        # `pyre_` sorts after the heart: the build numbers decorations by id, and the walking test names the cage,
        # the nave's bowls and the heart by BLV index 0-9.
        decorations.append({'id': f'deco:pyre_{key}', 'room': 'room:' + room_key, 'at': at,
                            'decoration': 'hh_horn_fire_bowl'})
    spawns = [{'id': 'spawn:door_guards', 'room': 'room:narthex', 'offset': [-610, 64], 'slot': 2},
              {'id': 'spawn:procession', 'room': 'room:procession', 'offset': [128, 80], 'slot': 2},
              {'id': 'spawn:apse', 'room': 'room:apse', 'offset': [300, 0], 'slot': 1}]
    for side, sign in [('west', -1), ('east', 1)]:
        for level in (0, 1, 2):
            bay = 'south' if (sign == -1) == (level == 1) else 'north'
            spawns.append({'id': f'spawn:{side}_{level}', 'room': f'room:{side}_{bay}_{level}',
                           'offset': [0, -300], 'slot': 1 if level else 2})
    return {
        'format': 0, 'start': {'room': 'room:entry', 'at': [0, -1980], 'facing': 'n'},
        'sounds': [{'id': 'sound:ward', 'room': 'room:altar', 'at': [0, 4336], 'height': 278, 'floor_height': 192,
                    'sound': 'hesper/hh_amb_ward.wav', 'radius': 5200, 'inner_radius': 700, 'volume': 0.64}],
        'exits': [{'id': 'exit:door', 'room': 'room:entry', 'wall': 'south', 'size': [256, 256], 'surface': surf('hh_jawdoor', 256, 256, fit=True), 'to': 'exit:cinder'}],
        'monsters': [{'id': 'monster:pyre', 'room': 'room:altar', 'at': [0, 3926], 'monster': 'HH High Pyre',
                      'name': 'The High Pyre', 'group': 50, 'hostile': True, 'immobile': True, 'facing': 's'}],
        'decorations': decorations, 'lights': lights, 'spawns': spawns,
        'doors': [{'id': 'door:relic', 'opening': 'open:apse_reliquary', 'speed': 100}],
        # Lane TY: right-click inspect and the ward link to the High Pyre (group 50).
        'destructibles': [{'id': 'destructible:heart', 'of': 'deco:heart', 'hp': 800, 'material': 'glass',
                           'on_destroyed': 'evt:ward_broken', 'title': 'Ward Heart I',
                           'description': 'While it beats, the High Pyre cannot be harmed.',
                           'wards': {'group': 50}}],
        'chests': [{'id': 'chest:' + key, 'room': 'room:' + room, 'at': point, 'decoration': 'hh_spoils_cage',
                    'facing': facing, 'treasure_level': 6, 'random_items': 3, 'gold': gold}
                   for key, room, point, facing, gold in CHESTS],
    }


def wiring():
    extinguish = [{'hide': 'platform:beam'}, {'lights_off': 'light:ward'},
                  {'lua': 'evt.SetMapVar("AmbientSound1", 2)'}]
    dead = {'kills': {'group': 50}}
    events = [
        {'id': 'evt:arrive', 'preset': 'text', 'trigger': 'load', 'once': True,
         'text': 'Two pyres stand cold, in the chapels of Wrath and Pride. Light them and the altar stair will '
                 'open.'},   # lane DT: two pyres, not four (H-112)
        {'id': 'evt:exit', 'preset': 'exit', 'source': 'exit:door', 'title': 'Cinder Reach'},
        {'id': 'evt:ward_broken', 'preset': 'script', 'trigger': 'call',
         'condition': {'not': {'qbit': WARD_BIT}}, 'effects': [{'lua':'Hesper.wardBroken(1)'},
             {'cinematic': {'id': 'cinematic:ward_falls', 'then': 'evt:beam_down'}}]},
        {'id': 'evt:beam_down', 'preset':'script', 'trigger':'call', 'effects': extinguish},
        {'id': 'evt:ward_spent', 'preset':'script', 'trigger':'load', 'condition': {'qbit': WARD_BIT},
         'effects': [{'destroy': 'destructible:heart'}, *extinguish]},
        {'id': 'evt:seal', 'preset': 'door', 'source': 'door:relic', 'title':'Pyre seal',
         'condition': dead, 'action': 'open', 'locked_text':'The High Pyre holds the seal.'},
        {'id': 'evt:pyre_dead', 'preset':'switch', 'trigger':'timer','every':2, 'once':True,
         'condition': dead, 'opens': ['door:relic']},   # lane VO: no text; the Lantern's High Pyre line
    ]
    for key, *_ in CHESTS:
        events.append({'id':'evt:chest_'+key, 'preset':'chest', 'source':'chest:'+key, 'title':'Chest'})
    shots = [
        {'at': [-260,3900,415], 'look_at':[0,4336,800], 'seconds':0.75, 'fov': 74},
        {'at': [330,3880,448], 'look_at':[0,4336,495], 'seconds':1.5,'easing':'smooth',
         'keys':[{'at':[240,3970,425], 'look_at':[0,4336,414], 'seconds':1.5}]},
        {'party':True, 'seconds':0.4},
    ]
    return {'format':0, 'events':events, 'cinematics':[{'id':'cinematic:ward_falls', 'shots':shots,
        'cues':[{'at':0.42, 'event':'evt:beam_down'}, {'at':0.44,'shake':0.75, 'seconds':0.9}]}]}


def build():
    """The whole Hall: slice 1's core (architecture(), also read by plan.py) with the wings of wings.py round it."""
    import wings
    arch = architecture()
    rs, ops, themes = arch['rooms'], arch['openings'], arch['themes']
    new_ops = wings.openings()
    rs += wings.rooms()
    themes += wings.themes()
    opening_finishes(rs, themes, new_ops, OBSIDIAN, 32)
    ops += new_ops
    wings.form(rs, ops)
    wings.core_additions({r['id']: r for r in rs})
    objs = objects()
    for key, items in wings.objects().items():
        objs.setdefault(key, []).extend(items)
    wire = wiring()
    variables, events = wings.wiring()
    wire['variables'] = variables
    wire['events'] += events
    return arch, objs, wire


if __name__ == '__main__':
    sys.path.insert(0, str(HERE))
    for name, data in zip(('rooms', 'objects', 'wiring'), build()):
        dump(HERE/(name+'.yml'),data)
