#!/usr/bin/env python3
"""D10 Storm Spire (M, map 2): the plan's numbers. Run it to check the links and redraw plan.svg, plan.png and the
tables in PLAN.md. The builder writes gen.py from these outlines and heights (lane K3b).

The spire is a square spiral round one tall room, the Coil Well: ramps 512 wide (one path room per half-turn, rising
512) alternate with flat landings on the west and east sides; three side columns (west, east, north) hold the side
rooms. Floors stack, so the drawing has one panel per turn."""
import os
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from plan_draw import Room, Link, run, rect, ngon  # noqa: E402

# The spiral: the well is 1,536 square; the ramp band runs 800-1,312 from the centre (centre line 1,056); landings
# sit on the west and east sides between y -320 and 320; ramps end 32 short of them (y -352 / 352).
WELL = rect(-768, -768, 768, 768)
SOUTH = [[-1056, -352], [-1056, -1056], [1056, -1056], [1056, -352]]   # half-turn west → south → east
NORTH = [[1056, 352], [1056, 1056], [-1056, 1056], [-1056, 352]]       # half-turn east → north → west
LAND_W = rect(-1312, -320, -800, 320)
LAND_E = rect(800, -320, 1312, 320)
CROWN = [[-768, -768], [768, -768], [768, 352], [1312, 352], [1312, 1792], [800, 2400], [-800, 2400],
         [-1312, 1792], [-1312, 352], [-768, 352]]
HATCH = [[-2368, -448], [-1344, -448], [-1344, 448], [-1920, 448], [-2368, 0]]
RELAY = ngon((1994, 0), 704, 8)
POOL = ngon((-1984, -96), 320, 12)
STRIKES = [(-480, -480), (480, -480), (-960, 640), (960, 640), (-640, 1280), (640, 1280), (-480, 1920),
           (480, 1920)]
TURRETS_CROWN = [(-1120, 560), (1120, 560), (-1120, 1600), (1120, 1600)]
RAMP_CEIL = 448        # head room over every ramp and landing (ceilings slope with the ramps' floors)

R = Room


def ramp(num, rid, name, path, floor, theme, contents, label_at=None):
    """A half-turn ramp: path room 512 wide rising 512 along its path; ceiling 448 over the high end (the builder
    slopes it with the floor: ceiling_slope to floor + 448 at the low end)."""
    return R(num, rid, name, None, floor, floor + 512 + RAMP_CEIL, theme, contents, slope='path', to=floor + 512,
             path=path, width=512, label_at=label_at)


