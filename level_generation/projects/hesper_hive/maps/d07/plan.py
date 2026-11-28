#!/usr/bin/env python3
"""D07 Ossuary of the Eaten (M, Ward II): the plan's numbers. Run it to check the links and redraw plan.svg, plan.png
and the tables in PLAN.md. The builder writes gen.py from these outlines and heights (lane K3)."""
import os
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from plan_draw import Room, Link, run, rect, ngon, clip  # noqa: E402

PELVIS_C = (3585, -333)
PELVIS = ngon(PELVIS_C, 1536, 16)
ISLAND = ngon(PELVIS_C, 512, 12)
TEETH = [rect(x - 48, y - 48, x + 48, y + 48) for x in (-1088, -832, -576, -320) for y in (-400, 400)]

R = Room
rooms = [
    R(1, 'room:jaws', 'The Jaws', rect(-1280, -512, 0, 512), 0, 448, 'fossil',
      'Arrival; exit in the east wall to Kreegfall (the fossil\'s mouth). Two rows of teeth: bone pillars 96 square '
      'at x = -1088, -832, -576, -320, y = ±400. 2 Overseers (slot 2 marker). 2 fire bowls inside the teeth (600).',
      features=[('pillar', t) for t in TEETH]),
    R(2, 'room:tooth_store', 'Tooth Store', rect(-1024, -1088, -384, -544), 0, 320, 'ossuary',
      'Pulled teeth stacked as trophies. Hoard Gizzard (treasure 5). 1 fire bowl (450).'),
    R(3, 'room:palate', 'Palate Hall', rect(-3072, -768, -1312, 768), 0, 896, 'fossil',
      'Painting d07_a, the skull hall. Six transverse bone ridges (beams N-S at x = -1536, -1792, ..., -2816, bottom '
      '640, depth 96, width 96). The west wall is the skull\'s face from inside: a relief of bone (K6 dressing or '
      'panels) round the jaw door to the Brain Case, with two glowing eye pits above it (shallow wall panels of an '
      'emissive red membrane, 384 × 256, at height 448, either side of x = -3072, y ±420). A gallery along the north '
      'wall: level rect(-3072, 448, -1312, 768) at 320 with a bone parapet (64), reached by a flight from (-1450, '
      '-100) to (-1450, 448); the North Eye Socket opens off it. An ichor channel N-S across the hall: sunken level '
      'rect(-2368, -768, -2112, 448) at -64 (hh_ichor, harmless, glowing), crossed by a rib bridge (floating platform '
      'rect(-2432, -160, -2048, 160), base 0, rise 24, or K6\'s rib-bridge prop). A ladder on the south wall at x '
      '-2192 (0 → 320) to a bone leaf: the South Eye Socket. 2 Kreegan packs (slot 2). Lights: 2 fire bowls on the '
      'gallery (500), the eye pits\' red glow (2 × 500, [255, 40, 30]), the channel (height -40, 600, pulse).',
      features=[('level', rect(-3072, 448, -1312, 768)), ('flight', ((-1450, -100), (-1450, 448))),
                ('liquid', rect(-2368, -768, -2112, 448)), ('catwalk', rect(-2432, -160, -2048, 160))]),
    R(4, 'room:eye_n', 'North Eye Socket', rect(-2560, 800, -1824, 1440), 320, 704, 'fossil',
      'Off the palate\'s north gallery (opening sill 320). Ichor cask (Intellect, ember orange). A Bile '
      'Bloat nests here. Dim: a crack of red sky in its roof (sky surface 128 × 128 over (-2192, 1200)).'),
    R(5, 'room:eye_s', 'South Eye Socket', rect(-2560, -1440, -1824, -800), 320, 704, 'fossil',
      'Secret: the ladder leads to a bone wall that is a secret door. Hoard Gizzard (treasure 6, 3 items, 3,000 '
      'gold).', kind='secret'),
    R(6, 'room:brain', 'The Brain Case', ngon((-4031, 0), 960, 12), 0, 640, 'ossuary',
      'Dome (ceiling level 1024, top_scale 0.3). The Ossuary proper: twelve wall niches (panels of the skull-niche '
      'texture) holding the skulls of eaten races. Ichor cask (Personality, sulphur yellow). 1 Kreegan pack, 1 Bile '
      'Bloat. Lights: 3 fire bowls round the centre (600), dark dome.', spec='ngon((-4031, 0), 960, 12)'),
    R(7, 'room:foramen', 'Foramen Stair', rect(-4255, -1983, -3807, -959), 0, 384, 'fossil',
      '12 steps of 32 down to the south, out through the skull\'s back hole. Unlit.', slope='s', to=-384),
    R(8, 'room:atlas', 'Atlas Bridge', rect(-4927, -3775, -3135, -2015), -768, 256, 'tar',
      'First tar lake (tar floor, `tartyl`, liquid; 12 Body damage every 2 s while in it). Vertebra bridge: level '
      'rect(-4223, -3775, -3839, -2015) at -384, with three wider vertebra pads (platforms rise 24, 512 × 160) at y '
      '-2400, -2900, -3400. Shores at -704: levels rect(-4927, -3775, -4543, -2015) and rect(-3519, -3775, -3135, '
      '-2015); a flight from each shore up to the bridge at y -3600. Stepping on the bridge (once): 3 Gloamers rise '
      'from the tar. Lights: fire bowls at both bridge ends (600).',
      features=[('tar', rect(-4543, -3775, -4223, -2015)), ('tar', rect(-3839, -3775, -3519, -2015)),
                ('catwalk', rect(-4223, -3775, -3839, -2015)), ('level', rect(-4927, -3775, -4543, -2015)),
                ('level', rect(-3519, -3775, -3135, -2015)),
                ('flight', ((-4600, -3600), (-4223, -3600))), ('flight', ((-3462, -3600), (-3839, -3600)))]),
    R(9, 'room:nest', 'Gloamer Nest', rect(-5727, -3327, -4959, -2463), -704, -320, 'tar',
      'Off the west shore. 3 Gloamers placed (HH Gloamer B). Hoard Gizzard (treasure 6). Unlit but for the shore '
      'bowl\'s spill.'),
    R(10, 'room:nave', 'Ossuary Nave', rect(-4671, -4687, -2847, -3807), -384, 448, 'ossuary',
      'Painting d07_b. A long hall inside the vertebrae: both long walls three tiers of skull niches (three bands '
      'of the skull-niche texture, 256 each, from 0 to 768 over the floor; a small ember bowl in every niche is the '
      'texture\'s own glow), bone ribs across the vault every 384. A glowing ichor trough down the middle: sunken level '
      'rect(-4543, -4311, -2975, -4183) at -448 (hh_ichor). The jaw door to the Spinal Descent at its east end '
      '(the hall\'s view axis). Entered from the Atlas Bridge through the north wall at the west end. 2 Kreegan packs '
      '(slot 2). Lights: the trough (3 at height -420, 600, [255, 60, 90], pulse), 2 fire bowls by the jaw door.',
      features=[('liquid', rect(-4543, -4311, -2975, -4183))]),
    R(11, 'room:descent', 'Spinal Descent', rect(-2815, -4615, -2335, -4247), -384, 256, 'fossil',
      '8 steps of 32 down to the east.', slope='e', to=-640),
    R(12, 'room:cathedral', 'Rib Cathedral', rect(-2303, -5455, 1537, -3407), -896, 768, 'cathedral',
      'Tar floor (-896). Levels at -640: the spine rect(-2303, -4623, 1537, -4239), the north aisle rect(-2303, '
      '-3919, 1537, -3407), the south aisle rect(-2303, -5455, 1537, -4943). Cross bridges (floating platforms, base '
      '-672, rise 32) x -1100..-844 and 500..756 between spine and aisles. Ribs: bone beams N-S every 512 (x -1792 '
      '... 1280) from each aisle wall (bottom 160) raking to the centre (bottom_end 640), crossed over the spine. '
      'Stepping on the spine (once): 4 Gloamers rise. 2 Kreegan packs on the aisles, 2 Bile Bloats over the tar. '
      'Lights: fire bowls on the aisles in every second rib bay (6, radius 600), lit bay / dark bay.',
      features=[('tar', rect(-2303, -4239, 1537, -3919)), ('tar', rect(-2303, -4943, 1537, -4623)),
                ('level', rect(-2303, -4623, 1537, -4239)), ('level', rect(-2303, -3919, 1537, -3407)),
                ('level', rect(-2303, -5455, 1537, -4943)),
                ('catwalk', rect(-1100, -4239, -844, -3919)), ('catwalk', rect(-1100, -4943, -844, -4623)),
                ('catwalk', rect(500, -4239, 756, -3919)), ('catwalk', rect(500, -4943, 756, -4623))]),
    R(13, 'room:chapel_n1', 'Chapel of the Drowned', rect(-1471, -3375, -703, -2735), -640, -128, 'ossuary',
      'Niches of an eaten sea people (shell and coral dressing). Hoard Gizzard (treasure 6). 1 fire bowl (450).'),
    R(14, 'room:chapel_n2', 'Chapel of the Lever', rect(321, -3375, 1089, -2735), -640, -128, 'ossuary',
      'Niches of an eaten winged race. The lever (switch on the north wall) that lifts the Sternum Gate. 1 Kreegan '
      'pack. 1 fire bowl (450).'),
    R(15, 'room:grotto', 'Black Pool Grotto', rect(-1599, -6255, -575, -5487), -640, -64, 'tar',
      'The Black Ichor Pool: sunken level 12-gon r 320 at (-1087, -5900), floor -704, black ichor, the rim prop. '
      'Light: the pool\'s glow (height -660, 800, [120, 200, 60], pulse 0.15).',
      features=[('tar', ngon((-1087, -5900), 320, 12))]),
    R(16, 'room:chapel_s2', 'Chapel of the Stone-Born', rect(321, -6127, 1089, -5487), -640, -128, 'ossuary',
      'Niches of an eaten race of stone giants. Ichor cask (Endurance, sickly green). Hoard Gizzard (treasure 6). '
      '1 fire bowl (450).'),
    R(17, 'room:gristle', 'Gristle Tunnel', rect(-3103, -3311, -1503, -3055), -704, -384, 'fossil',
      'Ramp rising east from the Atlas\'s east shore (-704) to the Chapel of the Drowned (-640). 1 Gloamer pack. '
      'Unlit.', slope='e', to=-640),
    R(18, 'room:sternum', 'Sternum Gate', rect(1569, -4815, 2369, -4047), -640, -64, 'fossil',
      'A gate of fused ribs in its west doorway (door, lifted by the lever in 14; locked text otherwise). A Pit Lord '
      '(HH Pit Lord A, placed, group 70) guards it. 2 fire bowls (600).'),
    R(19, 'room:tailbone', 'Tailbone Stair', rect(2401, -4655, 3169, -4207), -640, 0, 'fossil',
      '8 steps of 32 down to the east.', slope='e', to=-896),
    R(20, 'room:run', 'Vertebra Run', rect(3201, -4911, 3969, -1871), -1152, -128, 'tar',
      'Tar trench (-1152). South landing: level rect(3201, -4911, 3969, -4143) at -896. Bridge: level rect(3425, '
      '-4143, 3745, -1871) at -896 with vertebra pads every 512. Stepping on the bridge (once): 3 Gloamers rise. '
      'The Marrow Cache\'s secret door is in the landing\'s east wall. Lights: 2 fire bowls on the landing (600); '
      'the Ward\'s red glow ahead.',
      features=[('level', rect(3201, -4911, 3969, -4143)), ('catwalk', rect(3425, -4143, 3745, -1871)),
                ('tar', rect(3201, -4143, 3425, -1871)), ('tar', rect(3745, -4143, 3969, -1871))]),
    R(21, 'room:marrow', 'Marrow Cache', rect(4001, -4783, 4641, -4271), -896, -512, 'ossuary',
      'Secret. Ichor cask (Luck, pale white). Hoard Gizzard (treasure 6, 3 items, 4,000 gold).', kind='secret'),
    R(22, 'room:pelvis', 'Pelvis Lake', PELVIS, -1152, 640, 'cathedral',
      'Tar lake (-1152). Levels at -896: the south ledge (the 16-gon south of y -1100), the island (12-gon r 512 at '
      'the centre, its top a stepped dais as painting d07_c: platforms 8-gon r 352 rise 32 and r 224 base 32 rise 32 '
      'under the cage), the north ledge (north of y 500, the Tyrant\'s throne: a platform 640 × 192 at (3585, 900), '
      'rise 64). Wall niches with ember lamps along both ledges\' walls (the skull-niche texture, as d07_c). Bridges (floating, base -928, rise 32): rect(3057, -1100, 3313, -600), rect(3857, -1100, 4113, -600) '
      '(ledge to island) and rect(3457, 140, 3713, 500) (island to throne). The Ward Heart II in its rib cage at the '
      'island\'s centre (the D05 pair `hh_ward_cage` + `hh_ward_heart`), its beam (the `hh_wardray` platform) rising '
      'through a crack of sky in the roof (sky surface 512 × 512 over the island). The Ossuary Tyrant (boss, group '
      '71) on the throne. Lights: the Heart (height 300 over the island, 1600, [255, 38, 21], pulse 0.68), 4 fire '
      'bowls on the ledges (600).', kind='boss', spec='ngon((3585, -333), 1536, 16)',
      features=[('tar', clip(clip(PELVIS, 1, -1100, 'gt'), 1, 500, 'lt')),
                ('level', clip(PELVIS, 1, -1100, 'lt')), ('level', clip(PELVIS, 1, 500, 'gt')),
                ('ground', ISLAND), ('catwalk', rect(3057, -1100, 3313, -600)), ('catwalk', rect(3857, -1100, 4113, -600)),
                ('catwalk', rect(3457, 140, 3713, 500)), ('sky', rect(3329, -589, 3841, -77)),
                ('prop', rect(3265, 804, 3905, 996))]),
    R(23, 'room:tail_vault', 'Tail Vault', rect(3265, 1205, 3905, 1845), -896, -384, 'ossuary',
      'Sealed by a jaw of bone until the Tyrant dies. Two War Coffers (treasure 6, 4 items, 6,000 gold each). 1 fire '
      'bowl (500).'),
]

