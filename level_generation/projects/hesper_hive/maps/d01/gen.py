#!/usr/bin/env python3
"""D01 Imp Crucible (hh_d01.blv): writes rooms.yml, objects.yml, wiring.yml of this Studio project.

The files it writes are generated: change this script, then run it, `oymap fmt` and `oymap validate`.
Surfaces come from the Hesper face set in art/textures/.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from common import (ROOM_AMBIENT, opening_finishes, exit_frame, alcove, ngon, rect, side_mid, surf, dump,  # noqa: E402
                    hive_walls, cone_ribs)
from kit import dome_ribs, ngon_piers, ngon_side_index, hive_bays, door_spans  # noqa: E402

# Hesper face art; each repeat is measured in native map units.
SURF = {
    'flesh': surf('hh_fleshwl', 256, 256),
    'chitin': surf('hh_chitpan', 256, 256),
    'chitin_red': surf('hh_basblk', 256, 256),
    'membrane': surf('hh_skin', 256, 256),
    'floor_hex': surf('hh_fleshfl', 256, 256),
    'floor_crust': surf('hh_lavacrt', 256, 256),
    'floor_tri': surf('hh_chitfl', 256, 256),
    'ceiling': surf('hh_basraw', 256, 256),
    'trim': surf('hh_chitgir', 256, 64),
    'trim_tile': surf('hh_chitgir', 256, 64),
    'door': surf('hh_iris', 256, 256, fit=True),
    'lava': {'texture': 'lavatyl', 'liquid': 'lava'},
    'flesh_calm': surf('hh_fleshcm', 256, 256),
    'basalt': surf('hh_basraw', 256, 256),
    'bone': surf('hh_bone', 256, 256),
}

# ---------------------------------------------------------------- geometry
MOUTH_C = (0, 0)
MOUTH_R = 480                       # octagon, apothem 443
# The exit grate (H-97, lane V-Q): the exit is 256 x 256 and shows 2 x 2 whole repeats of the 128 hh_grate at its own
# texel size, as the Crucible mouth's leaf outside (the native 192 x 256 exit stretched one picture 1.5 x 2). An exit
# is always fitted, and the build keeps one size per texture in a map, so the ember vents (112 squares, fitted) take
# the same 256: 2 x 2 whole repeats each, uniform.
EXIT_SIZE = (256, 256)
GRATE = surf('hh_grate', *EXIT_SIZE, fit=True)
RAMP = rect(-160, 475, 160, 1475)
WARREN_R = 800                      # 12 sides, apothem 773
WARREN_C = (0, 1475 + 32 + round(WARREN_R * math.cos(math.pi / 12)))
SPAN_Y0 = WARREN_C[1] + round(WARREN_R * math.cos(math.pi / 12)) + 32
SPAN = rect(-384, SPAN_Y0, 384, SPAN_Y0 + 1536)
CRU_R = 1056                        # 16 sides, apothem 1036
CRU_A = round(CRU_R * math.cos(math.pi / 16))
CRU_C = (0, SPAN_Y0 + 1536 + 32 + CRU_A)
# The pits' north wall stands 128 further north than slice 1's (revision: room for the second island).
COOL_N = WARREN_C[1] + 640
COOL = [(-2341, WARREN_C[1] - 384), (-1061, WARREN_C[1] - 384), (-1061, COOL_N),
        (-2165, COOL_N), (-2341, COOL_N - 176)]
# Revision (REVISION_D01_D03.md): the hoard an 8-gon reliquary behind the crucible's east side, the pens a round
# 12-gon behind its west side, each 32 from the crucible's wall.
HOARD_R = 352
HOARD_C = (CRU_A + 32 + round(HOARD_R * math.cos(math.pi / 8)), CRU_C[1])
HOARD = ngon(HOARD_C, HOARD_R, 8)
DAIS_C = (HOARD_C[0] + 80, HOARD_C[1])
PENS_R = 544
PENS_C = (-CRU_A - 32 - round(PENS_R * math.cos(math.pi / 12)), CRU_C[1])
PENS = ngon(PENS_C, PENS_R, 12)
PEN_NICHES = (90, 180, 210, 270)                      # shallow niches; the Slag Cache lies behind the west one
SHELVES = (240, 300)                                  # raised egg shelves either side of the ramp's mouth

# Ember vents: small glowing grates in the floor of the low side rooms, their only light (ceilings too low for bowls).
EMBER_VENTS = {'pens': (PENS_C[0] + 250, PENS_C[1] + 40), 'pens_w': (PENS_C[0] - 200, PENS_C[1] + 180),
               'hoard': (HOARD_C[0] - 150, HOARD_C[1] + 180), 'crucible': (930, 5600)}

F0 = 0          # mouth floor
F1 = -192       # warren, bridge top, crucible, side rooms


# The second island in the cooling pits (revision): north of the walkway, a stepping stone between, 64 of lava each
# side of the stone.
STONE = (-1500, WARREN_C[1] + 96 + 64)
ISLAND2 = rect(-1564, STONE[1] + 128 + 64, -1308, STONE[1] + 128 + 64 + 256)
FLUE = ngon(MOUTH_C, 168, 8)                          # the mouth cone's flat top (0.35 of the octagon)
# The Slag Cache: 448 x 384 behind the west pen niche (its back wall at x = PENS_C.x - apothem - 32 - 128).
_SLAG_E = PENS_C[0] - round(PENS_R * math.cos(math.pi / 12)) - 32 - 128 - 32
SLAG = rect(_SLAG_E - 448, PENS_C[1] - 192, _SLAG_E, PENS_C[1] + 192)


def rect_mid(r):
    return [(r[0][0] + r[2][0]) // 2, (r[0][1] + r[2][1]) // 2]


def cog(key):
    """A decoration's number in the built map: the build numbers the decorations by id."""
    return sorted(d['id'] for d in objects()['decorations']).index(key)