rooms = [
    # ---- the base (0), Ancient
    R(1, 'room:hatch', 'Causeway Hatch', HATCH, 0, 768, 'ancient',
      'Arrival; exit in the angled west wall (the Ancient pressure hatch, `hh_hatch` on both faces, 192 × 256 as D03). '
      'The Kreegan guard post: 2 Kreegan Troopers (placed, group 40) and 2 horn fire bowls (500, orange) by the inner '
      'doorway; the hatch room\'s own alloy lamps are dead but one (`hh_alloylt` panel over the exit, 350, cold blue '
      '[140, 190, 255], flicker). The storm\'s thunder is loudest here (sound hh_amb_storm, radius 2500).'),
    R(2, 'room:w0', 'Base Landing', LAND_W, 0, 640, 'ancient',
      'Four ways: the hatch (west), the Coil Well (east, a 384 arch), the Machine Gallery (north) and the first ramp '
      '(south). 1 machine pack (slot 3). Light: an `hh_alloylt` lamp panel on its west wall (400, cold blue). The '
      'Grounding Rod teleport lands here (at (-1056, 0), facing east).'),
    R(3, 'room:well', 'The Coil Well', WELL, 0, 3520, 'well',
      'One room from the floor to the crown (painting d10_a looks up it). The coil (see Themes) at the centre: '
      'octagonal column r 224 rising through the crown floor, glowing trim drums, a floating winding up to 2,048, horn '
      'struts above. Floor: a ring of `hh_alloyfl` deck round the coil\'s base with four `hh_grate` floor grates '
      '(glowing) at the coil\'s foot. Every ramp and landing looks in through a balcony window (parapet 160). 1 '
      'Lancer pack (slot 1) round the coil\'s base. Lights: the coil (five, green-white, height 400-3,400, 1,400, '
      'pulse). Every 20 s while the Ward stands: a discharge up the coil (shake 0.15 for 0.8 s, the crackle sound, '
      'all coil lights flare 1.4 for 0.3 s).',
      features=[('pillar', ngon((0, 0), 224, 8)), ('level', ngon((0, 0), 448, 16))], label_at=(0, -520)),
    R(4, 'room:gallery', 'Machine Gallery', None, 0, 448, 'ancient',
      'Path room under the first north ramp (its ceiling 448 is that ramp\'s floor less 64). The Ancient machine '
      'gallery: `hh_wariron` machine bays on the outer wall, arches into the Coil Well on the inner wall (three, 256 '
      'wide, at x -512, 0, 512). 2 machine packs (slot 3). Lights: `hh_alloytr` strips at 256 on the outer wall '
      '(glowing), 3 alloy lamp panels (350, cold blue, one flickering).', slope=None, path=NORTH, width=512),
    R(5, 'room:bank', 'Capacitor Bank', rect(-896, 1344, 896, 2240), 0, 896, 'ancient',
      'Rows of dead Ancient capacitors (`hh_wariron` blocks 256 × 128 × 384 as low platforms in three rows, built '
      'geometry). 2 Grafted Wardens (machines C, placed, stationary, group 41) at the far end; 1 machine pack. Breach '
      'Cache (treasure 6, 3 items). Lights: 4 alloy lamp panels (400, cold blue), two dead.',
      features=[('pillar', rect(x, y, x + 256, y + 128)) for x in (-640, -128, 384) for y in (1600, 1920)]),
    R(6, 'room:grounding', 'Grounding Room', LAND_E, 0, 448, 'ancient',
      'Low service room under the Relay Landing: the coil\'s grounding bus (a `hh_alloytr` trench in the floor, '
      'glowing). Arch west into the Coil Well. 1 machine pack. The Maintenance Crawl\'s secret panel is in its east '
      'wall (`hh_wariron`, perception 15). Light: the trench (250, cold blue, along its length).',
      label_at=(1056, -200)),
    R(7, 'room:crawl', 'Maintenance Crawl', rect(1344, -256, 1856, 256), 0, 320, 'ancient',
      'Secret. A cramped Ancient service bay. Ichor cask (Intellect, ember orange). Breach Cache (treasure 6, 3 items, '
      '3,000 gold). Light: one alloy lamp panel (300, cold blue).', kind='secret', label_at=(1600, -170)),
    # ---- turn 1 (0 → 1,024), Ancient
    ramp(8, 'room:r1a', 'Alloy Ramp South', SOUTH, 0, 'ancient_ramp',
         'Half-turn 0 → 512, slits every 512 on the outer wall, balcony window into the well along the south side '
         '(1,024 wide, parapet 160). 1 Lancer pack (slot 1) at the south-east corner. Lights: the slits.'),
    R(9, 'room:e1', 'Relay Landing', LAND_E, 512, 512 + RAMP_CEIL, 'ancient',
      'Lightning Turret B (placed, group 91) at the well window: it fires across the coil at the party on the far '
      'ramps. 1 Kreegan pack (slot 2). Light: the turret\'s coil (300, green-white, pulse).'),
    R(10, 'room:relay', 'Relay Room', RELAY, 512, 1280, 'ancient',
      'Octagonal Ancient relay chamber (painting d10_b). The bulkhead console (K6 `hh_ancient_console`, cold blue '
      'screen) on the east side: click: opens `door:bulkhead` (text "The console wakes. Far above, a bulkhead '
      'unseals."). 2 Corrupted Sentinels (machines B, placed, group 42) flank it. Ichor cask (Accuracy, cold blue). '
      'Lights: the console (300, cold blue), 4 alloy lamp panels (400) on alternate sides, an `hh_alloytr` ring at '
      '256.', spec='ngon((1994, 0), 704, 8)'),
    ramp(11, 'room:r1b', 'Alloy Ramp North', NORTH, 512, 'ancient_ramp',
         'Half-turn 512 → 1,024, slits, balcony window into the well along the north side. 1 machine pack (slot 3). '
         'Lights: the slits.', label_at=(-1056, 704)),
    R(12, 'room:w1', 'Bulkhead Landing', LAND_W, 1024, 1024 + RAMP_CEIL, 'graft',
      'Where the Ancient machine meets the hive: the Graft Bulkhead (an Ancient pressure door half fused with flesh, '
      '`hh_hatch` framed by `hh_graft`) shuts the south ramp until the Relay Room\'s console opens it. Locked text: '
      '"The bulkhead is sealed. Its lock glows blue, waiting for a signal from below." 1 Kreegan pack. Light: the '
      'bulkhead\'s blue pilot (250).'),
    R(13, 'room:breach', 'The Flesh Breach', rect(-2496, -640, -1344, 512), 1024, 1792, 'graft',
      'Where the hive broke through the hull and grew in: torn alloy plates (`hh_wariron` platforms tilted as '
      'debris) and flesh pouring through a rent in the west wall. The Black Ichor Pool: sunken level 12-gon r 320 at '
      '(-1984, -96), floor 960, black ichor (liquid), the pool-rim prop (`deco:x_pool_black`); click: '
      '`Hesper.blackIchorPool()`. 1 Lancer pack, 1 Kreegan pack. Hoard Gizzard (treasure 6). Lights: the pool\'s '
      'sickly glow (height 1000, 800, [120, 200, 60], pulse 0.15), 2 glow sacs (K6, 450, pale red).',
      features=[('tar', POOL)]),
    # ---- turn 2 (1,024 → 2,048), the graft
    ramp(14, 'room:r2a', 'Grafted Ramp South', SOUTH, 1024, 'graft_ramp',
         'Half-turn 1,024 → 1,536 behind the Graft Bulkhead, slits, balcony window. 1 Lancer pack. Flesh creeps over '
         'the deck from the west end. Lights: slits and 2 glow sacs (400).'),
    R(15, 'room:e2', 'Seized Landing', LAND_E, 1536, 1536 + RAMP_CEIL, 'graft',
      'Lightning Turret B (group 91) at the well window. 1 Kreegan pack. Light: the turret\'s coil (300, pulse).'),
    R(16, 'room:coolant', 'Coolant Tank', rect(1344, -640, 2496, 640), 1536, 2304, 'graft',
      'An Ancient coolant tank the Kreegan filled with hive ichor: sunken level rect(1600, -512, 2368, 512) at 1472, '
      'ichor (`hh_ichor`, liquid; 10 Fire every 2 s while in it; the Kreegan are immune), an alloy catwalk across it '
      '(platform rect(1600, -96, 2368, 96), rise 64) to a Spoils Cage (treasure 6) on the east rim. 1 Lancer pack, 1 '
      'Kreegan Overseer (placed). Lights: the ichor (2 at height 1500, 900, [235, 52, 36], pulse 0.2).',
      features=[('liquid', rect(1600, -512, 2368, 512)), ('catwalk', rect(1600, -96, 2368, 96))]),
    ramp(17, 'room:r2b', 'Grafted Ramp North', NORTH, 1536, 'graft_ramp',
         'Half-turn 1,536 → 2,048, slits, balcony window. 1 Kreegan pack. The last alloy gives way to chitin at its '
         'west end. Lights: slits, 2 glow sacs.', label_at=(1056, 704)),
    R(18, 'room:w2', 'Hive Landing', LAND_W, 2048, 2048 + RAMP_CEIL, 'hive',
      'Lightning Turret B (group 91) at the well window. 1 Lancer pack. Light: the turret, 1 horn fire bowl (450).'),
    R(19, 'room:loft', 'Lancer Barracks', rect(-2624, -512, -1344, 640), 2048, 2816, 'hive',
      'Hive bays with lance racks (dressing). 2 Lancer packs (slot 1), 1 Kreegan Overseer (placed). War Coffer '
      '(treasure 6). Lights: 4 horn fire bowls (600), alternate bays dark.'),
    # ---- turn 3 (2,048 → 3,072), Kreegan
    ramp(20, 'room:r3a', 'Chitin Ramp South', SOUTH, 2048, 'hive_ramp',
         'Painting d10_c (the concept\'s view): half-turn 2,048 → 2,560, horn spikes on the parapet, slits, balcony '
         'window onto the coil. 1 Kreegan pack. Lights: slits, 2 fire bowls at the corners (450).'),
    R(21, 'room:e3', 'Storm Landing', LAND_E, 2560, 2560 + RAMP_CEIL, 'hive',
      'Lightning Turret B (group 91) at the well window; 1 Lancer pack. Lights: the turret, 1 fire bowl.'),
    R(22, 'room:balcony', 'Storm Balcony', rect(1344, -448, 2240, 448), 2560, 3328, 'crown',
      'Open to the sky (the storm overhead, `open_sky`): a chitin balcony over the lava sea with four lightning rods '
      '(horn pillars 64 square, 512 high, `hh_horn`) on its rim. A taste of the crown: two strike rings (plates 8-gon '
      'r 128 at (1700, -200) and (1900, 250)) flare 1.5 s before lightning hits them (Air 40 to anyone on them), '
      'every 8 s. 2 Heavy Lancers (HH Lancer B, placed). Lights: the rods\' tips (300, green-white, flash with each '
      'strike).',
      features=[('pillar', rect(x, y, x + 64, y + 64)) for x, y in ((2144, -416), (2144, 352), (1376, -416),
                                                                   (1376, 352))] +
               [('level', ngon((1700, -200), 128, 8)), ('level', ngon((1900, 250), 128, 8))]),
    ramp(23, 'room:r3b', 'Chitin Ramp North', NORTH, 2560, 'hive_ramp',
         'Half-turn 2,560 → 3,072, slits, balcony window. 1 Lancer pack (Crown Lancers). Lights: slits, fire bowls.'),
    R(24, 'room:w3', 'Horn Landing', LAND_W, 3072, 3072 + RAMP_CEIL, 'hive',
      'Last landing of the spiral: its window looks straight into the coil\'s top under the crown. 1 Kreegan pack '
      '(Overseers). Iris door west to the Vestry. Lights: 2 horn fire bowls (500).'),
    R(25, 'room:vestry', "Conductor's Vestry", rect(-2368, -448, -1344, 448), 3072, 3712, 'hive',
      'The Conductor\'s robing room: a horn rack of conducting staves, a bone lectern. 2 Crown Lancers (HH Lancer C, '
      'placed). Ichor cask (Personality, sulphur yellow). War Coffer (treasure 6). The Lightning Cache\'s secret leaf '
      'is in the west wall (a chitin plate, perception 20). Lights: 2 fire bowls (500), a caged coil spark on the '
      'lectern (250, green-white, pulse).'),
    R(26, 'room:cache', 'Lightning Cache', rect(-2880, -256, -2400, 256), 3072, 3392, 'hive',
      'Secret. Ichor cask (Speed, violet). Hoard Gizzard (treasure 6, 3 items, 5,000 gold). Light: a caged spark '
      '(250).', kind='secret'),
    # ---- the crown (3,072 → 3,584)
    ramp(27, 'room:r4a', 'Crown Ramp', SOUTH, 3072, 'hive_ramp',
         'The last half-turn, 3,072 → 3,584; its slits are wide here (128) and the storm is loud. 1 Lancer pack (slot '
         '1, Crown Lancers). Text at its foot (step plate, once): "Above, the storm is being drawn into the spire."'),
    R(28, 'room:e4', 'Crown Landing', LAND_E, 3584, 4032, 'hive',
      'The threshold: a horn arch west onto the crown. Step plate (once) starts the fight (see the boss). Lights: 2 '
      'fire bowls (500).'),
    R(29, 'room:crown', 'The Storm Crown', CROWN, 3584, 4608, 'crown',
      'Painting d10_d. Open to the storm (sky ceiling). The coil\'s tip rises through the floor at (0, 0) and carries '
      'Ward Heart III in its rib cage (`hh_ward_cage` + `hh_ward_heart`, destructible hp 1,200, glass) with its beam '
      'rising into the clouds. The Conductor\'s dais: platform rect(-384, 1664, 384, 2176) rise 64, then rect(-256, '
      '1792, 256, 2176) base 64 rise 64; the Conductor (boss, group 90, leash 900 round (0, 1984)). Lightning '
      'Turrets B (group 91) on four rim pedestals (platforms 192 square, rise 96) at (-1120, 560), (1120, 560), '
      '(-1120, 1600), (1120, 1600). 2 Crown Lancers (placed, group 92) at the dais steps. Eight strike rings '
      '(plates, 8-gon r 160, `hh_chitfl`) round the floor. The Grounding Rod: a plate rect(-128, -704, 128, -512) '
      'south of the coil (works after the Ward breaks). Lights: the Ward Heart (height 3800, 1,600, [255, 40, 30], '
      'pulse 0.3), the coil tip (green-white, 1,200, pulse), 4 horn fire bowls on the rim (600), lightning flashes '
      '(the map\'s weather flashes do not reach a BLV: two lights at height 4400, 3,000, [200, 255, 200], off, flashed '
      'by the strike timer).', kind='boss', label_at=(0, 1450),
      features=[('pillar', ngon((0, 0), 224, 8)), ('prop', ngon((0, 0), 384, 8)),
                ('level', rect(-384, 1664, 384, 2176)), ('level', rect(-256, 1792, 256, 2176)),
                ('level', rect(-128, -704, 128, -512))] +
               [('level', ngon(c, 160, 8)) for c in STRIKES] +
               [('level', rect(x - 96, y - 96, x + 96, y + 96)) for x, y in TURRETS_CROWN]),
]

