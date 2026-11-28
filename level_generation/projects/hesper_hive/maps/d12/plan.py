#!/usr/bin/env python3
"""D12 The Forsaken Palace (M): the plan's numbers. Run it to check the links and redraw plan.svg, plan.png and the
tables in PLAN.md. The builder writes gen.py from these outlines and heights (lane K3b)."""
import os
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from plan_draw import Room, Link, run, rect, ngon  # noqa: E402

COURT = rect(-1536, 3680, 1536, 6240)
CIRCLE = ngon((0, 4800), 896, 12)
DAIS = rect(-1280, 5600, 1280, 6240)
THRONES = {'ssekh': (-704, 6000), 'xith': (0, 6080), 'mraal': (704, 6000)}
BRIDGE = rect(-192, 288, 192, 2336)

R = Room
rooms = [
    R(1, 'room:portico', 'Palace Portico', rect(-768, -512, 768, 256), 0, 768, 'palace',
      'Arrival; exit in the south wall. Gilded-bone pilasters on black chitin, two horn braziers on bone tripods '
      '(600, orange) by the exit, two by the bridge door (500). 1 Kreegan pack (slot 2). Banners of the three houses '
      '(membrane, dressing) on the north wall.'),
    R(2, 'room:bridge', 'Bridge of Fangs', rect(-768, 288, 768, 2336), 0, 768, 'chasm',
      'Painting d12_b. The room\'s floor is the bridge: everything but rect(-192, 288, 192, 2336) is a sunken level at '
      '-512, a chasm of lava (liquid lavatyl, Hesper lava damage), so one bridge of fused bone 384 wide crosses it at '
      '0 (`hh_bone` top, `hh_chitgir` edges 512 deep down to the lava, fang spikes every '
      '256 along both edges as low parapets 64 high). Bridge guards: a Pit Fiend (HH Pit Lord B) and a Pit Tyrant '
      '(HH Pit Lord C), group 130, leash 700, at (0, 900) and (0, 1800); the Tyrant charges along the bridge '
      '(his row\'s '
      'charge). A party that falls climbs out by basalt steps at both ends (flights of 4 x 128 up to 0 against the '
      'south and north walls, inside the chasm). Lights: the lava (3 at height -480, 1000, [255, 100, 30], pulse '
      '0.2), 2 braziers at '
      'each end (500).', features=[('liquid', rect(-768, 288, -192, 2336)), ('liquid', rect(192, 288, 768, 2336)),
                                 ('catwalk', BRIDGE)]),
    R(3, 'room:petitions', 'Hall of Petitions', rect(-1280, 2368, 1280, 3648), 0, 896, 'palace',
      'Antechamber of the court: the Great Doors in its north wall (horn-and-bone double door 512 wide, gate) stay '
      'shut until both court levers are pulled (Seneschal\'s and Chamberlain\'s). Two Court Noble heralds (HH Noble C, '
      'placed, group 135) and 1 Kreegan pack (slot 2). Ichor cask (Personality, sulphur yellow) by a petitioner\'s '
      'bench. Lights: 4 gilded horn braziers (550), the doors\' two lamps.'),
    R(4, 'room:court', 'The Court of Horns', COURT, 0, 1536, 'court',
      'Painting d12_a (the concept). Obsidian floor (mirror-polished `hh_obsflr`), the duelling circle a gilded '
      'twelve-pointed star 1792 across inlaid at (0, 4800) (decal or floor faces in a gilt variant, request T), '
      'its plate `plate:circle` the whole star. The dais at the north (level rect(-1280, 5600, 1280, 6240) at 192, '
      'six steps of 32 across its front middle) with three horn thrones (K6 `hh_horn_throne`): Lady Ssekh\'s west '
      '(-704, 6000), Lord Xith\'s centre (0, 6080, the tallest), Lord Mraal\'s east (704, 6000). Bone-rib vault '
      '(ribs E-W every 384, a skylight ring of membrane over the circle). Lava arches: four shallow niches in each '
      'side wall (192 deep) with lava falls behind bone grilles, as the painting\'s glowing arches. The three lords '
      'are placed hidden on their thrones (groups 131-133, leash 1400 from the throne). Lights: 4 great gilded '
      'braziers round the circle (800, [255, 130, 50]), 2 on the dais by the thrones (600), the lava niches (8, height '
      '96, 400, [255, 90, 30], pulse).', kind='boss',
      features=[('level', CIRCLE), ('level', DAIS)] + [('prop', ngon(c, 96, 6)) for c in THRONES.values()]
      + [('liquid', rect(x, y, x + 64, y + 256)) for x in (-1536, 1472) for y in (3968, 4480, 4992, 5376)]),
    R(5, 'room:treasury', 'Treasury of the Court', rect(-768, 6272, 768, 7296), 192, 704, 'treasury',
      'Behind the dais: a horn screen in the back wall of the dais sinks when the third lord dies. Hoards of eaten '
      'worlds on chitin shelves. War Coffer ×2 (treasure 6, 4 items, 8,000 gold each), Spoils Cage (treasure 6). '
      'Lights: 2 gilded braziers (500); gilt-bone glints (emission on the shelves\' trim). The secret leaf to the '
      'Crown '
      'Vault is in the north wall.'),
    R(6, 'room:crown_vault', 'The Crown Vault', rect(-512, 7328, 512, 7840), 192, 512, 'treasury',
      'Secret (gilt-bone leaf, perception 18). The court\'s regalia. Ichor cask (Luck, pale white). Breach Cache '
      '(treasure 6, 3 items, 6,000 gold), Hoard Gizzard (treasure 6). 1 brazier (400).', kind='secret'),
    R(7, 'room:west_gallery', 'Gallery of Ancestors', rect(-2560, 2880, -1312, 3264), 0, 512, 'gallery',
      'Busts of eaten worlds\' kings on chitin plinths (dressing). 1 Noble patrol (slot 1). 3 wall braziers (400).'),
    R(8, 'room:banquet', 'Banquet Hall', rect(-4096, 2368, -2592, 3904), 0, 896, 'palace',
      'A long bone table set with the remains of a feast (dressing). 2 Noble packs (slot 1), 1 Overseer. Hoard '
      'Gizzard (treasure 6). Lights: 3 hanging horn chandeliers (600) over the table, 2 braziers (500).'),
    R(9, 'room:seneschal', "Seneschal's Study", rect(-4096, 3936, -3072, 4832), 0, 576, 'gallery',
      'The Seneschal (HH Noble C, named "the Seneschal", group 136, hp ×2) and 2 Nobles (HH Noble A). The west court '
      'lever (`lever:court_w`) behind his desk. Ichor cask (Intellect, ember orange). War Coffer (treasure 6). '
      'Lights: 2 braziers (450).'),
    R(10, 'room:ssekh_stair', 'Bower Stair', rect(-2976, 3936, -2592, 5024), 0, 896, 'gallery',
      '12 steps of 32 up to the north; basalt band to the step line. 1 wall brazier (400).', slope='n', to=384),
    R(11, 'room:ssekh', "Lady Ssekh's Bower", rect(-3584, 5056, -2240, 6176), 384, 896, 'bower',
      'Her apartments: hanging membrane veils, a bone couch, racks of fangs. 3 Noble Duellists (HH Noble B, placed, '
      'group 137). Hoard Gizzard (treasure 6, 3 items). Lights: 2 braziers (500), a lava basin (height 420, 450, '
      '[255, 100, 30]). The secret leaf to the Venom Closet is in the west wall.'),
    R(12, 'room:venom', "Ssekh's Venom Closet", rect(-4128, 5376, -3616, 5888), 384, 704, 'bower',
      'Secret (membrane leaf, perception 15). Ichor cask (Speed, violet). Breach Cache (treasure 6, 3 items). 1 '
      'brazier (350).', kind='secret'),
    R(13, 'room:east_gallery', 'Gallery of Conquests', rect(1312, 2880, 2560, 3264), 0, 512, 'gallery',
      'Trophy weapons of eaten worlds\' armies (dressing). 1 Noble patrol (slot 1). 3 wall braziers (400).'),
    R(14, 'room:guard_hall', 'Hall of the Guard', rect(2592, 2368, 4096, 3904), 0, 896, 'palace',
      'The court guard\'s barracks. 1 Lancer pack (slot 3), 1 Pit Lord (HH Pit Lord A, placed). War Coffer (treasure '
      '6). Lights: 4 braziers (500).'),
    R(15, 'room:chamberlain', "Chamberlain's Office", rect(3072, 3936, 4096, 4832), 0, 576, 'gallery',
      'The Chamberlain (HH Noble C, named "the Chamberlain", group 138, hp ×2) and 2 Crown Lancers (HH Lancer C). The '
      'east court lever (`lever:court_e`). Hoard Gizzard (treasure 6). Lights: 2 braziers (450).'),
    R(16, 'room:xith_stair', 'Observatory Stair', rect(2592, 3936, 2976, 5024), 0, 896, 'gallery',
      '12 steps of 32 up to the north. 1 wall brazier (400).', slope='n', to=384),
    R(17, 'room:xith', "Lord Xith's Observatory", rect(2240, 5056, 3584, 6176), 384, 1152, 'observatory',
      'Open to the eclipse (`sky: true` over its middle, a horn-ribbed oculus round it): Xith\'s gun range and star '
      'chart. Targets on the east wall (scorched bone, dressing). 3 Noble Duellists with storm rifles (HH Noble B, '
      'group 139). Breach Cache (treasure 6). Lights: the eclipse\'s corona (none cast), 2 braziers (500), the gun '
      'racks\' ember coils (2, 300, [255, 160, 80]). The secret leaf to the Gunroom is in the east wall.'),
    R(18, 'room:gunroom', "Xith's Gunroom", rect(3616, 5376, 4128, 5888), 384, 704, 'observatory',
      'Secret (chitin leaf, perception 15). Racks of storm rifles. Hoard Gizzard (treasure 6, 3 items, 4,000 gold). '
      '1 ember coil (350).', kind='secret'),
    R(19, 'room:w_down', 'Kitchen Stair', rect(-2560, 3328, -1856, 3872), 0, 448, 'under',
      '12 steps of 32 down to the east from the Banquet Hall; ceiling falls with it. 1 wall brazier (350).',
      slope='e', to=-384),
    R(20, 'room:cistern', 'Court Cistern', rect(-1824, 3328, -224, 4864), -384, -64, 'under',
      'Under the Hall of Petitions and the court\'s south half: the Black Ichor Pool, sunken 12-gon r 320 at '
      '(-1024, 4096), floor -448, black ichor (liquid), the rim (`deco:x_pool_black`); click '
      '`Hesper.blackIchorPool()`. Chitin pillars hold the court\'s floor (4, 8-gon r 96). 1 Kreegan pack (slot 2). '
      'Light: the pool (height -320, 800, [120, 200, 60], pulse 0.15), 1 brazier (350).',
      features=[('tar', ngon((-1024, 4096), 320, 12))]
      + [('pillar', ngon(c, 96, 8)) for c in ((-1504, 3648), (-544, 3648), (-1504, 4544), (-544, 4544))]),
    R(21, 'room:mraal_pit', "Lord Mraal's Pit", rect(-192, 3328, 1824, 4864), -768, -64, 'pit',
      'Painting d12_c. Mraal\'s fighting pit under the court: a sunken sand-and-ash floor at -768 ringed by a ledge '
      'at -384 (level: the pit\'s outer 320; inner pit rect(128, 3648, 1504, 4544)), bone railings, two flights of 12 '
      'steps down from the ledge (north-west and south-east corners). His beasts: 2 Cerberus (HH Hound D) and 4 '
      'Hellmaws (HH Hound C), group 134, in the pit. Lights: 4 fire bowls on the ledge (500), the pit\'s brazier '
      'ring (6 at height -700, 350).',
      features=[('level', rect(128, 3648, 1504, 4544)), ('ground', rect(128, 3648, 1504, 4544))]),
    R(22, 'room:e_down', 'Guard Stair', rect(1856, 3328, 2560, 3872), 0, 448, 'under',
      '12 steps of 32 down to the west from the Hall of the Guard. 1 wall brazier (350).', slope='w', to=-384),
    R(23, 'room:oubliette', 'The Oubliette', rect(-1024, 4896, 1024, 6176), -384, -64, 'under',
      'Under the dais: cells of chained eaten champions (husks, dressing) along three walls. Jailers: 3 Harrowers '
      '(HH Harrower A, placed, group 140). Spoils Cage (treasure 6, 3 items). Lights: 2 braziers (400); the cells '
      'dark (ambient 20).'),
    R(24, 'room:mraal_den', "Mraal's Den", rect(0, 2560, 1280, 3296), -384, -64, 'pit',
      'Mraal\'s trophy den off the pit: skulls of beasts he fed to his hounds, a cleaver rack. Hoard Gizzard (treasure '
      '6, 3 items, 4,000 gold). 1 Cerberus (HH Hound D, group 134). 2 fire bowls (400).'),
]