def niche(angle_deg, depth=224):
    """A small nest room behind the warren's wall whose middle is at angle_deg, as wide as that side."""
    return alcove(ngon(WARREN_C, WARREN_R, 12), angle_deg, 32, depth)


def ember_vent(key):
    x, y = EMBER_VENTS[key]
    return {'outline': rect(x - 56, y - 56, x + 56, y + 56), 'rise': 6, 'surface': SURF['trim'],
            'top_surface': dict(GRATE), 'notes': 'An ember vent: the room\'s light.'}


def rooms():
    walk = [
        {'id': 'room:mouth', 'name': 'Chimney Mouth', 'outline': ngon(MOUTH_C, MOUTH_R, 8),
         'floor': F0, 'ceiling': 448, 'theme': 'theme:chitin',
         # Revision: the cone rises into a flue (a second level on the cone's flat top) glowing at its top (molten lava face, a bake emitter).
         'ceiling_levels': [{'ceiling': 640, 'top_outline': FLUE},
                            {'outline': FLUE, 'ceiling': 1152, 'top_scale': 0.45, 'surface': SURF['lava']}],
         'notes': 'Arrival under the crucible chimney: the way back to Cinder Reach is the south door.'},
        {'id': 'room:ramp', 'name': 'Slag Ramp', 'outline': RAMP, 'floor': F0,
         'slope': {'to': F1, 'toward': 'n', 'steps': 12}, 'ceiling': 352, 'theme': 'theme:chitin',
         'notes': 'Twelve 16-high steps down into the warm.'},
        {'id': 'room:warren', 'name': 'Nest Warren', 'outline': ngon(WARREN_C, WARREN_R, 12),
         'floor': F1, 'ceiling': 224, 'theme': 'theme:flesh',
         'ceiling_levels': [{'ceiling': 352, 'top_scale': 0.5}],
         'notes': 'Low round warren; cooled imps nest in the three niches. Cinderling packs.'},
        {'id': 'room:niche_ne', 'name': 'Nest niche', 'outline': niche(30), 'floor': F1 + 32,
         'ceiling': F1 + 32 + 256, 'theme': 'theme:nest'},
        {'id': 'room:niche_nw', 'name': 'Nest niche', 'outline': niche(150), 'floor': F1 + 32,
         'ceiling': F1 + 32 + 256, 'theme': 'theme:nest'},
        {'id': 'room:niche_se', 'name': 'Nest niche', 'outline': niche(330), 'floor': F1 + 32,
         'ceiling': F1 + 32 + 256, 'theme': 'theme:nest'},
        {'id': 'room:niche_e', 'name': 'Nest niche', 'outline': niche(0), 'floor': F1 + 32,
         'ceiling': F1 + 32 + 256, 'theme': 'theme:nest'},
        {'id': 'room:niche_sw', 'name': 'Nest niche', 'outline': niche(210), 'floor': F1 + 32,
         'ceiling': F1 + 32 + 256, 'theme': 'theme:nest'},
    ] + [
        {'id': f'room:shelf_{a}', 'name': 'Egg shelf', 'outline': niche(a, 160), 'floor': F1 + 96,
         'ceiling': F1 + 96 + 192, 'theme': 'theme:nest',
         'notes': 'A raised egg shelf in the warren wall: Cinderlings drop out of it.'} for a in SHELVES
    ] + [
        {'id': 'room:cooling', 'name': 'Cooling Pits', 'outline': COOL, 'floor': -384, 'ceiling': 256,
         'theme': 'theme:lava',
         'platforms': [
             {'id': 'platform:cool_walk', 'outline': rect(-1756, WARREN_C[1] - 96, -1061, WARREN_C[1] + 96),
              'rise': 192, 'surface': SURF['chitin'], 'top_surface': SURF['floor_crust']},
             {'id': 'platform:cool_island', 'outline': rect(-2076, WARREN_C[1] - 224, -1756,
                                                             WARREN_C[1] + 224),
              'rise': 192, 'surface': SURF['chitin'], 'top_surface': SURF['floor_crust']},
             # Revision: a stepping stone over 64 of lava to a second island with the Might cask.
             {'id': 'platform:cool_stone', 'outline': rect(STONE[0], STONE[1], STONE[0] + 128, STONE[1] + 128),
              'rise': 192, 'surface': SURF['basalt'], 'top_surface': SURF['floor_crust']},
             {'id': 'platform:cool_island2', 'outline': ISLAND2, 'rise': 192, 'surface': SURF['chitin'],
              'top_surface': SURF['floor_crust']},
         ],
         'notes': 'Poured imps cool in the lava troughs; a crust walkway leads out to an island with a chest.'},
        {'id': 'room:span', 'name': 'The Span', 'outline': SPAN, 'floor': -576, 'ceiling': 320,
         'theme': 'theme:lava',
         'platforms': [
             {'id': 'platform:bridge', 'outline': rect(-96, SPAN[0][1], 96, SPAN[2][1]), 'rise': 384,
              'surface': SURF['chitin'], 'top_surface': SURF['floor_tri']},
         ],
         'notes': 'A narrow tiled bridge over the lava between the warren and the crucible.'},
        {'id': 'room:crucible', 'name': 'The Crucible', 'outline': ngon(CRU_C, CRU_R, 16), 'floor': F1,
         'ceiling': 448, 'theme': 'theme:flesh',
         'ceiling_levels': [{'ceiling': 832, 'top_scale': 0.3}],
         'platforms': [
             ember_vent('crucible'),
             {'id': 'platform:crucible', 'outline': ngon(CRU_C, 320, 16), 'rise': 112,
              'surface': SURF['chitin'], 'top_surface': SURF['lava']},
         ] + [
             {'outline': ngon((round(CRU_C[0] + 520 * math.cos(math.radians(a))),
                               round(CRU_C[1] + 520 * math.sin(math.radians(a)))), 48, 8),
              'rise': 112, 'surface': SURF['chitin'], 'top_surface': SURF['trim_tile']}
             for a in (45, 135, 225, 315)],

         'notes': 'The signature hall: a round chamber round the molten crucible. Three vents in the wall '
                  'pour Cinderlings until they are smashed.'},
        {'id': 'room:hoard', 'name': 'Brood Hoard', 'outline': HOARD, 'floor': F1, 'ceiling': 224,
         'theme': 'theme:chitin', 'ceiling_levels': [{'ceiling': 320, 'top_scale': 0.45}],
         'platforms': [ember_vent('hoard'),
                       {'id': 'platform:dais', 'outline': ngon(DAIS_C, 160, 8), 'rise': 32,
                        'surface': SURF['trim_tile'], 'top_surface': surf('hh_obsflr', 256, 256)}],
         'notes': 'The reliquary, sealed by living chitin until the Crucible Mother dies; the War Coffer on its dais.'},
        {'id': 'room:pens', 'name': 'Cinder Pens', 'outline': PENS, 'floor': F1, 'ceiling': 192,
         'theme': 'theme:flesh', 'ceiling_levels': [{'ceiling': 320, 'top_scale': 0.4}],
         'platforms': [ember_vent('pens'), ember_vent('pens_w')],
         'notes': 'A round pen where new imps wait for the vents, four shallow niches; a drudge keeper and a chest.'},
    ] + [
        {'id': f'room:pen_niche_{a}', 'name': 'Pen niche', 'outline': alcove(PENS, a, 32, 128), 'floor': F1,
         'ceiling': F1 + 256, 'theme': 'theme:nest'} for a in PEN_NICHES
    ] + [
        {'id': 'room:slag', 'name': 'Slag Cache', 'outline': SLAG, 'floor': F1, 'ceiling': F1 + 224,
         'theme': 'theme:chitin', 'notes': 'Secret, behind the pens\' west niche: the Speed cask and a gizzard.'},
    ]
    themes = [
        {'id': 'theme:flesh', 'wall': SURF['flesh'], 'floor': SURF['floor_hex'], 'ceiling': SURF['ceiling'],
         'bands': [{'height': 64, 'surface': SURF['chitin_red']}],
         'reveal': SURF['trim'], 'door': SURF['door']},
        {'id': 'theme:chitin', 'wall': SURF['chitin'], 'floor': SURF['floor_tri'], 'ceiling': SURF['membrane'],
         'reveal': SURF['trim'], 'door': SURF['door']},
        {'id': 'theme:lava', 'wall': SURF['flesh'], 'floor': SURF['lava'], 'ceiling': SURF['ceiling'],
         'reveal': SURF['trim'], 'door': SURF['door']},
        {'id': 'theme:nest', 'wall': SURF['membrane'], 'floor': SURF['floor_crust'], 'ceiling': SURF['flesh'],
         'reveal': SURF['trim'], 'door': SURF['door']},
    ]
    openings = [
        op('open:mouth_ramp', 'room:mouth', 'room:ramp', 192, 256),
        op('open:ramp_warren', 'room:ramp', 'room:warren', 192, 256),
        op('open:warren_ne', 'room:warren', 'room:niche_ne', 224, 224),
        op('open:warren_nw', 'room:warren', 'room:niche_nw', 224, 224),
        op('open:warren_se', 'room:warren', 'room:niche_se', 224, 224),
        op('open:warren_cool', 'room:warren', 'room:cooling', 192, 256),
        op('open:warren_span', 'room:warren', 'room:span', 192, 256),
        op('open:span_crucible', 'room:span', 'room:crucible', 192, 256),
        op('open:crucible_hoard', 'room:crucible', 'room:hoard', 192, 256),
        op('open:crucible_pens', 'room:crucible', 'room:pens', 224, 256),
        op('open:warren_e', 'room:warren', 'room:niche_e', 224, 224),
        op('open:warren_sw', 'room:warren', 'room:niche_sw', 224, 224),
        op('open:slag', 'room:pen_niche_180', 'room:slag', 160, 192),
    ] + [op(f'open:shelf_{a}', 'room:warren', f'room:shelf_{a}', 224, 160) for a in SHELVES] + [
        op(f'open:pen_niche_{a}', 'room:pens', f'room:pen_niche_{a}', 224, 224) for a in PEN_NICHES]
    # The bridge's far end opens wide onto the crucible, so the pool shows from the span (the painting's view).
    for gap in openings:
        if gap['id'] == 'open:span_crucible':
            gap.update(width=352, height=384)
    opening_finishes(walk, themes, openings, SURF['floor_tri'], 32)
    for gap in openings:
        if gap['id'] in ('open:warren_cool', 'open:warren_span', 'open:span_crucible'):
            gap['threshold'] = SURF['floor_crust'] if gap['id'] == 'open:warren_cool' else SURF['floor_tri']
    # The exit is 256 wide (EXIT_SIZE) so its grate shows whole repeats at its own size (H-97, lane V-Q).
    exit_frame(next(r for r in walk if r['id'] == 'room:mouth'), 'south',
               SURF['chitin_red'], {**SURF['trim'], 'offset': [16, 24]}, width=EXIT_SIZE[0])
    form(walk, openings)
    retheme(themes)
    return {'format': 0, 'themes': themes, 'defaults': {'theme': 'theme:flesh', 'ambient': ROOM_AMBIENT},
            'rooms': walk, 'openings': openings}