L = Link
links = [
    L('room:hatch', 'room:w0', 'open', 320, True),
    L('room:w0', 'room:well', 'open', 384, note='Arch into the well\'s floor.'),
    L('room:w0', 'room:gallery', 'open', 448),
    L('room:w0', 'room:r1a', 'open', 448, True),
    L('room:gallery', 'room:well', 'open', 768, note='Three arches 256 wide (along 0.33, 0.5, 0.67).'),
    L('room:gallery', 'room:bank', 'door', 320, note='Ancient hatch (hh_hatch), opens both ways.'),
    L('room:gallery', 'room:grounding', 'open', 448),
    L('room:grounding', 'room:well', 'open', 384),
    L('room:grounding', 'room:crawl', 'secret', 192, note='Machine panel (hh_wariron); perception 15.'),
    L('room:r1a', 'room:well', 'open', 1024, note='Balcony window, parapet 160 (H-55 jump test).'),
    L('room:r1a', 'room:e1', 'open', 448, True),
    L('room:e1', 'room:well', 'open', 512, note='Turret window, parapet 160.'),
    L('room:e1', 'room:relay', 'open', 320, True, note='The console opens the Graft Bulkhead.'),
    L('room:e1', 'room:r1b', 'open', 448, True),
    L('room:r1b', 'room:well', 'open', 1024, note='Balcony window, parapet 160.'),
    L('room:r1b', 'room:w1', 'open', 448, True),
    L('room:w1', 'room:well', 'open', 512, note='Window, parapet 160.'),
    L('room:w1', 'room:breach', 'open', 320),
    L('room:w1', 'room:r2a', 'gate', 448, True, note='The Graft Bulkhead: opened by the Relay Room\'s console.'),
    L('room:r2a', 'room:well', 'open', 1024, note='Balcony window, parapet 160.'),
    L('room:r2a', 'room:e2', 'open', 448, True),
    L('room:e2', 'room:well', 'open', 512, note='Turret window, parapet 160.'),
    L('room:e2', 'room:coolant', 'open', 320),
    L('room:e2', 'room:r2b', 'open', 448, True),
    L('room:r2b', 'room:well', 'open', 1024, note='Balcony window, parapet 160.'),
    L('room:r2b', 'room:w2', 'open', 448, True),
    L('room:w2', 'room:well', 'open', 512, note='Turret window, parapet 160.'),
    L('room:w2', 'room:loft', 'open', 320),
    L('room:w2', 'room:r3a', 'open', 448, True),
    L('room:r3a', 'room:well', 'open', 1024, note='Balcony window, parapet 160.'),
    L('room:r3a', 'room:e3', 'open', 448, True),
    L('room:e3', 'room:well', 'open', 512, note='Turret window, parapet 160.'),
    L('room:e3', 'room:balcony', 'open', 320),
    L('room:e3', 'room:r3b', 'open', 448, True),
    L('room:r3b', 'room:well', 'open', 1024, note='Balcony window, parapet 160.'),
    L('room:r3b', 'room:w3', 'open', 448, True),
    L('room:w3', 'room:well', 'open', 512, note='Window onto the coil\'s top, parapet 160.'),
    L('room:w3', 'room:vestry', 'iris', 320),
    L('room:vestry', 'room:cache', 'secret', 192, note='Chitin plate; perception 20.'),
    L('room:w3', 'room:r4a', 'open', 448, True),
    L('room:r4a', 'room:e4', 'open', 448, True),
    L('room:e4', 'room:crown', 'open', 384, True, note='Horn arch west onto the crown.'),
]

