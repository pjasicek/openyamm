#!/usr/bin/env python3
"""D05 Hall of Sins grown to an L (DECISIONS H-35, H-46): the plan's numbers. Rooms 1-28 are slice 1's core, read
from gen.py's architecture() so they stay exact; rooms 29-69 are the wings. Run it to check the links and redraw
plan.svg, plan.png and the tables in PLAN.md (lane K3)."""
import os
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..'))
from plan_draw import Room, Link, run, rect, ngon, clip  # noqa: E402
import gen  # noqa: E402  (slice 1's generator: only its architecture() is read)

CORE_TEXT = {
    'entry': 'Arrival; exit south. Unchanged.',
    'narthex': 'Unchanged, plus two new doorways: west to the West Ambulatory, east to the East Ambulatory (256 × '
               '288 each, at the narthex\'s ends). Kreegan door guards (slot 2).',
    'procession': 'Unchanged.',
    'nave': 'Unchanged, plus: the Pyre Gate (mover, horn spikes, rect(-384, 3504, 384, 3552), height 1088, sinks '
            '1104 into the floor when the four pyres are lit) closes the Twelve Steps; a balcony opening in the south '
            'wall at 768 (width 512, sill 768 above the nave floor) to the South Loft. Text on first entry: "Four '
            'pyres stand cold in the chapels of the Hall. Light them and the altar stair will open."',
    'altar_steps': 'Unchanged; the Pyre Gate stands at its foot in the nave.',
    'altar': 'Unchanged (the High Pyre, Ward I), plus the Pyre Bridge: a floating platform rect(-576, 4576, 576, '
             '4800), base 352, rise 32, at the gallery level 384, from the west landing to the east landing through '
             'two new doorways (256 × 288) in the altar\'s side walls. Parapets 160 high on both edges (the party must '
             'not drop to the altar before the gate sinks). 1 Pyre-Gog pack (slot 1) on it.',
    'apse': 'Unchanged.',
    'reliquary': 'Unchanged, plus a doorway in its north wall (224 × 288) to the Way of the Eaten.',
}

STAIR_SLOPES = {}
core = []
for i, r in enumerate(gen.architecture()['rooms'], 1):
    key = r['id'].split(':')[1]
    slope = r.get('slope')
    text = CORE_TEXT.get(key, 'Slice 1, unchanged.')
    room = Room(i, r['id'], r['name'], r['outline'], r['floor'], r['ceiling'], r['theme'].split(':')[1] + ' (slice 1)',
                text, kind='boss' if key == 'altar' else 'room',
                slope=slope['toward'] if slope else None, to=slope['to'] if slope else None)
    room.features = {'nave': [('prop', rect(-384, 3504, 384, 3552))],
                     'altar': [('catwalk', rect(-576, 4576, 576, 4800))]}.get(key, [])
    parts = key.split('_')
    if len(parts) == 3 and parts[2].isdigit():
        x = -808 if parts[0] == 'west' else 808
        ymid = 880 if parts[1] == 'south' else 2672
        room.label_at = (x, ymid + (int(parts[2]) - 1) * 520)
    core.append(room)
core_links = []
for o in gen.architecture()['openings']:
    crit = o['id'] in ('open:entry_narthex', 'open:narthex_procession', 'open:procession_nave',
                       'open:nave_altar_steps', 'open:altar_steps_altar', 'open:altar_apse', 'open:apse_reliquary')
    kind = 'gate' if o['id'] == 'open:nave_altar_steps' else ('sealed' if o['id'] == 'open:apse_reliquary' else 'open')
    note = {'open:nave_altar_steps': 'The Pyre Gate (in the nave): sinks when all four pyres burn.',
            'open:apse_reliquary': 'Slice 1: opens when the High Pyre dies.'}.get(o['id'], 'Slice 1.')
    core_links.append(Link(o['from'], o['to'], kind, o['width'], crit, note))