links = [
    Link('room:portico', 'room:bridge', 'door', 384, True, note='Horn double door onto the bridge (at 0).'),
    Link('room:bridge', 'room:petitions', 'open', 384, True, note='The bridge\'s north end (at 0).'),
    Link('room:petitions', 'room:court', 'gate', 512, True,
         note='The Great Doors: open when both court levers are pulled; seal while a duel runs.'),
    Link('room:court', 'room:treasury', 'sealed', 384, True,
         note='Horn screen in the dais\'s back wall (sill 192); sinks when the third lord dies.'),
    Link('room:treasury', 'room:crown_vault', 'secret', 192, note='Gilt-bone leaf; perception 18.'),
    Link('room:petitions', 'room:west_gallery', 'open', 256, True),
    Link('room:west_gallery', 'room:banquet', 'door', 256, True),
    Link('room:banquet', 'room:seneschal', 'door', 256, True),
    Link('room:banquet', 'room:ssekh_stair', 'open', 256),
    Link('room:ssekh_stair', 'room:ssekh', 'open', 256),
    Link('room:ssekh', 'room:venom', 'secret', 192, note='Membrane leaf; perception 15.'),
    Link('room:petitions', 'room:east_gallery', 'open', 256, True),
    Link('room:east_gallery', 'room:guard_hall', 'door', 256, True),
    Link('room:guard_hall', 'room:chamberlain', 'door', 256, True),
    Link('room:guard_hall', 'room:xith_stair', 'open', 256),
    Link('room:xith_stair', 'room:xith', 'open', 256),
    Link('room:xith', 'room:gunroom', 'secret', 192, note='Chitin leaf; perception 15.'),
    Link('room:banquet', 'room:w_down', 'door', 256),
    Link('room:w_down', 'room:cistern', 'open', 256),
    Link('room:cistern', 'room:mraal_pit', 'open', 256, note='Onto the pit\'s ledge (-384).'),
    Link('room:mraal_pit', 'room:e_down', 'open', 256, note='From the ledge (-384).'),
    Link('room:e_down', 'room:guard_hall', 'door', 256),
    Link('room:cistern', 'room:oubliette', 'door', 256),
    Link('room:mraal_pit', 'room:oubliette', 'door', 256, note='From the ledge.'),
    Link('room:mraal_pit', 'room:mraal_den', 'door', 256, note='From the ledge.'),
]

plan = {
    'title': 'D12 The Forsaken Palace (M) · hh_d12.blv',
    'subtitle': 'The court of the Kreegan nobles on the Crown\'s inner rim. Three duels on the star; the treasury '
                'behind the dais. Numbers = PLAN.md room table.',
    'rooms': rooms, 'links': links, 'start': 'room:portico',
    # The two lever wings (west to the Seneschal, east to the Chamberlain) are on the way too; PLAN.md's graph.
    'critical': ['room:portico', 'room:bridge', 'room:petitions', 'room:court', 'room:treasury'],
    'panels': [('Palace floor, the court and the towers (0 to 384)', -100, 900),
               ('Undercroft under the court (-768 to -384)', -800, -300)],
    'exit': ('room:portico', (0, -512)),
}

if __name__ == '__main__':
    errs = run(plan, HERE)
    sys.exit(1 if errs else 0)