# ---------------------------------------------------------------- round 4: surfaces and form
# The MM6 Hive pattern (CALIBRATION.md round 4): chitin pilasters as structure and a chitin frieze under the
# ceiling, the calm flesh membrane between them, basalt at the foot, bone ribs up the domes and over the lava spans.
HIVE = {'pilaster': SURF['chitin'], 'frieze': SURF['trim']}


def arch_ribs(x0, x1, ys, foot, crown, surface, width=40, depth=36):
    """Horn-rib arches across a room: for each y, two raking ribs from the side walls at `foot` up to the middle
    at `crown` (undersides, absolute z)."""
    mid = (x0 + x1) // 2
    beams = []
    for y in ys:
        for a, b in ((x0 + 8, mid), (x1 - 8, mid)):
            beams.append({'path': [[a, y], [b, y]], 'width': width, 'depth': depth, 'bottom': foot,
                          'bottom_end': crown, 'surface': surface})
    return beams


def form(walk, openings):
    by = {r['id']: r for r in walk}
    # Paint-over (KD/paint/d01/13-painting_crucible): the Span's walls are chitin plates with framed calm-flesh bays
    # over a crust and basalt foot (kit.hive_bays), not flesh with pilasters.
    span = by['room:span']
    span['theme'] = 'theme:span'
    hive_bays(span, door_spans(walk, openings), bay=384, pier=(32, 40), piers=False, band=224, frieze=64,
              panel_inset=12,
              panel_top=896 - 64 - 24 - 32)
    for key in ('mouth', 'warren', 'crucible', 'cooling', 'pens', 'slag'):
        low, lava = key in ('pens', 'slag'), key in ('cooling', 'span')
        hive_walls(by['room:' + key], HIVE['pilaster'], HIVE['frieze'], frieze_height=32 if low else 64,
                   spacing=160 if low else 256, width=80 if key == 'pens' else 64 if low or lava else 96)
    ramp = by['room:ramp']
    ramp['theme'] = 'theme:ramp'
    # K5's open item (53 % calm flesh): closer pilasters and wider bone ribs bring the flesh under 45 %.
    hive_walls(ramp, HIVE['pilaster'], HIVE['frieze'], spacing=176, width=88, ribs=SURF['bone'], rib_width=72,
               full=True)
    for a in PEN_NICHES:
        by[f'room:pen_niche_{a}']['theme'] = 'theme:pen_niche'
        hive_walls(by[f'room:pen_niche_{a}'], SURF['bone'], SURF['trim'], spacing=112, width=40, frieze_height=32)
    for key in ('niche_ne', 'niche_nw', 'niche_se', 'niche_e', 'niche_sw') + tuple(f'shelf_{a}' for a in SHELVES):
        hive_walls(by['room:' + key], SURF['bone'], SURF['trim'], spacing=112, width=56, frieze_height=32)
    # The reliquary (kit): stepped chitin piers at its side middles (not the door's), bone ribs up its cone.
    hoard = by['room:hoard']
    ngon_piers(hoard, HOARD_C, HOARD_R, 8, pier=(96, 40), frieze=32, skip={ngon_side_index(8, 180)})
    hive_walls(hoard, SURF['bone'], HIVE['frieze'], spacing=176, width=40, frieze_height=32)
    hoard['beams'] = dome_ribs(HOARD_C, HOARD_R, 8, 224, 320, 0.45, width=40, depth=32, spring=64, crown=False)
    by['room:pens']['beams'] = dome_ribs(PENS_C, PENS_R, 12, 192, 320, 0.4, width=40, depth=32, spring=64,
                                         count=6, start_angle=120, crown=False)
    # Ribs: up the mouth's, warren's and crucible's domes; arched over the lava of the span and the pits.
    by['room:mouth']['beams'] = cone_ribs(MOUTH_C, MOUTH_R, 8, 448, 640, 0.35, SURF['bone'], width=40)
    # The flue: four bone ribs up its chimney to the glowing top.
    by['room:mouth']['beams'] += cone_ribs(MOUTH_C, 168, 8, 640, 1152, 0.45, SURF['bone'], width=28, depth=24,
                                           count=4, start_angle=45, inset=12)
    by['room:warren']['beams'] = cone_ribs(WARREN_C, WARREN_R, 12, 224, 352, 0.5, SURF['bone'], width=40, depth=28)
    by['room:crucible']['beams'] = cone_ribs(CRU_C, CRU_R, 16, 448, 832, 0.3, SURF['bone'], width=56, depth=44)
    by['room:span']['beams'] = arch_ribs(SPAN[0][0], SPAN[1][0], range(SPAN_Y0 + 192, SPAN_Y0 + 1536, 384),
                                         -40, 250, SURF['bone'])
    # The pit's ribs run across its short way, high enough to clear the walk and the island.
    y0, y1 = WARREN_C[1] - 384, COOL_N
    for x in (-1250, -1680, -2000):
        for a, b in ((y0 + 8, (y0 + y1) // 2), (y1 - 8, (y0 + y1) // 2)):
            by['room:cooling'].setdefault('beams', []).append(
                {'path': [[x, a], [x, b]], 'width': 40, 'depth': 36, 'bottom': 0, 'bottom_end': 200,
                 'surface': SURF['bone']})


def retheme(themes):
    """Round 4 surfaces: the calm flesh is the membrane on large walls (the busy hh_fleshwl stays for accents);
    basalt at the foot; a glowing crust rim where the walls meet the lava; the nests keep their red skin."""
    by = {t['id']: t for t in themes}
    # Paint-overs (warren, pens): polished triangle-tiled chitin floors in the round chambers.
    by['theme:flesh'].update(wall=SURF['flesh_calm'], ceiling=SURF['flesh_calm'], floor=SURF['floor_tri'],
                             bands=[{'height': 96, 'surface': SURF['basalt']}])
    by['theme:chitin'].update(wall=SURF['flesh_calm'], ceiling=SURF['basalt'],
                              bands=[{'height': 96, 'surface': SURF['basalt']}])
    by['theme:lava'].update(wall=SURF['flesh_calm'], ceiling=SURF['flesh_calm'],
                            bands=[{'height': 48, 'surface': SURF['floor_crust']},
                                   {'height': 176, 'surface': SURF['basalt']}])
    by['theme:nest'].update(bands=[{'height': 40, 'surface': SURF['floor_crust']},
                                   {'height': 88, 'surface': SURF['basalt']}])
    # The pens' niches: a taller basalt foot (the west one's back wall is the secret door, membrane).
    themes.append({**by['theme:nest'], 'id': 'theme:pen_niche',
                   'bands': [{'height': 40, 'surface': SURF['floor_crust']}, {'height': 128, 'surface': SURF['basalt']}]})
    themes.append({**by['theme:lava'], 'id': 'theme:span', 'wall': SURF['chitin'],
                   'bands': [{'height': 48, 'surface': SURF['floor_crust']}, {'height': 224, 'surface': SURF['basalt']}]})
    themes.append({'id': 'theme:ramp', 'wall': SURF['flesh_calm'], 'floor': SURF['floor_tri'],
                   'ceiling': SURF['basalt'], 'reveal': SURF['trim'], 'door': SURF['door']})


def op(i, a, b, w, h):
    return {'id': i, 'from': a, 'to': b, 'width': w, 'height': h}


VENT_ANGLES = (90, 202.5, 337.5)
VENT_KEYS = ('n', 'sw', 'se')


def vent_front(angle, dist):
    mx, my, a = side_mid(CRU_C, CRU_R, 16, angle)
    return [round(mx - math.cos(a) * dist), round(my - math.sin(a) * dist)]


def objects():
    # Round 3: every light has a source the party can see. Fire bowls (decoration lights, baked) flank the ramp,
    # stand in the pens and the hoard; the nests glow from their crust floors; lava lights its rooms from below
    # (bake emitters, maps/bake.py) with a low pulsing light for the actors; the vents and the pool pulse.
    lights = [
        {'id': 'light:cooling', 'room': 'room:cooling', 'offset': [-200, 0], 'height': 48, 'radius': 800,
         'color': [255, 100, 24], 'pulse': {'intensity': [0.6, 1], 'frequency': 0.3}},
        {'id': 'light:span_s', 'room': 'room:span', 'offset': [0, -400], 'height': 48, 'radius': 640,
         'color': [255, 100, 24], 'pulse': {'intensity': [0.6, 1], 'frequency': 0.25}},
        {'id': 'light:span_n', 'room': 'room:span', 'offset': [0, 400], 'height': 48, 'radius': 640,
         'color': [255, 100, 24], 'pulse': {'intensity': [0.6, 1], 'frequency': 0.25, 'phase': 0.5}},
        {'id': 'light:crucible', 'room': 'room:crucible', 'height': 150, 'radius': 1150,
         'color': [255, 110, 30], 'pulse': {'intensity': [0.7, 1], 'frequency': 0.2}},
    ]
    for key, (x, y) in EMBER_VENTS.items():
        lights.append({'id': f'light:embers_{key}', 'room': 'room:' + key.split('_')[0], 'at': [x, y], 'height': 24,
                       'radius': 440 if key == 'crucible' else 760, 'color': [255, 100, 34]})
    for key, ang in (('ne', 30), ('nw', 150), ('se', 330)):
        lights.append({'id': f'light:nest_{key}', 'room': f'room:niche_{key}', 'height': 24, 'radius': 480,
                       'color': [210, 64, 20]})
    # Revision: the new niches and egg shelves glow like the old ones; the flue's top glows (its crust ceiling).
    for key in ('e', 'sw'):
        lights.append({'id': f'light:nest_x{key}', 'room': f'room:niche_{key}', 'height': 24, 'radius': 480,
                       'color': [210, 64, 20]})
    for a in SHELVES:
        lights.append({'id': f'light:shelf_{a}', 'room': f'room:shelf_{a}', 'height': 24, 'radius': 640,
                       'color': [245, 84, 28], 'pulse': {'intensity': [0.6, 1], 'frequency': 0.4}})
    lights.append({'id': 'light:flue', 'room': 'room:mouth', 'height': 1100, 'radius': 760,
                   'color': [255, 110, 40], 'pulse': {'intensity': [0.6, 1], 'frequency': 0.3}})
    for ang, key in zip(VENT_ANGLES, VENT_KEYS):
        lights.append({'id': f'light:vent_{key}', 'room': 'room:crucible', 'at': vent_front(ang, 160),
                       'height': 96, 'radius': 360, 'color': [255, 90, 20],
                       'pulse': {'intensity': [0.3, 0.75], 'frequency': 0.9,
                                 'phase': VENT_KEYS.index(key) / 3}})
    decorations = []
    for ang, k in zip(VENT_ANGLES, VENT_KEYS):
        position = vent_front(ang, 184)
        decorations.extend([
            {'id': f'deco:vent_{k}', 'room': 'room:crucible', 'at': position, 'decoration': 'hh_imp_vent'},
            {'id': f'deco:spent_{k}', 'room': 'room:crucible', 'at': position, 'decoration': 'hh_imp_vent_dead',
             'inside': f'deco:vent_{k}', 'hidden': True},
        ])
    for i, ang in enumerate((45, 135, 225, 315)):
        x = round(CRU_C[0] + 520 * math.cos(math.radians(ang)))
        y = round(CRU_C[1] + 520 * math.sin(math.radians(ang)))
        decorations.append({'id': f'deco:bowl{i}', 'room': 'room:crucible', 'at': [x, y],
                            'decoration': 'hh_horn_fire_bowl'})
    # Lane BZ (2026-11-28): the warren's south bowls stand clear of the niche doorways (tests/deco_clearance.py).
    # Bowls flank the ramp in the mouth, the span opening in the warren, and the hoard seal and the pens in the
    # crucible; hot scoria smoulders in the lava (its light and embers rise from the pit).
    for key, room, at in (('mouth_w', 'room:mouth', [-200, 260]), ('mouth_e', 'room:mouth', [200, 260]),
                          ('warren_w', 'room:warren', [-300, WARREN_C[1] + 520]),
                          ('warren_e', 'room:warren', [300, WARREN_C[1] + 520]),
                          ('warren_sw', 'room:warren', [-624, WARREN_C[1] + 128]),
                          ('warren_se', 'room:warren', [400, WARREN_C[1] + 248]),
                          ('hoard', 'room:crucible', [880, CRU_C[1] - 220]),
                          ('pens', 'room:crucible', [-800, CRU_C[1] + 371]),
                          ('vent_n_w', 'room:crucible', [-344, CRU_C[1] + 831])):
        # Ids of decorations added after slice 1 sort after the vents' (`x_`): the build numbers decorations by id,
        # and the walking test and capture_dungeons.py name the vents and their spent twins by BLV index 4-9.
        decorations.append({'id': f'deco:x_fire_{key}', 'room': room, 'at': at, 'decoration': 'hh_horn_fire_bowl'})
    # Revision rooms: bowls at the ramp's mouth (lighting the egg shelves), in the reliquary and in the round pens.
    for key, room, at in (('ramp_w', 'room:warren', [-330, 1690]), ('ramp_e', 'room:warren', [330, 1690]),
                          ('reliquary_n', 'room:hoard', [DAIS_C[0] + 60, DAIS_C[1] + 230]),
                          ('reliquary_s', 'room:hoard', [DAIS_C[0] + 60, DAIS_C[1] - 230]),
                          ('round_n', 'room:pens', [PENS_C[0] + 120, PENS_C[1] + 330]),
                          ('round_s', 'room:pens', [PENS_C[0] + 120, PENS_C[1] - 330])):
        decorations.append({'id': f'deco:x_fire_{key}', 'room': room, 'at': at, 'decoration': 'hh_horn_fire_bowl'})
    for key, room, at, facing in (('cool', 'room:cooling', [-1300, WARREN_C[1] + 330], 40),
                                  ('span_w', 'room:span', [-260, SPAN_Y0 + 520], 110),
                                  ('span_e', 'room:span', [270, SPAN_Y0 + 1100], 300)):
        decorations.append({'id': f'deco:x_scoria_{key}', 'room': room, 'at': at, 'facing': facing,
                            'decoration': 'hh_hot_scoria'})
    # Revision: two ichor casks (Might on the second island, Speed in the secret Slag Cache) and the cache's bowl.
    # Their ids sort after the vents' (`x_`), so the vents keep BLV indices 4-9.
    decorations += [
        {'id': 'deco:x_cask_might', 'room': 'room:cooling', 'at': rect_mid(ISLAND2), 'facing': 300,
         'decoration': 'hh_ichor_cask_might'},
        {'id': 'deco:x_cask_speed', 'room': 'room:slag', 'at': [SLAG[0][0] + 80, SLAG[0][1] + 70], 'facing': 0,
         'decoration': 'hh_ichor_cask_speed'},
        {'id': 'deco:x_fire_slag', 'room': 'room:slag', 'at': [SLAG[1][0] - 110, SLAG[0][1] + 60],
         'decoration': 'hh_horn_fire_bowl'},
    ]
    destructibles = [
        {'id': f'destructible:vent_{k}', 'of': f'deco:vent_{k}', 'hp': 400, 'material': 'stone',
         'effect_scale': 1.2, 'on_destroyed': f'evt:vent_{k}_broken'} for k in VENT_KEYS]
    spawns = [
        {'id': 'spawn:warren_a', 'room': 'room:warren', 'offset': [-300, 200], 'slot': 1},
        {'id': 'spawn:warren_b', 'room': 'room:warren', 'offset': [320, 120], 'slot': 1},
        {'id': 'spawn:warren_c', 'room': 'room:warren', 'offset': [0, -360], 'slot': 1},
        {'id': 'spawn:cooling', 'room': 'room:cooling', 'at': [-1916, WARREN_C[1] + 140], 'slot': 1},
        {'id': 'spawn:pens_a', 'room': 'room:pens', 'offset': [-160, 120], 'slot': 2},
        {'id': 'spawn:pens_b', 'room': 'room:pens', 'offset': [120, -160], 'slot': 1},
        {'id': 'spawn:crucible_w', 'room': 'room:crucible', 'offset': [-620, 200], 'slot': 2},
        {'id': 'spawn:crucible_e', 'room': 'room:crucible', 'offset': [620, 200], 'slot': 2},
    ] + [{'id': f'spawn:shelf_{a}', 'room': f'room:shelf_{a}', 'slot': 1} for a in SHELVES]
    # Her leash reaches the whole hall from her spot north of the pool: the bridge's mouth is 1,596 away, the pens' and
    # the hoard's doors 1,192 (lane CM, 2026-11-28: at 800 she stood at its edge 860 from a party in the south half).
    monsters = [
        {'id': 'monster:mother', 'room': 'room:crucible', 'offset': [0, 560], 'monster': BOSS,
         'name': 'Crucible Mother', 'group': 20, 'hostile': True, 'leash': 1600, 'facing': 's'},
    ]
    # K6's chests by kind (revision): Hoard Gizzards, the Brood Hoard's War Coffer on its dais.
    gizzard = 'hh_hoard_gizzard'
    chests = [
        {'id': 'chest:island', 'room': 'room:cooling', 'at': [-1964, WARREN_C[1]], 'decoration': gizzard,
         'facing': 270, 'treasure_level': 5, 'random_items': 2, 'gold': 1500},
        {'id': 'chest:niche', 'room': 'room:niche_nw', 'offset': [16, 107], 'facing': 240, 'decoration': gizzard,
         'treasure_level': 5, 'random_items': 2, 'gold': 800},
        {'id': 'chest:pens', 'room': 'room:pens', 'offset': [-216, -200], 'decoration': gizzard, 'facing': 270,
         'treasure_level': 5, 'random_items': 3},
        {'id': 'chest:hoard', 'room': 'room:hoard', 'at': list(DAIS_C), 'decoration': 'hh_war_coffer',
         'facing': 180, 'treasure_level': 6, 'random_items': 4, 'gold': 5000},
        {'id': 'chest:slag', 'room': 'room:slag', 'at': [SLAG[0][0] + 90, SLAG[2][1] - 90], 'decoration': gizzard,
         'facing': 0, 'treasure_level': 6, 'random_items': 2, 'gold': 2500},
    ]
    return {'format': 0,
            'start': {'room': 'room:mouth', 'offset': [0, -200], 'facing': 'n'},
            'doors': [{'id': 'door:hoard', 'opening': 'open:crucible_hoard', 'speed': 64,
                       'notes': 'Living chitin: opens when the Crucible Mother dies.'},
                      {'id': 'door:slag', 'opening': 'open:slag', 'secret': True, 'surface': SURF['bone'],
                       'tile': True, 'notes': 'D01\'s secret: a bone grille in the niche\'s barred back wall.'}],
            'floors': [{'id': 'floor:cool_lava', 'of': 'room:cooling', 'kind': 'lava'},
                       {'id': 'floor:span_lava', 'of': 'room:span', 'kind': 'lava'},
                       {'id': 'floor:crucible_pool', 'of': 'platform:crucible', 'kind': 'lava'}],
            'lights': lights, 'decorations': decorations, 'destructibles': destructibles, 'spawns': spawns, 'monsters': monsters,
            'chests': chests,
            'sounds': [{'id': 'sound:crucible', 'room': 'room:crucible', 'at': [0, 5689], 'height': 48, 'floor_height': -192,
                        'sound': 'hesper/hh_amb_crucible.wav', 'radius': 3200, 'inner_radius': 700, 'volume': 0.64}],
            'exits': [{'id': 'exit:door', 'room': 'room:mouth', 'wall': 'south', 'size': list(EXIT_SIZE),
                       'surface': dict(GRATE), 'to': 'exit:cinder'}]}


def wiring():
    ev = [
        {'id': 'evt:arrive', 'preset': 'text', 'trigger': 'load', 'once': True,
         'text': 'Imp Crucible. The Crucible Mother pours Cinderlings from three vents below.'},
        {'id': 'evt:exit', 'preset': 'exit', 'source': 'exit:door', 'title': 'Cinder Reach'},
        {'id': 'evt:hoard_door', 'preset': 'door', 'source': 'door:hoard', 'title': 'Chitin seal',
         'condition': {'kills': {'group': 20}}, 'locked_text': 'Living chitin. It will not open while the '
                                                                'Crucible Mother lives.', 'action': 'open'},
        {'id': 'evt:enter_crucible', 'preset': 'script', 'trigger': 'step', 'source': 'room:crucible',
         'effects': [{'set': {'var': {'map_var': 'in_crucible'}, 'value': 1}}]},
        {'id': 'evt:leave_crucible', 'preset': 'script', 'trigger': 'step', 'source': 'platform:bridge',
         'sources': ['room:pens', 'room:hoard'], 'effects': [{'set': {'var': {'map_var': 'in_crucible'}, 'value': 0}}]},
        {'id': 'evt:mother_dead', 'preset': 'script', 'trigger': 'timer', 'every': 2, 'once': True,
         'condition': {'kills': {'group': 20}},
         # Lane VO: no text; the Lantern's Douse the Crucible line says it (the map text cut its subtitle).
         'effects': [{'lights_off': 'light:crucible'}],
         'opens': ['door:hoard'],
         'notes': 'Directive "Douse the Crucible" completes by itself on her death (lane W kill hook).'},
    ]
    for c in ('island', 'niche', 'pens', 'hoard', 'slag'):
        ev.append({'id': f'evt:chest_{c}', 'preset': 'chest', 'source': f'chest:{c}', 'title': 'Chest'})
    ev.append({'id': 'evt:slag_door', 'preset': 'door', 'source': 'door:slag', 'title': 'Membrane'})
    for stat in ('might', 'speed'):
        ev.append({'id': f'evt:cask_{stat}', 'preset': 'script', 'source': f'deco:x_cask_{stat}',
                   'effects': [{'lua': f"Hesper.drinkCask('{stat}', {cog('deco:x_cask_' + stat)})"}],
                   'notes': 'Lane K10\'s cask hook (+4 to the drinker, once); no title: the decoration\'s hover '
                            'shows known/drained.'})
    for ang, k in zip(VENT_ANGLES, VENT_KEYS):
        x, y = vent_front(ang, 370)
        ev.append({'id': f'evt:vent_{k}_spawn', 'preset': 'script', 'trigger': 'timer', 'every': 14,
                   'condition': {'all': [{'map_var': 'in_crucible'}, {'not': {'destroyed': f'destructible:vent_{k}'}},
                                         {'not': {'kills': {'group': 20}}}]},
                   'effects': [{'summon': {'slot': 1, 'at': [x, y, F1], 'count': 1, 'group': 21}}],
                   'notes': 'An intact vent pours one Cinderling every 14 s while the party is in the '
                            'crucible and the Mother lives.'})
        ev.append({'id': f'evt:vent_{k}_broken', 'preset': 'script', 'trigger': 'call',
                   'effects': [{'lights_off': f'light:vent_{k}'}, {'show': f'deco:spent_{k}'},
                               {'text': 'The vent caves in and its fire dies.'}]})
    for e in ev:
        if e.get('lua') is None:
            e.pop('lua', None)
    return {'format': 0, 'variables': ['in_crucible'], 'events': ev}


BOSS = 'HH Crucible Mother'                          # lane W monsters.yml row 10039

if __name__ == '__main__':
    dump(os.path.join(HERE, 'rooms.yml'), rooms())
    dump(os.path.join(HERE, 'objects.yml'), objects())
    dump(os.path.join(HERE, 'wiring.yml'), wiring())
    print('wrote rooms.yml objects.yml wiring.yml')