SANCTUM_C = (0, 7829)
CRADLES = [(453, 8282), (-453, 8282), (-453, 7376), (453, 7376)]
HARVEST_WALK = [[1021, 7616], [3584, 7616], [3584, 6880], [4096, 6880], [4096, 8000], [1021, 8000]]

R = Room
wings = [
    R(29, 'room:south_loft', 'South Loft', rect(-1008, -480, 1008, -32), 768, 1104, 'stone',
      'Gallery Ring, upper: joins the two upper choirs over the procession; balcony into the nave (parapet 52 along '
      'the opening). Pyre-Gog firing line: 2 Pyre-Gog packs (slot 1). 2 fire bowls (500) at its ends.'),
    # south-west: the Penitents' Ward
    R(30, 'room:amb_w', 'West Ambulatory', rect(-3008, -1376, -1056, -1056), 0, 448, 'stone',
      'Corridor from the narthex. 1 Kreegan pack (slot 2). 2 fire bowls (500).'),
    R(31, 'room:penitents', 'Hall of Penitents', rect(-4480, -1984, -3040, 256), 0, 640, 'penance',
      'Ceiling level 896 over rect(-4192, -1664, -3328, -64). Chained husks of the eaten on the walls (dressing). 2 '
      'Kreegan packs, 1 Pyre-Gog pack. 4 fire bowls along the middle (600), alternate bays dark.'),
    R(32, 'room:cell', 'Penitent Cell', rect(-4896, -1408, -4512, -1024), 0, 288, 'penance',
      'Ichor cask (Might, blood red). Hoard Gizzard (treasure 5).'),
    R(69, 'room:cell2', 'Penitent Cell', rect(-4896, -1920, -4512, -1536), 0, 288, 'penance',
      'A husk in chains (dressing); 1 Brood pack waits inside.'),
    R(33, 'room:flagellants', "Flagellants' Store", rect(-4896, -512, -4512, -64), 0, 288, 'penance',
      'Secret. Ichor cask (Speed, violet). Hoard Gizzard (treasure 6, 3 items, 3,000 gold).', kind='secret'),
    R(34, 'room:wrath', 'Chapel of Wrath', rect(-4432, 288, -3280, 1568), 0, 768, 'chapel',
      'Pyre Chapel 1, painting h02: a long chapel under bone ribs (beams E-W every 320), chitin pilasters framing '
      'flesh panels. At its north end a stepped dais (platforms rect(-4176, 1184, -3536, 1536) rise 32 and '
      'rect(-4112, 1248, -3600, 1536) base 32 rise 32) with the cold pyre (a horn brazier, K6 `hh_pyre_cold` / lit '
      '`hh_horn_fire_bowl` scaled ×2) at (-3856, 1392); two guardian pedestals (platforms 160 square, rise 96) at '
      '(-4176, 1040) and (-3536, 1040); a membrane panel framed by horns on the north wall behind the pyre. Keeper: '
      'a Pyre Zealot (HH Pyre-Gog C, "Keeper of Wrath", group 51) and 2 Pyre-Magogs (group 51) on the pedestals. War '
      'Coffer (treasure 6). Light: the pyre once lit (1000, [255, 120, 40]); before that 2 fire bowls at the door '
      '(450).', features=[('prop', rect(-4176, 1184, -3536, 1536)), ('pillar', rect(-4256, 960, -4096, 1120)),
                          ('pillar', rect(-3616, 960, -3456, 1120))]),
    R(35, 'room:scorched', 'Scorched Stair', rect(-3248, 746, -1856, 1130), 0, 768, 'stone',
      '12 steps of 32 up to the east, to the West Outer Gallery.', slope='e', to=384),
    # the Gallery Ring's outer arms
    R(36, 'room:outer_w', 'West Outer Gallery', rect(-1824, 448, -1440, 4480), 384, 768, 'stone',
      'Gallery Ring, outer west arm at 384: joins the Scorched Stair, the West Choir Passage and the Charnel Stair. '
      '2 Pyre-Gog packs. 3 fire bowls (500).'),
    R(37, 'room:outer_e', 'East Outer Gallery', rect(1440, 448, 1824, 4480), 384, 768, 'stone',
      'Gallery Ring, outer east arm at 384: joins the Gallery of Pride, the East Choir Passage and the Cloister '
      'Stair. 2 Pyre-Gog packs. 3 fire bowls (500).'),
    # south-east: the Trophy wing
    R(38, 'room:amb_e', 'East Ambulatory', rect(1056, -1376, 3008, -1056), 0, 448, 'stone',
      'Corridor from the narthex. 1 Kreegan pack. 2 fire bowls (500).'),
    R(39, 'room:bell', 'Bell Stair', rect(3040, -1440, 4064, -992), 0, 768, 'stone',
      '12 steps of 32 up to the east. A bone bell hangs over it (dressing).', slope='e', to=384),
    R(40, 'room:trophy', 'Trophy Hall', rect(4096, -1792, 5376, 0), 384, 1024, 'trophy',
      'Ceiling level 1280 over the middle. Trophies of eaten worlds on the walls and hung from beams. 2 Kreegan '
      'packs (Overseers), 1 Pyre-Gog pack. War Coffer (treasure 6). 4 fire bowls (600).'),
    R(41, 'room:trophy_vault', 'Trophy Vault', rect(5408, -1344, 6048, -832), 384, 704, 'trophy',
      'Secret. Ichor cask (Accuracy, cold blue). Hoard Gizzard (treasure 6, 3 items, 4,000 gold).', kind='secret'),
    R(42, 'room:pride', 'Chapel of Pride', rect(4160, 32, 5312, 1312), 384, 1152, 'chapel',
      'Pyre Chapel 2, as Wrath (painting h02): dais at its north end (rect(4416, 928, 5056, 1280) rise 32, '
      'rect(4480, 992, 4992, 1280) base 32 rise 32), the pyre at (4736, 1136), pedestals at (4416, 784) and (5056, '
      '784). Keeper: an Overseer (HH Kreegan C, "Keeper of Pride", group 52) and 2 Troopers. Ichor cask (Personality, '
      'sulphur yellow). War Coffer (treasure 6). Pyre light as in Wrath.',
      features=[('prop', rect(4416, 928, 5056, 1280)), ('pillar', rect(4336, 704, 4496, 864)),
                ('pillar', rect(4976, 704, 5136, 864))]),
    R(43, 'room:pride_gallery', 'Gallery of Pride', rect(1856, 522, 4128, 842), 384, 704, 'stone',
      'Corridor from the East Outer Gallery to the Chapel of Pride. 1 Pyre-Gog pack. 2 fire bowls (500).'),
    # north-west: the Catacombs of the Eaten (lower level)
    R(44, 'room:charnel', 'Charnel Stair', rect(-1824, 4512, -1440, 6176), 384, 768, 'catacomb',
      '32 steps of 36 down to the north (384 → -768); ceiling slopes to -384. Unlit but for the gallery below.',
      slope='n', to=-768),
    R(45, 'room:cat_n', 'North Catacomb', rect(-6016, 6208, -1440, 6656), -768, -256, 'catacomb',
      'Long niche gallery: bone niches both walls (the skull-niche texture). 2 Brood packs (slot 3), 2 Gloamers '
      'placed. Fire bowls every 1024 on alternate sides (450).'),
    R(46, 'room:cat_w', 'West Catacomb', rect(-6016, 2624, -5568, 6176), -768, -256, 'catacomb',
      'Niche gallery. 1 Brood pack. Fire bowls every 1024 (450).'),
    R(47, 'room:cat_s', 'South Catacomb', rect(-5536, 2624, -2016, 3072), -768, -256, 'catacomb',
      'Niche gallery. 1 Brood pack, 1 Gloamer pack placed. Fire bowls (450).'),
    R(48, 'room:cat_e', 'East Catacomb', rect(-2464, 3104, -2016, 6176), -768, -256, 'catacomb',
      'Niche gallery. 1 Brood pack. Fire bowls (450).'),
    R(49, 'room:hunger', 'Chapel of Hunger', rect(-4320, 3104, -3680, 6176), -768, 0, 'chapel',
      'Pyre Chapel 3: a long crypt chapel through the middle of the catacombs (ceiling level 256 over its middle '
      'third). The cold pyre at (-4000, 4640) on a dais (8-gon r 192, rise 64). Keeper: a Gloamer brood-host (HH Gloamer C, '
      '"Keeper of Hunger", group 53) and 4 Gloamers. War Coffer (treasure 6). Pyre light once lit.',
      features=[('prop', ngon((-4000, 4640), 192, 8))]),
    R(50, 'room:black_pool', 'Pool Crossing', rect(-5536, 4192, -4352, 5088), -768, 0, 'catacomb',
      'Painting h03: a square-vaulted crossing between the West Catacomb and the Chapel of Hunger, burial niches in '
      'three tiers on its walls. The Black Ichor Pool at its centre: sunken level 12-gon r 288 at (-4944, 4640), floor '
      '-832, black ichor, the rim prop (K6) with four horn tusks. Light: its glow (height -800, 700, [120, 200, 60], '
      'pulse 0.15), two fire bowls in the niches (300).', features=[('tar', ngon((-4944, 4640), 288, 12))]),
    R(51, 'room:bone_pit', 'Bone Pit', rect(-3168, 3936, -2496, 5344), -1152, -320, 'catacomb',
      'A tar pit full of bones. Entry ledge: level rect(-2752, 3936, -2496, 5344) at -768; flight down from '
      '(-2752, 4100) to (-2950, 4100). Tar floor (tartyl, 12 Body every 2 s) with a bone mound (platform rect(-3040, '
      '4900, -2848, 5216), rise 96): ichor cask (Endurance, sickly green) and Hoard Gizzard (treasure 6). 3 Gloamers '
      'rise from the tar when the party steps down. Light: one fire bowl on the ledge (500).',
      features=[('tar', rect(-3168, 3936, -2752, 5344)), ('level', rect(-2752, 3936, -2496, 5344)),
                ('ground', rect(-3040, 4900, -2848, 5216)), ('flight', ((-2950, 4100), (-2752, 4100)))]),
    R(52, 'room:first_eaten', 'Crypt of the First Eaten', rect(-3072, 6688, -2432, 7264), -768, -384, 'catacomb',
      'Secret. Ichor cask (Intellect, ember orange). Hoard Gizzard (treasure 6, 3 items).', kind='secret'),
    R(53, 'room:ash_crypt', 'Crypt of Ash', rect(-5120, 1984, -4480, 2592), -768, -384, 'catacomb',
      'Burnt remains. 1 Brood pack. Hoard Gizzard (treasure 5). 1 fire bowl (450).'),
    # north-east: the Brood Cloister
    R(54, 'room:cloister_stair', 'Cloister Stair', rect(1856, 3968, 3008, 4352), 0, 768, 'stone',
      '12 steps of 32 down to the east (384 → 0).', slope='w', to=384),
    R(55, 'room:walk_w', 'West Walk', rect(3040, 3712, 3552, 6848), 0, 512, 'cloister',
      'Arcade on the court: three openings (along 0.25, 0.5, 0.75; 384 × 384, arched). 1 Brood pack.'),
    R(56, 'room:walk_s', 'South Walk', rect(3584, 3712, 5632, 4224), 0, 512, 'cloister',
      'Arcade: three openings to the court, one to the Nursery. 1 Brood pack.'),
    R(57, 'room:walk_e', 'East Walk', rect(5664, 3712, 6176, 6848), 0, 512, 'cloister',
      'Arcade: three openings to the court, the Chapel of Greed\'s door. 1 Brood pack.'),
    R(58, 'room:walk_n', 'North Walk', rect(3584, 6336, 5632, 6848), 0, 512, 'cloister',
      'Arcade: three openings to the court; the Harvesters\' Walk at its west end. 1 Brood pack.'),
    R(59, 'room:court', 'Brood Court', rect(3584, 4256, 5632, 6304), 0, 1024, 'court',
      'Open to the red sky (ceiling surface `sky: true`; atmosphere.yml `open_sky`). Egg-pod garden: four flesh '
      'beds (levels rise 32, 512 × 512, one per quarter) with 6 egg clusters (HH Egg Cluster, hatch 2 Brood each '
      'when the party enters the court, as D04), 2 Brood packs, 1 Brood Mother (HH Brood D). Ichor cask (Luck, '
      'pale white) by the central fount. Light: the sky; 4 fire bowls at the bed corners (600).',
      features=[('sky', rect(3584, 4256, 5632, 6304)), ('level', rect(3840, 4512, 4352, 5024)),
                ('level', rect(4864, 4512, 5376, 5024)), ('level', rect(3840, 5536, 4352, 6048)),
                ('level', rect(4864, 5536, 5376, 6048))]),
    R(60, 'room:nursery', 'Brood Nursery', rect(4096, 2880, 5120, 3680), 0, 448, 'nest',
      'Egg sacs on the walls (dressing), 2 egg clusters, 1 Brood pack. Hoard Gizzard (treasure 5). Green glow (500).'),
    R(61, 'room:greed', 'Chapel of Greed', rect(6208, 4640, 7488, 5792), 0, 768, 'chapel',
      'Pyre Chapel 4, as Wrath (painting h02) turned east: dais at its east end (rect(7104, 4896, 7456, 5536) rise '
      '32, rect(7168, 4960, 7456, 5472) base 32 rise 32), the pyre at (7312, 5216), pedestals at (6960, 4896) and '
      '(6960, 5536). Keeper: a Brood Mother (HH Brood D, "Keeper of Greed", group 54) and 2 Brood Stalkers. Hoard '
      'heaped round the pyre (dressing). War Coffer (treasure 6). Pyre light once lit.',
      features=[('prop', rect(7104, 4896, 7456, 5536)), ('pillar', rect(6880, 4816, 7040, 4976)),
                ('pillar', rect(6880, 5456, 7040, 5616))]),
    # north: the Sanctum and the Archive (after Ward I)
    R(62, 'room:way', 'Way of the Eaten', rect(-256, 6008, 256, 6264), 192, 576, 'bone',
      '6 steps of 32 down to the north (192 → 0).', slope='n', to=0),
    R(63, 'room:antechamber', 'Harvest Antechamber', rect(-768, 6296, 768, 6808), 0, 640, 'sanctum',
      'Racks of empty implant cradles (dressing). 2 Kreegan packs (Overseers). 2 fire bowls (600).'),
    R(64, 'room:sanctum', 'The Sanctum', ngon(SANCTUM_C, 1024, 12), 0, 896, 'sanctum',
      'Painting h05. Rib dome (ceiling level 1408, top_scale 0.3; bone beams from the walls to the crown). The '
      'harvest dais: platform 8-gon r 320 at (0, 8400), rise 64, ringed by a glowing channel (a ring of `hh_lavacrt` '
      'floor faces 96 wide round the dais: `floor_surfaces` at its points, or two C-shaped sunken levels at -16), '
      'horn fire bowls round the walls. The Sin-Harvester (boss, group 80) on the dais. Four Ancient implant cradles (destructibles on K6 props, hp 600, '
      'metal) at (±453, 7376) and (±453, 8282), each with a captive husk and a cold blue light (500, [110, 170, '
      '255]). Doors: S open, W and E bolted until he dies, N sealed (the Archive). Lights: 4 cradles, 2 fire bowls '
      'at the dais (700).', kind='boss', spec='ngon((0, 7829), 1024, 12)',
      features=[('ground', ngon((0, 8400), 320, 8)), ('spot', CRADLES)]),
    R(65, 'room:archive', 'Archive of the Eaten', rect(-352, 8850, 2208, 9490), 0, 704, 'archive',
      'Painting h06. Sealed until the Sin-Harvester dies; entered at its west end from the Sanctum, the long axis runs '
      'east. Rib vault (bone beams N-S every 320). Ancient implant cradles in chitin rack frames along both long walls '
      '(K6 props, 7 a side, every 320) over ichor channels (sunken levels rect(-352, 8850, 2208, 8946) and '
      'rect(-352, 9394, 2208, 9490) at -64, hh_ichor). The lit cradle on a plinth (platform 256 × 192, rise 64) at '
      'the east end: the Implant Lectern at (2048, 9170), `Hesper.archiveTerminal()` teaches Implants (K4/K10). '
      'Ichor cask (Accuracy, cold blue). Two War Coffers (treasure 6). Lights: the cradles\' cold blue (4, radius '
      '500, [110, 170, 255]), the channels (pulse).',
      features=[('liquid', rect(-352, 8850, 2208, 8946)), ('liquid', rect(-352, 9394, 2208, 9490)),
                ('prop', rect(1920, 9074, 2176, 9266))]),
    R(66, 'room:west_door', "Harvesters' West Door", rect(-1984, 7616, -1021, 8000), 0, 448, 'sanctum',
      'Bolted from the Sanctum until the Sin-Harvester dies (the shortcut back to the catacombs). 1 fire bowl.'),
    R(67, 'room:bone_stair', 'Bone Stair', rect(-1984, 6688, -1472, 7584), 0, 384, 'catacomb',
      '24 steps of 32 down to the south (0 → -768), to the North Catacomb.', slope='s', to=-768),
    R(68, 'room:harvest_walk', "Harvesters' Walk", HARVEST_WALK, 0, 448, 'sanctum',
      'L-shaped corridor from the Cloister\'s North Walk to the Sanctum\'s east door (bolted until he dies). 1 '
      'Kreegan pack. 3 fire bowls (450).'),
    ]