links = [
    Link('room:jaws', 'room:tooth_store', 'open', 224),
    Link('room:jaws', 'room:palate', 'open', 384, True),
    Link('room:palate', 'room:eye_n', 'open', 192, note='From the north gallery (sill 320).'),
    Link('room:palate', 'room:eye_s', 'secret', 192, note='Ladder 0 → 320 to a secret bone leaf; perception 15.'),
    Link('room:palate', 'room:brain', 'door', 320, True, note='The jaw door in the skull face (hh_jawdoor).'),
    Link('room:brain', 'room:foramen', 'open', 320, True),
    Link('room:foramen', 'room:atlas', 'open', 320, True, note='Onto the bridge (-384).'),
    Link('room:atlas', 'room:nest', 'open', 224, note='From the west shore (-704).'),
    Link('room:atlas', 'room:nave', 'open', 320, True, note='Bridge end (-384) into the nave\'s west end.'),
    Link('room:nave', 'room:descent', 'door', 320, True, note='The jaw door (hh_jawdoor), opens both ways.'),
    Link('room:descent', 'room:cathedral', 'open', 320, True, note='Onto the spine (-640).'),
    Link('room:cathedral', 'room:chapel_n1', 'open', 256, note='From the north aisle.'),
    Link('room:cathedral', 'room:chapel_n2', 'open', 256, note='From the north aisle.'),
    Link('room:cathedral', 'room:grotto', 'open', 256, note='From the south aisle.'),
    Link('room:cathedral', 'room:chapel_s2', 'open', 256, note='From the south aisle.'),
    Link('room:chapel_n1', 'room:gristle', 'open', 224),
    Link('room:gristle', 'room:atlas', 'open', 224, note='Onto the east shore (-704).'),
    Link('room:cathedral', 'room:sternum', 'gate', 320, True, note='Rib gate; the lever in 14 lifts it.'),
    Link('room:sternum', 'room:tailbone', 'open', 320, True),
    Link('room:tailbone', 'room:run', 'open', 320, True, note='Onto the south landing (-896).'),
    Link('room:run', 'room:marrow', 'secret', 192, note='Bone leaf in the landing\'s east wall; perception 15.'),
    Link('room:run', 'room:pelvis', 'open', 320, True, note='Bridge to the south ledge (-896).'),
    Link('room:pelvis', 'room:tail_vault', 'sealed', 256, True, note='From the north ledge; opens when group 71 dies.'),
]

plan = {
    'title': 'D07 Ossuary of the Eaten (M) · hh_d07.blv',
    'subtitle': 'In the Leviathan fossil\'s skull: Ward II. Boss: the Ossuary Tyrant. Numbers = PLAN.md room table.',
    'rooms': rooms, 'links': links, 'start': 'room:jaws',
    'critical': ['room:jaws', 'room:palate', 'room:brain', 'room:foramen', 'room:atlas', 'room:nave', 'room:descent',
                 'room:cathedral', 'room:sternum', 'room:tailbone', 'room:run', 'room:pelvis', 'room:tail_vault'],
    'exit': ('room:jaws', (0, 0)),
}

if __name__ == '__main__':
    errs = run(plan, HERE)
    sys.exit(1 if errs else 0)