BANDS = [  # the spire's own floor bands (six fit the legend): Ancient blue-grey → graft → Kreegan red
    (-99999, '#33465a', '0 (base, Ancient)'),
    (256, '#3b5874', '512 (Ancient)'),
    (768, '#556266', '1,024-1,536 (graft)'),
    (1792, '#6a4a46', '2,048 (Kreegan)'),
    (2304, '#7a3d38', '2,560-3,072 (Kreegan)'),
    (3328, '#9a6a2a', '3,584 (the crown)'),
]

plan = {
    'title': 'D10 Storm Spire (M) · hh_d10.blv',
    'subtitle': 'A square spiral round the Ancient conductor coil, Ancient below, Kreegan above; Ward III and the '
                'Conductor on the Storm Crown. Numbers = PLAN.md room table.',
    'rooms': rooms, 'links': links, 'start': 'room:hatch',
    'critical': ['room:hatch', 'room:w0', 'room:r1a', 'room:e1', 'room:relay', 'room:e1', 'room:r1b', 'room:w1',
                 'room:r2a', 'room:e2', 'room:r2b', 'room:w2', 'room:r3a', 'room:e3', 'room:r3b', 'room:w3',
                 'room:r4a', 'room:e4', 'room:crown'],
    'exit': ('room:hatch', (-2144, 224)),
    'bands': BANDS,
    'panels': [('Base and turn 1: Ancient (0 → 1,024)', 0, 1000),
               ('Turn 2: the graft (1,024 → 2,048)', 1001, 2047),
               ('Turn 3: Kreegan (2,048 → 3,072)', 2048, 3071),
               ('The crown (3,072 → 3,584)', 3072, 4000)],
    'panel_columns': 2,
}

if __name__ == '__main__':
    errs = run(plan, HERE)
    sys.exit(1 if errs else 0)