wings.sort(key=lambda w: w.num)

L = Link
wing_links = [
    L('room:south_loft', 'room:west_south_2', 'open', 208),
    L('room:south_loft', 'room:east_south_2', 'open', 208),
    L('room:south_loft', 'room:nave', 'open', 512, note='Balcony, sill 768 over the nave floor.'),
    L('room:west_landing', 'room:altar', 'open', 256, note='Pyre Bridge doorway, sill 384 (on the bridge).'),
    L('room:altar', 'room:east_landing', 'open', 256, note='Pyre Bridge doorway, sill 384.'),
    L('room:narthex', 'room:amb_w', 'open', 256, True),
    L('room:amb_w', 'room:penitents', 'open', 256, True),
    L('room:penitents', 'room:cell', 'door', 192),
    L('room:penitents', 'room:cell2', 'door', 192),
    L('room:penitents', 'room:flagellants', 'secret', 192, note='Stone leaf in the wall texture; perception 15.'),
    L('room:penitents', 'room:wrath', 'open', 320, True),
    L('room:wrath', 'room:scorched', 'open', 256, True),
    L('room:scorched', 'room:outer_w', 'open', 256, True),
    L('room:outer_w', 'room:west_passage', 'open', 256, True),
    L('room:outer_e', 'room:east_passage', 'open', 256, True),
    L('room:narthex', 'room:amb_e', 'open', 256),
    L('room:amb_e', 'room:bell', 'open', 256),
    L('room:bell', 'room:trophy', 'open', 256),
    L('room:trophy', 'room:trophy_vault', 'secret', 192, note='Behind a hanging trophy; perception 15.'),
    L('room:trophy', 'room:pride', 'open', 320),
    L('room:outer_e', 'room:pride_gallery', 'open', 256, True),
    L('room:pride_gallery', 'room:pride', 'open', 256, True),
    L('room:outer_w', 'room:charnel', 'open', 320, True),
    L('room:charnel', 'room:cat_n', 'open', 320, True),
    L('room:cat_w', 'room:cat_n', 'open', 320),
    L('room:cat_w', 'room:cat_s', 'open', 320),
    L('room:cat_s', 'room:cat_e', 'open', 320),
    L('room:cat_e', 'room:cat_n', 'open', 320),
    L('room:cat_n', 'room:hunger', 'open', 320, True),
    L('room:cat_s', 'room:hunger', 'open', 320),
    L('room:cat_w', 'room:black_pool', 'open', 320),
    L('room:black_pool', 'room:hunger', 'open', 320),
    L('room:cat_e', 'room:bone_pit', 'open', 256, note='Onto the ledge (-768).'),
    L('room:cat_n', 'room:first_eaten', 'secret', 192, note='Niche wall leaf; perception 15.'),
    L('room:cat_s', 'room:ash_crypt', 'open', 224),
    L('room:outer_e', 'room:cloister_stair', 'open', 256, True),
    L('room:cloister_stair', 'room:walk_w', 'open', 256, True),
    L('room:walk_w', 'room:court', 'open', 384, True, note='Arcade, three openings (along 0.25, 0.5, 0.75).'),
    L('room:walk_s', 'room:court', 'open', 384, note='Arcade, three openings.'),
    L('room:walk_e', 'room:court', 'open', 384, True, note='Arcade, three openings.'),
    L('room:walk_n', 'room:court', 'open', 384, note='Arcade, three openings.'),
    L('room:walk_w', 'room:walk_s', 'open', 448),
    L('room:walk_e', 'room:walk_s', 'open', 448),
    L('room:walk_w', 'room:walk_n', 'open', 448),
    L('room:walk_e', 'room:walk_n', 'open', 448),
    L('room:walk_s', 'room:nursery', 'open', 256),
    L('room:walk_e', 'room:greed', 'open', 320, True),
    L('room:reliquary', 'room:way', 'open', 224, True),
    L('room:way', 'room:antechamber', 'open', 384, True),
    L('room:antechamber', 'room:sanctum', 'open', 384, True),
    L('room:sanctum', 'room:archive', 'sealed', 320, True, note='Iris; opens when the Sin-Harvester (group 80) dies.'),
    L('room:sanctum', 'room:west_door', 'sealed', 256, note='Bolted until he dies: shortcut to the catacombs.'),
    L('room:west_door', 'room:bone_stair', 'open', 320),
    L('room:bone_stair', 'room:cat_n', 'open', 320),
    L('room:sanctum', 'room:harvest_walk', 'sealed', 256, note='Bolted until he dies: shortcut to the cloister.'),
    L('room:harvest_walk', 'room:walk_n', 'open', 384),
]

CRIT = ['room:entry', 'room:narthex', 'room:amb_w', 'room:penitents', 'room:wrath', 'room:scorched', 'room:outer_w',
        'room:charnel', 'room:cat_n', 'room:hunger', 'room:cat_n', 'room:charnel', 'room:outer_w', 'room:west_passage',
        'room:west_landing', 'room:altar', 'room:east_landing', 'room:east_passage', 'room:outer_e',
        'room:pride_gallery', 'room:pride', 'room:pride_gallery', 'room:outer_e', 'room:cloister_stair',
        'room:walk_w', 'room:court', 'room:walk_e', 'room:greed', 'room:walk_e', 'room:court', 'room:walk_w',
        'room:cloister_stair', 'room:outer_e', 'room:east_passage', 'room:east_north_1', 'room:east_south_1',
        'room:east_first_stair', 'room:narthex', 'room:procession', 'room:nave', 'room:altar_steps', 'room:altar',
        'room:apse', 'room:reliquary', 'room:way', 'room:antechamber', 'room:sanctum', 'room:archive']

plan = {
    'title': 'D05 Hall of Sins (L) · hh_d05.blv',
    'subtitle': 'Rooms 1-28: slice 1\'s core (H-46); its side bays stack three floors (0, 384, 768), numbered bottom '
                'to top. 29-69: the wings. Numbers = PLAN.md room table.',
    'rooms': core + wings, 'links': core_links + wing_links, 'start': 'room:entry', 'critical': CRIT,
    'exit': ('room:entry', (0, -2169)),
}

if __name__ == '__main__':
    errs = run(plan, HERE)
    sys.exit(1 if errs else 0)
