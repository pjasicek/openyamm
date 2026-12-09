"""Kore, the Garden Under the Ice: the design tables (2026-12-04).

The concept for the second Web of Worlds planet. `build_page.py` turns these tables into `site/index.html`.
Map coordinates use Hesper's convention: cells of 512 units on the 160-cell ODM v2 grid, x east, y south, walkable
23.5..136.5.
"""

NAME = 'Kore'
EPITHET = 'The Garden Under the Ice'
TAGLINE = 'It is not evil. It is gardening. You are the weeds.'

STATS = [(3, 'outdoor maps'), (14, 'dungeons'), (7, 'tile sets'), (7, 'new creature families'),
         (21, 'reused 3D bodies'), (21, 'Cradles to plant')]

# ---------------------------------------------------------------------------------------------------------------
# The three proposals and the verdict
# ---------------------------------------------------------------------------------------------------------------
PROPOSALS = [
    {'key': 'garden', 'name': 'Kore', 'epithet': 'The Garden Under the Ice', 'anchor': 'Rampart · Fortress · Preserve',
     'art': ['px_garden_1', 'px_garden_2'], 'winner': True,
     'pitch': 'Signal II is a frozen moon that is not a moon. The party lands on blue ice under a black sky and looks '
              'down through a kilometre of glass at a spring morning. Kore is the Ancient nursery ship that grew the '
              'creatures of the seeded worlds, its machines still pruning anything out of its bed, and it is coasting '
              'to Enroth to replant it.',
     'strong': 'One image sells it (the look down), it replays the VARN twist, and it uses what Hesper barely touched: '
               'meadow, water, glass, rain, three-way fights.',
     'weak': 'Bright meadow reads as generic fantasy unless the built sky and the machines are always in view. '
             'Foliage is the hardest thing for the model pipeline.'},
    {'key': 'empyrean', 'name': 'Phosphor', 'epithet': 'The Long Morning', 'anchor': 'Castle · Haven · Tower',
     'art': ['px_empyrean_1', 'px_empyrean_2'], 'winner': False,
     'pitch': 'The arsenal of heaven. The war machines the Ancients built against the Kreegan, which the seeded '
              'peoples remember as angels, are still being cast above a cloud sea, under an orbital mirror that has '
              'kept the moon in daylight for a thousand years. The party silences three Bells and earns the first '
              'evening.',
     'strong': 'The exact mirror of Hesper (evening star and morning star), a chord that loses a voice with every '
               'Bell, and wheel-and-bell machines that are rigid and cheap to animate well.',
     'weak': 'White and gold is the porcelain look already rejected once. Snow and marble show off little of the '
             'engine, an all-machine bestiary runs samey, and angel imagery sits close to real religion.'},
    {'key': 'cataclysm', 'name': 'Solstice', 'epithet': 'The Longest Day', 'anchor': 'Conflux',
     'art': ['px_cataclysm_1', 'px_cataclysm_2'], 'winner': False,
     'pitch': 'A Destroyer of Escaton\'s kind struck a small moon and the stroke stopped an instant before impact. A '
              'glass tidal wave stands over a harbour with ships hung inside it, a firestorm stands like blown glass, '
              'the sun has not moved. The party unpicks the stroke element by element and earns the first sunset.',
     'strong': 'The most arresting single images of the three, and a finale built from stillness turning back into '
               'motion.',
     'weak': 'The hero asset (a backlit glass wave as a map edge) is the biggest technical unknown. Elementals are '
             'the series\' least characterful monsters and MM8 already has four planes of them. A stopped world can '
             'look broken, and it needs an empty human town kit.'},
]

CRITERIA = [
    # criterion, garden, empyrean, cataclysm, note
    ('Unlike Hesper at a glance', 5, 5, 4, 'All three are bright. Kore and Phosphor invert Hesper outright.'),
    ('Reads as Might and Magic', 5, 4, 5, 'Kore replays the nacelle reveal; Solstice extends MM8; Phosphor leans on a '
                                           'designer remark that is in no game.'),
    ('Dungeon and tile-set variety', 5, 4, 4, 'Wax, living wood, glass, compost, a harvester, the back of the sky.'),
    ('Bestiary variety', 5, 3, 3, 'Beasts and machines that also fight each other, against all-machine or '
                                   'all-elemental.'),
    ('Shows off engine features', 5, 3, 4, 'Meadow, see-through water, rain, glass and open-sky interiors are built '
                                            'and waiting.'),
    ('Low build risk', 3, 4, 2, 'Kore\'s risk is foliage cost; Solstice\'s is its hero asset.'),
    ('One image that sells it', 5, 4, 5, 'The look down; the wheel over the stair; the wave.'),
]

GRAFTS = [
    ('Phosphor', 'The lamp that looks at you',
     'Phosphor\'s orbital mirror picked out intruders with a beam. Kore\'s sun is a lamp on a rail, so the same idea '
     'costs nothing extra: once the ship lists the party as weeds, a circle of meadow brightens and the lamp '
     'sterilises it. It ends when the Lamplighter dies.'),
    ('Phosphor', 'Mirror wheels',
     'The Ophan, a wheel within a wheel, becomes the Heliostat: a floating ring of mirror plates that aims the lamp. '
     'Rigid, two parts, no skin weights.'),
    ('Phosphor', 'A course line on the star chart',
     'Phosphor drew a second thread from the planet to Enroth. Kore gets a dashed course line and no countdown: '
     'a number counting down would read as a time limit, and Kore has none.'),
    ('Phosphor', 'A sound that thins out',
     'Each silenced Bell removed a voice from the choir. On Kore each Almanac stops the shears on its deck: the '
     'steady snip-snip under the wind goes quiet, map by map.'),
    ('Solstice', 'One stalled sun, two hours',
     'Solstice held each map at a fixed hour. Kore\'s lamp is stuck above the wall between its two decks, so it is '
     'always morning on the spring deck and always late afternoon on the autumn deck, from one cause the player can '
     'see. The reward is the first night.'),
    ('Solstice', 'The Spill',
     'The glass wave with ships inside becomes a river blown out through a hull breach and frozen in mid-arc, with '
     'fish and a serpent hung inside it. It is ordinary ice on the black-sky map, not a translucent wall the size '
     'of a map edge.'),
    ('Solstice', 'Things to shoot down',
     'Solstice let the party drop hung lava bombs on enemies. Kore hangs hives, seed pods and icicles within bow '
     'shot of the places fights happen.'),
]

# ---------------------------------------------------------------------------------------------------------------
# Lore
# ---------------------------------------------------------------------------------------------------------------
WEB_FACTS = [
    ('The Ancients', 'A star-faring people who seeded worlds with humans, elves, dwarves and the rest and watched '
                     'over them through android Guardians such as Corak and Sheltem.'),
    ('The Web of Worlds', 'Their network of gates and waystations linking those worlds. The good ending of MM7 sends '
                          'its heroes through the Gate to Webstation Beta-5 in the Spinward Rim.'),
    ('Nacelles', 'Some worlds are not planets. VARN (MM1), CRON (MM2) and XEEN (MM4 and 5) are flat experimental '
                 'worlds carried inside giant ships. Learning that your world is a vehicle is the twist the series '
                 'was founded on.'),
    ('The Kreegan', 'The Ancients\' enemy, a hive that eats worlds. The war cut the colonies off; it is why worlds '
                    'seeded with technology are medieval.'),
    ('The Silence', 'The day the Ancients stopped answering. Enroth counts its years from it.'),
    ('Escaton', 'The Destroyer of MM8: a planeswalker sent, by a plan nobody was left to cancel, to destroy a world '
                'the Kreegan had touched.'),
]

CANON = [
    ('Worlds were seeded, "scattered like seeds throughout the stars"', 'canon',
     'Somebody had to grow what was scattered. Kore is a nursery nacelle: seed vault, hatchery and proving ground.'),
    ('VARN, CRON and XEEN are worlds inside ships', 'canon',
     'Kore is one more, and the player sees it at once: the sky has seams and the sun runs on a rail.'),
    ('A Destroyer is sent to a Kreegan-touched world (MM8)', 'canon',
     'The plan has a second half Enroth never heard of: after a Destroyer, a nursery comes to replant. Kore got its '
     'order when Escaton was sent and never got a cancellation.'),
    ('The Silence cut every colony off', 'canon',
     'For a thousand years nothing has told the tending machines to stop.'),
    ('"Signal II · a frozen moon", "beyond any gate the Ancients built" (Hesper\'s star chart)', 'in the game today',
     'Both lines stay word for word. It looks like a frozen moon because its air froze onto the hull. It is beyond '
     'any gate because it carries its own, on a vehicle.'),
    ('Heroes III Rampart and Fortress, Heroes IV Preserve', 'anchor',
     'Unicorn, dendroid and gold dragon; hydra, gorgon and dragon fly; mantis, waspwort, griffin and phoenix. All '
     'exist as 3D bodies and return here as the first of their kinds.'),
]

SOURCES = [
    ('Might and Magic, Wikipedia', 'https://en.wikipedia.org/wiki/Might_and_Magic'),
    ('Might and Magic VIII: Day of the Destroyer, Wikipedia',
     'https://en.wikipedia.org/wiki/Might_and_Magic_VIII:_Day_of_the_Destroyer'),
    ('Know Your Lore: The Ancients of Might and Magic (fan article)',
     'https://heroes3wog.net/know-your-lore-the-ancients-of-might-and-magic-part-1'),
    ('Might and Magic, TV Tropes', 'https://tvtropes.org/pmwiki/pmwiki.php/Videogame/MightAndMagic'),
]

WHY_GO = [
    ('The reason', 'In the Cold Stacks the Lantern reads the ship\'s manifest: destination Enroth; bed status '
                   'cleared, assumed; planting on arrival. A nursery\'s first step on arrival is to clear the bed. '
                   'The party has to reach the sun-works and set the ship fallow before it gets there.'),
    ('Why not destroy it', 'Everything the party has ever fought, ridden or eaten started in these drawers. The '
                           'Lantern will not let them burn the library. They turn the calendar and leave.'),
    ('What they take home', 'Fruit that raises a stat for good, grown from seeds they planted themselves. One relic '
                            'from each of the firsts: the first hydra, the first griffin, the first bull. Primal '
                            'herbs stronger than anything on Enroth. And a world that never learns what did not '
                            'arrive.'),
]

LANTERN_LINES = [
    ('On the gate mesa', 'Signal II was never a moon. Moons do not carry their own gates.'),
    ('At the Skylight', 'Do not look for the horizon. Look down.'),
    ('In the Cold Stacks', 'Destination: Enroth. Bed status: cleared, assumed. Planting on arrival. It does not know '
                           'the Destroyer failed. Nobody was left to tell it.'),
    ('At the tall drawers', 'These drawers are sized for you. I would not open them.'),
    ('First pruning sweep', 'It is not angry. It is tidy.'),
    ('The ship\'s own voice, everywhere', 'This specimen is out of its bed.'),
]

# ---------------------------------------------------------------------------------------------------------------
# The look
# ---------------------------------------------------------------------------------------------------------------
SENSES = [
    ('Sky', 'Outside, black with hard stars and a green aurora where the ship sheds heat. Inside, a pale blue vault '
            'that gives itself away: a faint grid of panel seams, hull ribs where a horizon should be, and a sun that '
            'is a lamp on a rail and has not moved in a thousand years.'),
    ('Light', 'High and warm, from one fixed lamp. It is always morning on the spring deck, with the lamp ahead of '
              'you, and always late afternoon on the autumn deck, with the lamp behind. On the hull the light comes '
              'up through the glass from below. Cool cyan belongs to the machines.'),
    ('Ground', 'Flower meadow, clover lawn, standing grain, leaf litter, loam, clear shallow water. Blue ice and '
               'bare alloy outside. Everything was planted in rows, grids and rings and has been breaking out of '
               'them ever since.'),
    ('Air', 'Petals in spring and leaves in autumn. Pollen in the light, sunshowers, river mist. On the hull, snow '
            'made of the ship\'s own frozen air falling back around the leaks.'),
    ('Architecture', 'Nobody lived here. There is only the ship\'s farm at giant scale, overgrown: glasshouses of '
                     'white iron, aqueducts and sluices, seed silos, round planting beds, monorails for the '
                     'machines. Bone-white alloy, verdigris blades.'),
    ('Sound', 'Wind in grass, bees, water, and under it all a steady distant snip of shears. A calm voice now and '
              'then. No birdsong on the spring deck: the birds are kept in the Aviary.'),
]

PALETTE = [
    ('Star black', '#070a12', 'the Rind sky'), ('Rime', '#bfe6f5', 'hull ice'), ('Alloy bone', '#ece4d2', 'Ancient surfaces'),
    ('Vault blue', '#9fd3ee', 'the built sky'), ('Meadow', '#7fc24a', 'Firstleaf ground'), ('Deep leaf', '#2f6b3a', 'canopy, shade'),
    ('Blossom', '#f4a9c0', 'orchards, petal fall'), ('Honey', '#f2b33d', 'the Apiary, grain, the lamp'),
    ('Russet', '#b5482a', 'Lastleaf forest'), ('Verdigris', '#4fa08a', 'blades and fittings'),
    ('Signal cyan', '#5fe0e6', 'machine eyes only'),
]

DO = [
    'Keep the built sky in every outdoor view: seams, ribs, the lamp on its rail',
    'Plant in rows, grids and rings, then break them',
    'Show colours on the stock, like prize breeds: banded manes, dyed crests, ear tags',
    'Machines that are calm, rounded and tidy, with one cyan eye',
    'One giant landmark per view: the Tree, the Combine, the Skylight',
    'Restrained colour with one accent per region',
]
DONT = [
    'Houses, villages, furniture, ruins of people',
    'Candy colour, sparkle, rainbow light, flowers on every metre',
    'Wild untouched nature: this was all planted',
    'Skeletal, spiked or military machines',
    'Anything Kreegan outside one sealed drawer',
    'Night inside the ship before the ending',
]

SKIES = [
    {'key': 'rind', 'name': 'The Rind', 'art': 's01_sky_rind', 'preset': 'kr_rind', 'hour': 'no sun',
     'text': 'Black sky, hard stars, the galaxy as a band. Aurora in green and faint violet above the Rimeworks. The '
             'ground is lit from below by the Skylight.',
     'weather': 'Snow of frozen air around the leaks; hard wind.'},
    {'key': 'first', 'name': 'Firstleaf', 'art': 's02_sky_firstleaf', 'preset': 'kr_first_morning', 'hour': 'held at about 08:00',
     'text': 'Pale blue vault with panel seams and one broken panel. The lamp sits on its rail just above the east '
             'wall, so the party walks toward the light.',
     'weather': 'Sunshowers, petal fall, river mist.'},
    {'key': 'last', 'name': 'Lastleaf', 'art': 's03_sky_lastleaf', 'preset': 'kr_last_afternoon', 'hour': 'held at about 17:00',
     'text': 'Amber vault. The same lamp seen from the other side of the wall, low in the west and behind the party: '
             'long shadows point the way ahead.',
     'weather': 'Leaf fall, soft wind, evening mist, autumn rain.'},
]

AFTER = [
    ('s04_night_garden', 'The first night', 'The Lantern cannot move the lamp, but it can turn it down. At dusk it '
     'dims in its dock and the panels go clear: stars, the cracked underside of the ice and the Skylight as a pale '
     'moon. Night flowers open that have never opened. Moonflower, the only reagent that grows after dark, appears '
     'on both decks.'),
    ('s05_high_summer', 'Firstleaf turns to summer', 'No more petals. A deeper sky and a first thunderstorm with '
     'real lightning. Sky and weather change; the ground itself does not. The Gardeners go back to clipping hedges '
     'and ignore the party.'),
    ('s06_first_snow', 'First snow on Lastleaf', 'Snow falls on the stubble and on the parked Tillers. It does not '
     'settle: the engine has no snow cover yet, so the painting shows more white than the game will. The Regard is '
     'long gone and the lamp is only a lamp.'),
]

# ---------------------------------------------------------------------------------------------------------------
# Maps. Pins: (kind, x, y, label, note). Kinds: gate, dungeon, mark (landmark), boss, cradle, bank, station, leak.
# ---------------------------------------------------------------------------------------------------------------
MAPS = [
    {
        'key': 'rind', 'name': 'The Rind', 'stem': 'kr_rind.blv', 'season': 'Winter', 'hour': 'no sun',
        'colour': '#bfe6f5', 'ground': '#0d1626', 'size': 'An open-sky indoor map of eleven rooms',
        'art': ['r01_dock', 'k01_look_down', 'r02_spill', 'r03_rimeworks', 'r04_drift', 'r05_antenna'],
        'atlas': 'm01_atlas_rind',
        'summary': 'The outer hull, and the way in. It is no longer an outdoor map: it is an indoor map open to a '
                   'black sky, eleven courts and streets between ice ridges. The party arrives with no idea what it '
                   'is standing on, follows a heated track toward a glow and finds the Skylight. The Lock, the Cold '
                   'Stacks and the Rimeworks open off it.',
        'layout': 'The gate stands in the Dock, open on one side to the Limb, where the hull curves away under the stars: a '
                  'moon first, then a ship. The heated track runs north to the Skylight court and out '
                  'onto the Great Skylight itself, where the party looks down into the well at the valley of '
                  'Firstleaf. West lies the Antenna Field with the Lock\'s hatch under the great dish. East lies the '
                  'Drift of ejected canisters and the hatch of the Cold Stacks. North is the foot of the Rimeworks. '
                  'The Spill, a river blown out through a breach and frozen in mid-arc, has a canyon under it and a '
                  'pocket where the Thawed waits in a pool under the ice. Behind a sheet of ice an overlook gives '
                  'onto the Limb, where the hull curves away and the air ends.',
        'terrain': ['blue ice', 'snow crust', 'frost-flower field', 'bare alloy plate', 'heated service track',
                    'hull glass'],
        'encounters': [
            ('Leaks', 'Eight cracks vent warm air that throws the party and falls back as snow. Break the ice shelf '
                      'over a leak and it is plugged for good.'),
            ('Thawing canisters', 'Cargo capsules in the Drift open when approached. Some hold loot, some hold stock '
                                  'that has waited a thousand years.'),
            ('De-icing patrols', 'Pruner flights follow the service tracks, clearing hatches. They treat the party '
                                 'as ice.'),
            ('Shapes under the ice', 'Rime Walkers wait in blisters of clear ice in the Antenna Field. The shapes '
                                     'show through; break a blister first and the walker inside is stunned.'),
            ('Marked: the Thawed', 'A koi serpent in a pool under the Spill. The party dives to fight it, with '
                                   'icicles overhead to shoot down on it.'),
        ],
        'monsters': 'Rime Walkers, yeti, frost weavers; Pruners and a few Arborists on the tracks.',
        'zones': [
            ('The Dock', [(66, 118), (94, 118), (98, 134), (62, 134)], '#18263d'),
            ('Antenna Field', [(27, 78), (50, 76), (52, 100), (29, 102)], '#15223a'),
            ('The Drift', [(106, 86), (132, 84), (133, 110), (108, 112)], '#15223a'),
            ('The Rimeworks', [(58, 26), (110, 26), (110, 41), (58, 41)], '#1a2b45'),
            ('The Spill', [(30, 30), (54, 30), (56, 54), (32, 56)], '#1c3350'),
        ],
        'ridges': [[(50, 134), (57, 120), (60, 106), (56, 97)], [(110, 134), (103, 120), (100, 106), (104, 97)],
                   [(27, 60), (40, 62), (52, 66)], [(133, 62), (120, 62), (108, 66)]],
        'circles': [('The Great Skylight', 80, 76, 17, 'skylight')],
        'water': [],
        'lakes': [],
        'roads': [[(80, 127), (80, 110), (80, 96)], [(61, 78), (48, 74), (36, 71)], [(99, 76), (112, 75), (125, 74)],
                  [(80, 57), (82, 46), (84, 36)], [(66, 64), (56, 54), (46, 46)]],
        'ring': (80, 76, 19.5),
        'rail': [],
        'pins': [
            ('gate', 80, 128, 'The gate', 'The Dock. The party arrives here.'),
            ('mark', 80, 96, 'First look down', 'The rim of the Skylight: the valley of Firstleaf under the glass.'),
            ('dungeon', 35, 70, 'D01 The Lock', 'The way in.'),
            ('dungeon', 126, 74, 'D02 The Cold Stacks', 'The manifest.'),
            ('dungeon', 84, 33, 'D03 The Rimeworks', 'Winter\'s Almanac.'),
            ('boss', 44, 44, 'The Thawed', 'Marked. Inside the Spill.'),
            ('mark', 40, 90, 'The great dish', 'Still turning toward Enroth.'),
            ('leak', 64, 110, '', ''), ('leak', 98, 112, '', ''), ('leak', 116, 52, '', ''), ('leak', 124, 44, '', ''),
            ('leak', 58, 60, '', ''), ('leak', 104, 60, '', ''), ('leak', 34, 108, '', ''), ('leak', 122, 118, '', ''),
        ],
        'edges': 'The Limb on every side: the hull curves away and the air ends.',
    },
    {
        'key': 'first', 'name': 'Firstleaf', 'stem': 'kr_firstleaf.odm', 'season': 'Spring', 'hour': 'always morning',
        'colour': '#7fc24a', 'ground': '#5f9a43', 'size': 'Big map',
        'art': ['f01_terrace', 'f02_river_meads', 'f04_apiary', 'f05_lilymere', 'f07_parterre', 'f03_the_fall',
                'f06_season_lock'],
        'atlas': 'm02_atlas_firstleaf',
        'summary': 'The spring deck and the showcase for grass, meadow and water. The lift from the Lock lands on a '
                   'terrace high on the west wall, so the first thing the party sees inside is the whole valley with '
                   'the lamp hanging over the far end.',
        'layout': 'A valley running west to east. A ramp drops from the Arrival Terrace to the West Lawns. The Sluice '
                  'falls from an aqueduct in the north wall and winds through the middle to the Lilymere in the '
                  'south-east. The First Tree stands on the centre hill with its crown in the cloud. The Glasshouse '
                  'sits among the Nursery Rows in the north-west, the comb spires of the Apiary in the north-east '
                  'orchards, the Aviary on the cliff over the lake. South of the river is the Parterre, a hedge '
                  'garden grown into a maze. In the south-west a sky panel has broken and a column of snow lands on '
                  'a frozen circle of meadow: the Fall. The east wall is the Season Lock, shut until Spring\'s '
                  'Almanac is taken. A monorail on pylons links seven halts, and a handcar at each carries the party to any '
                  'halt it has already reached.',
        'terrain': ['flower meadow (three mixes)', 'clover lawn', 'moss', 'petal carpet', 'river gravel', 'mud bank',
                    'shallows', 'frost grass', 'hedge'],
        'encounters': [
            ('Pruning sweeps', 'A Gardener patrol arrives by monorail and attacks stock and party alike, twelve '
                               'times at most on each deck. Standing back and letting the two sides thin each other '
                               'is a tactic.'),
            ('Decanting banks', 'Ten wild Cradle banks decant young stock, twelve each at most, until shut. Closing '
                                'all ten is the deck\'s purge.'),
            ('The herd', 'Bloomstags cross the meads on a fixed path. The White Hart leads them.'),
            ('The Islandback', 'A turtle the size of a hill grazes the Lilymere with a canister on its shell.'),
            ('Hung hives', 'Wild combs hang from orchard boughs. Shoot one down on whatever stands under it.'),
        ],
        'monsters': 'Bloomstags, pollinators, snapdragons, orchid mantises, blossom treants, unicorns, griffins, '
                    'damselflies; Pruners, Sowers, Misters and Arborists on the rails.',
        'zones': [
            ('Arrival Terrace', [(27, 60), (37, 61), (37, 81), (27, 82)], '#8a9a86'),
            ('West Lawns', [(37, 56), (57, 54), (59, 92), (37, 96)], '#6faa4c'),
            ('Nursery Rows', [(29, 28), (57, 28), (57, 50), (29, 53)], '#7ab257'),
            ('Blossom Orchards', [(92, 28), (131, 28), (131, 58), (94, 56)], '#d79ab0'),
            ('River Meads', [(59, 82), (100, 82), (98, 100), (59, 102)], '#86c257'),
            ('Lock Approach', [(117, 68), (133, 68), (133, 92), (117, 92)], '#74ad50'),
        ],
        'ridges': [],
        'circles': [('The First Tree', 80, 66, 9, 'hill'), ('The Parterre', 66, 114, 9, 'hedge'),
                    ('The Fall', 40, 116, 6, 'frost')],
        'water': [[(62, 27), (60, 40), (56, 52), (60, 68), (68, 80), (82, 87), (94, 92), (103, 101)],
                  [(122, 103), (128, 94), (133, 82)]],
        'lakes': [[(98, 100), (112, 96), (124, 102), (126, 114), (114, 123), (100, 119)]],
        'roads': [[(33, 72), (40, 76), (47, 86)]],
        'ring': None,
        'rail': [(33, 72), (44, 42), (70, 36), (108, 44), (122, 60), (128, 78), (114, 96), (92, 94), (78, 76),
                 (54, 76), (33, 72)],
        'pins': [
            ('gate', 30, 70, 'Lift from the Lock', 'The party arrives here, high on the wall.'),
            ('dungeon', 42, 38, 'D04 The Glasshouse', 'The Pale Lady.'),
            ('dungeon', 112, 40, 'D05 The Apiary', 'The Comb Queen.'),
            ('dungeon', 80, 66, 'D06 Heartwood', 'Spring\'s Almanac. Inside the First Tree.'),
            ('dungeon', 126, 108, 'D07 The Aviary', 'Optional. The Sunbird.'),
            ('gate', 134, 80, 'The Season Lock', 'To Lastleaf. Opens with Spring\'s Almanac. The lamp hangs above it.'),
            ('boss', 108, 115, 'The Islandback', 'Grazes the lake. Not hostile until the canister is touched.'),
            ('boss', 74, 92, 'The White Hart', 'Marked. Leads the herd.'),
            ('station', 33, 72, 'Terrace halt', ''), ('station', 44, 42, 'Glasshouse halt', ''),
            ('station', 78, 76, 'Tree halt', ''), ('station', 108, 44, 'Apiary halt', ''),
            ('station', 114, 96, 'Lakeside halt', ''), ('station', 128, 78, 'Lock halt', ''),
            ('cradle', 50, 70, '', ''), ('cradle', 58, 44, '', ''), ('cradle', 74, 50, '', ''),
            ('cradle', 96, 44, '', ''), ('cradle', 120, 52, '', ''), ('cradle', 104, 76, '', ''),
            ('cradle', 86, 98, '', ''), ('cradle', 66, 114, '', ''), ('cradle', 46, 102, '', ''),
            ('bank', 40, 58, '', ''), ('bank', 64, 34, '', ''), ('bank', 84, 40, '', ''), ('bank', 100, 62, '', ''),
            ('bank', 124, 64, '', ''), ('bank', 112, 84, '', ''), ('bank', 90, 108, '', ''), ('bank', 74, 98, '', ''),
            ('bank', 52, 110, '', ''), ('bank', 48, 84, '', ''),
        ],
        'edges': 'Hull walls on every side: the west wall with the terrace, the north wall with the aqueduct, the '
                 'Season Lock in the east.',
    },
    {
        'key': 'last', 'name': 'Lastleaf', 'stem': 'kr_lastleaf.odm', 'season': 'Autumn',
        'hour': 'always late afternoon', 'colour': '#f2b33d', 'ground': '#b99442', 'size': 'Big map',
        'art': ['l01_gold_fields', 'l06_tillers', 'l02_russetwood', 'l03_granary', 'l04_sunken_terraces',
                'l07_midden', 'l05_sun_rail_tower'],
        'atlas': 'm03_atlas_lastleaf',
        'summary': 'The autumn deck. The party comes through the Season Lock with the lamp at its back and the '
                   'whole plain lit gold ahead. The tower to the sun-works stands beside the gate it just walked '
                   'through, locked, in view from the first step.',
        'layout': 'The river comes through the Season Lock in the west wall and spreads into the lotus paddies of '
                  'the Sunken Terraces in the north-west. The Gold Fields fill the centre around the Combine, a '
                  'harvester the size of a cathedral stalled at the end of its one mown swath. The Russetwood covers '
                  'the south, with the Byre dug into its edge and the Sire asleep deep inside. The seven silos of the '
                  'Granary stand in the north-east; east of them the Midden steams over the Rot. The Tiller Yard '
                  'lies in the south-east. Back on the west wall, north of the gate, the Sun Rail tower climbs '
                  'through the sky.',
        'terrain': ['standing grain', 'stubble', 'ploughed earth', 'red and gold leaf litter', 'orchard grass',
                    'paddy shallows', 'mud', 'compost'],
        'encounters': [
            ('Tiller columns', 'Plough machines cross the fields in straight lines through anything, the party '
                               'included. Break the sensor posts and that field goes quiet.'),
            ('The Regard', 'A circle of ground brightens, then the lamp sterilises it. The circles follow the party '
                           'across the Gold Fields until the Lamplighter dies.'),
            ('Decanting banks', 'Twelve more, with the same budget of twelve young each.'),
            ('Gleaners', 'Crows in flocks that mob a party carrying seeds while a Cradle on this deck is still '
                         'empty. Plant, and they lose interest.'),
            ('Marked: the Sire', 'A gold dragon, first of its kind, asleep under the leaves of the Russetwood.'),
            ('Marked: Old Share', 'A Tiller three times the size, rusted green, that never left the yard.'),
        ],
        'monsters': 'Peacock hydras, russet treants, furrowbacks, greenwolves, basilisks, mycoids and culls near '
                    'the Midden; Tillers, Sowers, Arborists and Heliostats.',
        'zones': [
            ('Sunken Terraces', [(30, 30), (60, 30), (62, 58), (32, 60)], '#8fae7a'),
            ('The Fallow', [(66, 30), (100, 30), (100, 56), (66, 56)], '#8d6f45'),
            ('Gold Fields', [(40, 62), (110, 60), (112, 96), (42, 98)], '#d6a93a'),
            ('The Russetwood', [(34, 102), (112, 100), (120, 133), (30, 133)], '#a04a2a'),
            ('The Midden', [(114, 54), (133, 54), (133, 86), (116, 88)], '#5d4a3a'),
            ('Tiller Yard', [(116, 98), (133, 98), (133, 126), (120, 126)], '#9a8a6a'),
        ],
        'ridges': [],
        'circles': [('The Granary', 112, 40, 8, 'silos')],
        'swath': [(84, 76), (126, 76)],
        'water': [[(27, 80), (34, 70), (38, 58), (43, 48)], [(60, 44), (80, 46), (100, 50), (115, 60)]],
        'lakes': [[(36, 36), (56, 34), (58, 54), (38, 56)]],
        'roads': [[(28, 82), (40, 84), (56, 80), (70, 76)]],
        'ring': None,
        'rail': [(32, 86), (50, 54), (72, 40), (106, 44), (118, 64), (104, 84), (78, 70), (72, 106), (44, 96),
                 (32, 86)],
        'pins': [
            ('gate', 26, 80, 'The Season Lock', 'From Firstleaf. The lamp is behind you.'),
            ('dungeon', 27, 62, 'D13 The Sun Rail', 'Opens with all three Almanacs. Leads to D14 Midsummer.'),
            ('dungeon', 46, 44, 'D09 The Sunken Terraces', 'The Seven-Crowned.'),
            ('dungeon', 82, 76, 'D12 The Threshing Hall', 'Harvest\'s Almanac. Inside the Combine.'),
            ('dungeon', 112, 40, 'D08 The Granary', 'The Miller.'),
            ('dungeon', 124, 68, 'D10 The Rot', 'Old Mould.'),
            ('dungeon', 50, 106, 'D11 The Byre', 'Optional. The First Bull.'),
            ('boss', 96, 122, 'The Sire', 'Marked. Asleep.'),
            ('boss', 124, 112, 'Old Share', 'Marked. The Tiller Yard.'),
            ('station', 32, 86, 'Lock halt', ''), ('station', 50, 54, 'Terraces halt', ''),
            ('station', 78, 70, 'Combine halt', ''), ('station', 106, 44, 'Granary halt', ''),
            ('station', 118, 64, 'Midden halt', ''), ('station', 72, 106, 'Russetwood halt', ''),
            ('cradle', 36, 92, '', ''), ('cradle', 52, 66, '', ''), ('cradle', 66, 48, '', ''),
            ('cradle', 84, 40, '', ''), ('cradle', 98, 66, '', ''), ('cradle', 64, 88, '', ''),
            ('cradle', 104, 90, '', ''), ('cradle', 78, 110, '', ''), ('cradle', 58, 124, '', ''),
            ('cradle', 108, 116, '', ''), ('cradle', 122, 46, '', ''), ('cradle', 44, 34, '', ''),
            ('bank', 44, 70, '', ''), ('bank', 60, 62, '', ''), ('bank', 74, 90, '', ''), ('bank', 92, 64, '', ''),
            ('bank', 106, 74, '', ''), ('bank', 90, 34, '', ''), ('bank', 72, 52, '', ''), ('bank', 46, 118, '', ''),
            ('bank', 86, 116, '', ''), ('bank', 112, 104, '', ''), ('bank', 126, 92, '', ''), ('bank', 56, 40, '', ''),
            ('post', 52, 74, '', ''), ('post', 64, 70, '', ''), ('post', 94, 72, '', ''), ('post', 100, 84, '', ''),
            ('post', 70, 92, '', ''), ('post', 54, 90, '', ''),
        ],
        'edges': 'The Season Lock wall in the west, hull walls elsewhere. The far east is the ship\'s stern.',
    },
]

# ---------------------------------------------------------------------------------------------------------------
# Tile sets
# ---------------------------------------------------------------------------------------------------------------
TILESETS = [
    ('Rime Alloy', 't01_rime_alloy', 'D01, D02, D03 and every hull structure on the Rind',
     'Bone-white alloy with inlaid lines, the same panels under frost, translucent ice, floor gratings over cyan '
     'light, walls of frozen drawers, coolant behind glass. Hesper\'s Ancient alloy family is the starting point.',
     'glow (cyan strips, coolant), glass (ice), relief (panel lines)'),
    ('Glasshouse', 't02_glasshouse', 'D04, D07, D09 (flooded) and the outdoor glasshouses',
     'White iron ribs with glass and the real sky behind, enamelled white-and-green tile, planting-bed walls spilling '
     'ferns, tiled water channels, wet flagstones.',
     'glass with open sky, see-through water, relief (tile)'),
    ('Heartwood', 't03_heartwood', 'D06 and the root cellars',
     'Ridged bark, pale sapwood with rings, root lattice, windows of amber sap, shelf-fungus steps, floors grown in '
     'one piece.',
     'glass and glow (sap windows), relief (bark)'),
    ('Comb', 't04_comb', 'D05 and the comb spires',
     'Open hexagonal wax cells, capped cells lit from behind with shapes inside, dark propolis arches, worn wax '
     'floors, honey as a liquid.',
     'translucent faces (wax), a world liquid (honey, slows), glow'),
    ('Granary', 't05_granary', 'D08, D11, D12 and the silos',
     'Fluted cream ceramic, brass bands going green, tiled threshing floors with chaff, seed drifts, bronze-link '
     'belts, vents with leaves caught in them.',
     'metal (brass), relief (fluting), movers (wheels, drum)'),
    ('Rot', 't06_rot', 'D10 and the Midden',
     'Loam bound with mycelium, fungus veils, glowing caps, wet stone, compost with small bones, walls of spore '
     'sacs.',
     'glow (caps), translucent veils, destructible sacs, mist'),
    ('Sunworks', 't07_sunworks', 'D13, D14',
     'Alloy inlaid with gold, mirror plates in brass, the dark honeycomb back of a sky panel with light leaking '
     'through, heat-blued grilles, perforated gantry floors, brass orrery rings.',
     'metal (mirror, gold), glass floors over the decks, open sky'),
]

# ---------------------------------------------------------------------------------------------------------------
# Dungeons. flow: (label, col, row, kind) with kind in '', 'in', 'set', 'boss', 'opt', 'out'; links default to the
# listed order unless 'links' gives index pairs.
# ---------------------------------------------------------------------------------------------------------------
DUNGEONS = [
    {'id': 'D01', 'name': 'The Lock', 'map': 'rind', 'size': 'S', 'tiles': 'Rime Alloy', 'art': 'd01_lock',
     'what': 'The airlock and lift shaft through the hull. Scan beams sweep the vestibule and name the party a '
             'specimen. The lift goes down through the hull.',
     'set': 'On the way down the frost on the shaft walls turns to moss and the cold blue light to daylight. The '
            'lift stops at a window over the valley.',
     'boss': 'The Hatch Warden', 'bossnote': 'Twin ceiling turrets on one rail; the hatch opens when both are down.',
     'relic': 'Hatch Seal',
     'flow': [('Outer hatch', 0, 0, 'in'), ('Decon vestibule', 1, 0, ''), ('Pressure hall', 2, 0, 'boss'),
              ('Lift shaft', 3, 0, 'set'), ('Window gallery', 4, 0, ''), ('Terrace door', 4, 1, 'out')]},
    {'id': 'D02', 'name': 'The Cold Stacks', 'map': 'rind', 'size': 'M', 'tiles': 'Rime Alloy', 'art': 'd02_cold_stacks',
     'what': 'The seed vault. Walls of frozen drawers, the first of every kind hung in glass tubes, a sealed bank '
             'of drawers in oxblood red where the ship filed its one pest. The manifest is at the far end.',
     'set': 'A tube cracks in the middle of a fight and the first griffin comes out of it wet and furious.',
     'boss': 'The Archivist', 'bossnote': 'A filing machine on a ceiling rail. It pulls drawers to thaw '
                                          'reinforcements; the shelf walls slide and reshape the room.',
     'relic': 'Archivist\'s Monocle',
     'flow': [('Hatch', 0, 0, 'in'), ('Index hall', 1, 0, ''), ('Tube gallery', 2, 0, ''), ('Thaw bay', 3, 0, 'set'),
              ('The tall drawers', 2, 1, 'opt'), ('Pest file', 1, 1, 'opt'), ('Manifest console', 4, 0, ''),
              ('The Archivist\'s stack', 4, 1, 'boss')],
     'links': [(0, 1), (1, 2), (2, 3), (2, 4), (4, 5), (3, 6), (6, 7)]},
    {'id': 'D03', 'name': 'The Rimeworks', 'map': 'rind', 'size': 'M', 'tiles': 'Rime Alloy', 'art': 'd03_rimeworks',
     'what': 'Inside the radiator fins. Catwalks over channels of glowing coolant, slow impellers in the walls, '
             'ladders up a fin whose skin is ice with the aurora moving behind it.',
     'set': 'The crown of the fin is open to the black sky. The fight ends in the aurora.',
     'boss': 'The Winter Warden', 'bossnote': 'Docks at coolant couplings to raise a shield. Break the couplings '
                                              'and it cannot.',
     'relic': 'Winter\'s Almanac · Rimefin Mantle',
     'flow': [('Fin root', 0, 0, 'in'), ('Coolant gallery', 1, 0, ''), ('Pump hall', 2, 0, ''),
              ('Vane stair', 3, 0, 'set'), ('Cold room', 2, 1, 'opt'), ('Fin crown', 4, 0, 'boss')],
     'links': [(0, 1), (1, 2), (2, 3), (2, 4), (3, 5)]},
    {'id': 'D04', 'name': 'The Glasshouse', 'map': 'first', 'size': 'M', 'tiles': 'Glasshouse', 'art': 'd04_glasshouse',
     'what': 'Propagation halls under glass with the real sky above. Raised beds, tiled channels, snapdragons '
             'rooted where the party has to walk.',
     'set': 'Every minute the spray pipes fill the nave with mist to the knee, and the mantises move.',
     'boss': 'The Pale Lady', 'bossnote': 'The first orchid mantis. She stands in a bank of white orchids and is '
                                          'not there until she strikes.',
     'relic': 'Pale Lady\'s Petal · a type seed',
     'flow': [('Potting hall', 0, 0, 'in'), ('Palm house', 1, 0, 'set'), ('Fern tunnel', 2, 0, ''),
              ('Orchid house', 3, 0, ''), ('Lily tank', 2, 1, 'opt'), ('Stove house', 4, 0, 'boss')],
     'links': [(0, 1), (1, 2), (2, 3), (1, 4), (4, 3), (3, 5)]},
    {'id': 'D05', 'name': 'The Apiary', 'map': 'first', 'size': 'M', 'tiles': 'Comb', 'art': 'd05_apiary',
     'what': 'Inside a comb spire. Wax walls that glow where the lamp shines through, honey channels that slow '
             'anyone who steps in them, capped cells that hold loot or larvae.',
     'set': 'The Gardeners are smoking the hive when the party arrives. Machines, bees and party fight in the same '
            'gallery. Light a smoker and the swarm calms for half a minute.',
     'boss': 'The Comb Queen', 'bossnote': 'Calls a wave from the brood comb each time she loses a third of her '
                                           'health.',
     'relic': 'Royal Jelly Crown · a type seed',
     'flow': [('Entrance slit', 0, 0, 'in'), ('Honey galleries', 1, 0, ''), ('Brood comb', 2, 0, ''),
              ('The dance floor', 3, 0, 'set'), ('Wax works', 2, 1, 'opt'), ('Royal cell', 4, 0, 'boss')],
     'links': [(0, 1), (1, 2), (2, 3), (1, 4), (4, 3), (3, 5)]},
    {'id': 'D06', 'name': 'Heartwood', 'map': 'first', 'size': 'L', 'tiles': 'Heartwood', 'art': 'd06_heartwood',
     'what': 'Up the inside of the First Tree: root cellars, a spiral through the sapwood, a vertical hollow '
             'climbed by ladders and shelf fungus, side chambers where treants sleep in the walls.',
     'set': 'The crown is open. The party steps out onto a bough platform high above the valley with the whole '
            'deck below and the lamp level with its eyes.',
     'boss': 'The Spring Warden', 'bossnote': 'Fights in a petal storm; Arborists come down on cables.',
     'relic': 'Spring\'s Almanac (opens the Season Lock) · Heartwood Staff',
     'flow': [('Root cellar', 0, 0, 'in'), ('Sapwood spiral', 1, 0, ''), ('The Hollow', 2, 0, 'set'),
              ('Burl chambers', 2, 1, 'opt'), ('Sap cistern', 3, 1, 'opt'), ('Bough hall', 3, 0, ''),
              ('The crown', 4, 0, 'boss')],
     'links': [(0, 1), (1, 2), (2, 3), (3, 4), (2, 5), (5, 6)]},
    {'id': 'D07', 'name': 'The Aviary', 'map': 'first', 'size': 'S', 'tiles': 'Glasshouse', 'art': 'd07_aviary',
     'what': 'One tall dome of wire and glass. The fight climbs perches, gantries and hanging gardens in a spiral.',
     'set': 'The Sunbird burns to ash and rises again until the party turns the valve that starts the dome\'s '
            'sprinklers on its nest.',
     'boss': 'The Sunbird', 'bossnote': 'Optional. The first phoenix.',
     'relic': 'Sunbird Plume · a type seed',
     'flow': [('Wire gate', 0, 0, 'in'), ('Lower perches', 1, 0, ''), ('Hanging gardens', 2, 0, ''),
              ('Sprinkler valve', 2, 1, 'set'), ('The nest', 3, 0, 'boss')],
     'links': [(0, 1), (1, 2), (2, 3), (2, 4)]},
    {'id': 'D08', 'name': 'The Granary', 'map': 'last', 'size': 'M', 'tiles': 'Granary', 'art': 'd08_granary',
     'what': 'Seven silos joined by chutes and belts. Drifts of seed have buried doors; pulling a gate lever drains '
             'one room and fills the next.',
     'set': 'The dust loft. Flour hangs in the air, and a fire spell lights all of it. It hurts everyone in the '
            'room, so it is the party\'s choice.',
     'boss': 'The Miller', 'bossnote': 'Millstone arms, and two great wheels turning through the arena.',
     'relic': 'Miller\'s Stone',
     'flow': [('Weighhouse', 0, 0, 'in'), ('Silo floor', 1, 0, ''), ('Chute maze', 2, 0, ''),
              ('Dust loft', 2, 1, 'set'), ('Seed vault', 3, 1, 'opt'), ('Mill room', 3, 0, 'boss')],
     'links': [(0, 1), (1, 2), (2, 3), (3, 4), (2, 5), (3, 5)]},
    {'id': 'D09', 'name': 'The Sunken Terraces', 'map': 'last', 'size': 'M', 'tiles': 'Glasshouse', 'art': 'd09_sunken_terraces',
     'what': 'The cisterns under the paddies. Columns in clear green water, lotus roots hanging from the ceiling, '
             'light through grates.',
     'set': 'Three valves drain three halls in turn. Each one drained shows what was waiting under the water.',
     'boss': 'The Seven-Crowned', 'bossnote': 'The first hydra. A head that is cut grows back unless it is burnt.',
     'relic': 'The Seventh Crown · a type seed',
     'flow': [('Sluice stair', 0, 0, 'in'), ('Cistern hall', 1, 0, ''), ('Valve gallery', 2, 0, 'set'),
              ('Drowned seedbank', 2, 1, 'opt'), ('Root siphon', 3, 0, ''), ('The deep cistern', 4, 0, 'boss')],
     'links': [(0, 1), (1, 2), (2, 3), (2, 4), (4, 5)]},
    {'id': 'D10', 'name': 'The Rot', 'map': 'last', 'size': 'M', 'tiles': 'Rot', 'art': 'd10_rot',
     'what': 'The compost underdeck, warm and steaming. Mycelium curtains to cut through, spore sacs to burst from '
             'a distance, glowing caps for light.',
     'set': 'The Cull pit. Everything the ship tried and rejected was composted here, and not all of it stayed '
            'down.',
     'boss': 'Old Mould', 'bossnote': 'A colony. It spreads a carpet that heals it; burn the carpet back.',
     'relic': 'Mouldheart',
     'flow': [('Midden hatch', 0, 0, 'in'), ('Warm tunnels', 1, 0, ''), ('Mycelium veils', 2, 0, ''),
              ('Spore galleries', 3, 0, ''), ('The Cull pit', 3, 1, 'set'), ('Glowcap cathedral', 4, 0, 'boss')],
     'links': [(0, 1), (1, 2), (2, 3), (3, 4), (3, 5), (4, 5)]},
    {'id': 'D11', 'name': 'The Byre', 'map': 'last', 'size': 'S', 'tiles': 'Granary', 'art': 'd11_byre',
     'what': 'Breeding stalls of the heavy stock. Brass gates bent outward, release levers, deep straw.',
     'set': 'The pen has four ceramic pillars. A charge that misses the party and hits a pillar stuns the bull and '
            'drops part of the roof.',
     'boss': 'The First Bull', 'bossnote': 'Optional. The first gorgon.',
     'relic': 'Bullhorn · a type seed',
     'flow': [('Yard gate', 0, 0, 'in'), ('Stall rows', 1, 0, ''), ('Feed store', 1, 1, 'opt'),
              ('The pen', 2, 0, 'boss')],
     'links': [(0, 1), (1, 2), (1, 3)]},
    {'id': 'D12', 'name': 'The Threshing Hall', 'map': 'last', 'size': 'L', 'tiles': 'Granary', 'art': 'd12_threshing_hall',
     'what': 'Inside the Combine. In through the stalled reel, along belt galleries, across the threshing drum, '
             'over sieve decks with chaff pits below, through a hangar of sleeping Tillers.',
     'set': 'The Harvest Warden starts the engine. The drum turns, the belts run, the floor shakes, and the fight '
            'moves through a machine that is working again.',
     'boss': 'The Harvest Warden', 'bossnote': 'A scythe-reel arm, and every Tiller in the hangar on its side.',
     'relic': 'Harvest\'s Almanac · Reaper\'s Share',
     'flow': [('Intake throat', 0, 0, 'in'), ('Belt galleries', 1, 0, ''), ('Threshing drum', 2, 0, 'set'),
              ('Sieve decks', 3, 0, ''), ('Tiller hangar', 3, 1, ''), ('Chaff pit', 2, 1, 'opt'),
              ('Driver\'s cab', 4, 0, 'boss')],
     'links': [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (3, 6), (4, 6)]},
    {'id': 'D13', 'name': 'The Sun Rail', 'map': 'last', 'size': 'M', 'tiles': 'Sunworks', 'art': 'd13_sun_rail',
     'what': 'Up the tower and through the sky. On the far side of the panels the party walks gantries along the '
             'rail with both decks under its feet.',
     'set': 'The lamp flares on a cycle. Between flares the party runs from shutter to shutter. Heliostats aim '
            'the light; turn their mirrors and they blind each other.',
     'boss': 'The Lamplighter', 'bossnote': 'Rides the rail carriage. When it dies the Regard stops on every map.',
     'relic': 'Lamplighter\'s Lens',
     'flow': [('Tower climb', 0, 0, 'in'), ('Sky hatch', 1, 0, 'set'), ('Rail gantries', 2, 0, ''),
              ('Heliostat array', 3, 0, ''), ('Panel store', 2, 1, 'opt'), ('Lamp approach', 4, 0, 'boss'),
              ('To Midsummer', 4, 1, 'out')],
     'links': [(0, 1), (1, 2), (2, 3), (2, 4), (3, 5), (5, 6)]},
    {'id': 'D14', 'name': 'Midsummer', 'map': 'last', 'size': 'L', 'tiles': 'Sunworks', 'art': 'd14_midsummer',
     'what': 'The sun-works above the wall between the decks: the lamp in the Lamp Room, the calendar hall, and the '
             'bridge of the ship with a tree grown through it.',
     'set': 'The calendar is a brass orrery of four rings. Each Almanac frees one ring; the fourth is held by the '
            'Husbandman.',
     'boss': 'The Husbandman', 'bossnote': 'The ship\'s tending mind. Prune (sweeps), sow (summons), bloom (heals '
                                           'from flowers the party must cut).',
     'relic': 'Husbandman\'s Shears',
     'flow': [('The Lamp Room', 0, 0, 'in'), ('Winter ring', 1, 1, ''), ('Spring ring', 2, 1, ''),
              ('Harvest ring', 3, 1, ''), ('Calendar hall', 2, 0, 'set'), ('The bridge', 4, 0, 'boss'),
              ('The helm', 4, 1, 'out')],
     'links': [(0, 4), (4, 1), (4, 2), (4, 3), (4, 5), (5, 6)]},
]

# ---------------------------------------------------------------------------------------------------------------
# Bestiary: (name, latin, side, role, body, source, where)
# side: G gardener, S stock, B boss; body: new / reuse / kit
# ---------------------------------------------------------------------------------------------------------------
BEASTS = [
    ('Pruner', '', 'G', 'Flying shear drone. Comes in flights of six, clips and retreats.', 'new', 'Rigid, two blades', 'all'),
    ('Tiller', '', 'G', 'Plough tank. Charges in a straight line and does not turn.', 'new', 'Rigid, tracks and prow', 'last'),
    ('Heliostat', '', 'G', 'Mirror wheel. Aims the lamp: a beam after a two-second tell.', 'new', 'Rigid, two rings', 'last'),
    ('Arborist', '', 'G', 'Tall biped with a pole saw. The elite; reaches over cover.', 'kit', 'Hesper Custodian frame, clean skin', 'all'),
    ('Sower', '', 'G', 'Tripod mortar. Lobs seed pods that root where they land and snap.', 'kit', 'Hesper turret rig', 'first, last'),
    ('Mister', '', 'G', 'Sprayer drone. Repairs machines, and its mist slows the party.', 'kit', 'Hesper drone rig', 'first, last'),
    ('Bloomstag', 'Cervus florens', 'S', 'Herd charger. Antlers in blossom.', 'new', 'Quadruped route', 'first'),
    ('Snapdragon', 'Antirrhinum mordax', 'S', 'Rooted spitter. Heroes IV\'s waspwort.', 'new', 'Stationary, one stalk rig', 'first'),
    ('Decanting bank', '', 'S', 'Spawner and purge target. Decants young stock until shut.', 'new', 'Stationary, animated lids', 'first, last'),
    ('Pollinator', 'Apis regalis', 'S', 'Fast melee swarm, banded gold.', 'reuse', 'MM8 Wasp Warrior, Xeen Hornet', 'first'),
    ('Orchid mantis', 'Mantis candida', 'S', 'Ambusher. Invisible among flowers until it moves.', 'reuse', 'Xeen Mantis', 'first'),
    ('Blossom treant', 'Arbor ambulans', 'S', 'Slow bruiser; a russet tier on Lastleaf.', 'reuse', 'MM7 Treant', 'first, last'),
    ('Unicorn', 'Equus unicornis', 'S', 'Charges, cures its herd. Ribbon-banded mane.', 'reuse', 'MM8 Unicorn', 'first'),
    ('First griffin', 'Gryps primus', 'S', 'Four wings, pheasant colours. Dives.', 'reuse', 'MM7 Griffin', 'rind, first'),
    ('Damselfly', 'Calopteryx gigas', 'S', 'Fast harasser over water.', 'reuse', 'MM7 Dragonfly', 'first'),
    ('Islandback', 'Chelys insularis', 'S', 'A hill that walks. Passive until robbed.', 'reuse', 'MM8 Dragon Turtle', 'first'),
    ('Koi serpent', 'Serpens ornatus', 'S', 'Lake and cistern ambusher; the Thawed is one.', 'reuse', 'MM7 Sea Monster', 'rind, first, last'),
    ('Plumed couatl', 'Coatl pennatus', 'S', 'Flying caster in the orchards.', 'reuse', 'MM8 Couatl', 'first'),
    ('Seedlight', '', 'S', 'Drifting motes that drain spell points.', 'reuse', 'MM8 Will o\' Wisp', 'first, last'),
    ('Peacock hydra', 'Hydra pavonina', 'S', 'Heavy, regenerates. Crested heads.', 'reuse', 'MM7 Hydra', 'last'),
    ('Furrowback', 'Saurus arator', 'S', 'Grazing lizard the size of a barn. Tramples.', 'reuse', 'MM8 Thunder Lizard', 'last'),
    ('Greenwolf', 'Lupus foliatus', 'S', 'Pack hunter with a mane of leaves.', 'reuse', 'MM8 Dire Wolf', 'last'),
    ('Basilisk', 'Basiliscus hortensis', 'S', 'Stone gaze in the Russetwood.', 'reuse', 'MM9 Basilisk', 'last'),
    ('First bull', 'Taurus aeneus', 'S', 'Plated hide. The Byre\'s heavy stock.', 'reuse', 'MM8 Gorgon', 'last'),
    ('Mycoid', 'Fungus ambulans', 'S', 'Spore clouds; bursts when it dies.', 'reuse', 'MM9 Jellyspore', 'last'),
    ('Cull', '', 'S', 'A draft the ship rejected. Slow, strong, wrong.', 'reuse', 'Xeen Swamp Thing', 'last'),
    ('Gleaner', 'Corvus messor', 'S', 'Crow flocks that mob seed carriers.', 'reuse', 'MM9 Bird', 'last'),
    ('Rime Walker', '', 'S', 'Stands up out of the hull ice.', 'reuse', 'MM8 Crystal Walker', 'rind'),
    ('Yeti', 'Homo nivalis', 'S', 'Cold stock that got out through the Drift.', 'reuse', 'MM9 Bigfoot', 'rind'),
    ('Frost weaver', 'Aranea glacialis', 'S', 'Webs between the antenna masts.', 'reuse', 'MM7 Spider', 'rind'),
]

BOSSES = [
    ('The Hatch Warden', 'D01', 'Machine', 'Twin turrets on one rail', 'kit'),
    ('The Archivist', 'D02', 'Machine', 'Eight filing arms, thaws reinforcements', 'kit'),
    ('The Winter Warden', 'D03', 'Season Warden', 'Shield while docked at coolant', 'kit'),
    ('The Pale Lady', 'D04', 'Holotype', 'First orchid mantis; camouflage', 'reuse'),
    ('The Comb Queen', 'D05', 'Holotype', 'Calls the brood in waves', 'reuse'),
    ('The Spring Warden', 'D06', 'Season Warden', 'Petal storm, Arborists on cables', 'kit'),
    ('The Sunbird', 'D07', 'Holotype · optional', 'First phoenix; rises until the nest is doused', 'reuse'),
    ('The Miller', 'D08', 'Machine', 'Millstone arms among turning wheels', 'kit'),
    ('The Seven-Crowned', 'D09', 'Holotype', 'First hydra; burn the stumps', 'reuse'),
    ('Old Mould', 'D10', 'Colony', 'Heals from its own carpet', 'reuse'),
    ('The First Bull', 'D11', 'Holotype · optional', 'First gorgon; lure it into the pillars', 'reuse'),
    ('The Harvest Warden', 'D12', 'Season Warden', 'Starts the Combine under the party', 'kit'),
    ('The Lamplighter', 'D13', 'Machine', 'Rides the rail; ends the Regard', 'kit'),
    ('The Husbandman', 'D14', 'Final', 'Prune, sow, bloom', 'new'),
    ('The Thawed', 'The Rind', 'Marked', 'Koi serpent out of the Spill', 'reuse'),
    ('The White Hart', 'Firstleaf', 'Marked', 'Leads the Bloomstag herd', 'new'),
    ('The Sire', 'Lastleaf', 'Marked', 'First gold dragon, asleep', 'reuse'),
    ('Old Share', 'Lastleaf', 'Marked', 'A Tiller three times the size', 'new'),
]

HOMM = [
    ('Rampart (Heroes III)', 'Dendroid · Unicorn · Gold Dragon', 'Blossom and russet treants · Unicorn · the Sire'),
    ('Fortress (Heroes III)', 'Hydra · Gorgon · Dragon Fly · Basilisk', 'The Seven-Crowned · the First Bull · '
                                                                      'Damselflies · Basilisk'),
    ('Preserve (Heroes IV)', 'Mantis · Waspwort · Griffin · Phoenix · Wolf · Sprite', 'The Pale Lady · Snapdragon · '
                                                                                    'First griffin · the Sunbird · '
                                                                                    'Greenwolf · Seedlights'),
    ('Tower (Heroes III) and Academy (IV)', 'Golems and constructs', 'The Gardeners'),
]

# ---------------------------------------------------------------------------------------------------------------
# Cradles and other interactables
# ---------------------------------------------------------------------------------------------------------------
CRADLE_STEPS = [
    ('Find', 'Stock drops seeds. Seven kinds, one per stat. Bosses, canisters and decanting banks give fixed '
             'numbers; the field gives a rare extra.'),
    ('Plant', 'Put a seed in a Cradle. A sapling stands there at once and the bed\'s arm starts watering it.'),
    ('Wait', 'Two days of game time on Firstleaf. Four on Lastleaf, where a tree bears two fruit. The trees are the '
             'only clocks on Kore that move.'),
    ('Eat', 'One fruit raises its stat by 5 for one character, for good. A character can take ten of each kind.'),
    ('Leave', 'The tree stays. A finished playthrough leaves an orchard of 21 trees that the party chose.'),
]

SEEDS = [
    ('Ironwood nut', 'Might', '#8a4b2a'), ('Skyseed', 'Intellect', '#4a7fd0'), ('Pearl seed', 'Personality', '#d9d6cf'),
    ('Stonefruit pit', 'Endurance', '#4a4a50'), ('Aim-grain', 'Accuracy', '#d6a93a'), ('Quickpod', 'Speed', '#5fae4f'),
    ('Clover seed', 'Luck', '#b9c2c8'),
]

CRADLE_NUMBERS = [
    ('Cradles', '9 on Firstleaf, 12 on Lastleaf'),
    ('Fruit in a full orchard', '9 + 24 = 33, so +165 stat points for the party to share'),
    ('Type seeds', 'One from each holotype (5). Five days to grow. The fruit feeds the whole party: skill points '
                   'or a resistance'),
    ('A seed eaten raw', '+10 to its stat until the next rest. Plant it or eat it is the choice'),
    ('Engine work', 'None. Map Lua, QBits, a game-time check and four decoration states'),
]

VERDICT = [
    ('A new skill', 'No', 'Hesper has only just added Implants. A second world-only skill would thin both and '
                          'crowd the sheet.'),
    ('A new item slot', 'No', 'Kore\'s relics fit slots that exist. A slot needs paperdoll, save and item-table '
                              'work for a handful of items.'),
    ('Grow the system Hesper started', 'Optional', 'Three living grafts as rows in the existing implants table '
                                                   '(Heartwood Graft, Pollinator\'s Eye, Mycelial Net). Data only. '
                                                   'It turns Implants from Hesper\'s system into the Web\'s.'),
]

INTERACT = [
    ('Monorail handcars', 'Six halts per deck. Closing the deck\'s decanting banks powers the line; after that a '
                          'handcar carries the party between halts.'),
    ('Honey taps', 'A long drink: +30 Might and Endurance until rest, and slowed while it lasts.'),
    ('Sap taps', 'On the First Tree. Spell points come back faster until rest.'),
    ('Dew basins', 'Cure poison, disease and weakness. Refill each morning that the lamp gives, which before the '
                   'ending means once.'),
    ('Windfall', 'Fruit under the Russetwood trees. Heals a little; a few are fermented.'),
    ('Specimen tubes', 'Break the glass: loot, or the specimen.'),
    ('Sensor posts', 'The scarecrows of the Gold Fields. Break a field\'s posts and its Tillers stop.'),
    ('Valves and sluices', 'Drain a cistern, flood a paddy, start a sprinkler.'),
]

# ---------------------------------------------------------------------------------------------------------------
# Directives, loot, finale
# ---------------------------------------------------------------------------------------------------------------
DIRECTIVES = [
    ('Answer the Hail', 'Reach the Antenna Field', 'rind', '50k XP'),
    ('Look Down', 'Stand on the rim of the Skylight', 'rind', '50k XP'),
    ('Read the Manifest', 'Reach the console in the Cold Stacks', 'rind', '100k XP'),
    ('Through the Lock', 'The Hatch Warden falls; ride the lift', 'rind', '100k XP'),
    ('Winter\'s Almanac', 'The Winter Warden falls in the Rimeworks', 'rind', '150k XP'),
    ('First Planting', 'Put a seed in a Cradle', 'first', '50k XP · three seeds'),
    ('Break the Glass', 'The Pale Lady dies', 'first', '100k XP'),
    ('Smoke the Hive', 'The Comb Queen dies', 'first', '100k XP'),
    ('Close the Banks: Firstleaf', 'All ten decanting banks shut', 'first', '100k XP · monorail runs'),
    ('Spring\'s Almanac', 'The Spring Warden falls in the crown of the First Tree', 'first', '150k XP · Season Lock opens'),
    ('Drain the Terraces', 'The Seven-Crowned dies', 'last', '150k XP'),
    ('Empty the Silos', 'The Miller falls', 'last', '150k XP'),
    ('Turn the Rot', 'Old Mould dies', 'last', '150k XP'),
    ('Close the Banks: Lastleaf', 'All twelve decanting banks shut', 'last', '100k XP · monorail runs'),
    ('Harvest\'s Almanac', 'The Harvest Warden falls inside the Combine', 'last', '200k XP · the Sun Rail opens'),
    ('Put Out the Eye', 'The Lamplighter dies; the Regard stops', 'last', '300k XP'),
    ('Turn the Year', 'The Husbandman falls and the Lantern takes the helm', 'last', '500k XP · Kore lies fallow'),
]
OPTIONAL = [
    ('Marked: the Thawed', 'The koi serpent in the Spill', 'rind', '75k XP · relic'),
    ('Marked: the White Hart', 'Leader of the herd', 'first', '75k XP · relic'),
    ('Douse the Sunbird', 'The Aviary', 'first', '150k XP'),
    ('Marked: the Sire', 'The gold dragon in the Russetwood', 'last', '250k XP · relic'),
    ('Marked: Old Share', 'The Tiller Yard', 'last', '100k XP · relic'),
    ('The First Bull', 'The Byre', 'last', '150k XP'),
    ('A Full Orchard', 'Harvest all 21 Cradles', 'last', '200k XP'),
    ('The Catalogue', 'Kill one of every primal family', 'last', '200k XP'),
]

LOOT = [
    ('Fruit', 'Permanent gains', 'Seven kinds, +5 to a stat each, four to a tree, grown by the party: 56 fruit in a '
                                 'full orchard. Type fruit from the five holotypes feeds every character once.'),
    ('Holotype relics', 'Artifacts', 'One from each first of its kind and each Warden: the Seventh Crown, Royal '
                                     'Jelly Crown, Sunbird Plume, Bullhorn, Rimefin Mantle, Heartwood Staff, '
                                     'Reaper\'s Share, Lamplighter\'s Lens, Husbandman\'s Shears.'),
    ('Gardener tools', 'Weapons', 'Verdigris shear blade (sword), pole-pruner glaive (spear), plough-share axe, dew '
                                  'lance (a blaster that fires water under pressure), mirror-plate shield. They use '
                                  'skills that exist.'),
    ('Living armour', 'A nine-piece set', 'Bark cuirass, seed-husk helm, petal cloak, wax-sealed boots and the rest: '
                                         'the Arborist\'s Livery, with set bonuses like Hesper\'s chitin.'),
    ('Primal reagents', 'Alchemy', 'Four herbs picked across both decks, each twice the strength of Enroth\'s best. '
                                   'Moonflower grows only after the ending.'),
]

FINALE = [
    'Three Almanacs free three rings of the calendar. The Husbandman holds the fourth.',
    'It fights in three verbs. Prune: sweeps of six arms. Sow: seed pods that hatch stock. Bloom: it flowers and '
    'heals until the party cuts the flowers.',
    'When it falls the Lantern takes the helm, cancels the planting and sets the ship fallow.',
    'The Lantern cannot move the lamp, but it can turn it down. The cinematic: for the first time in a thousand '
    'years the lamp dims in its dock, the panels go clear, and it is night.',
]

CHART_STATES = [
    ('signal', 'Before', 'Signal II · a frozen moon', 'A faint answer from far out on the web, beyond any gate the '
     'Ancients built.', 'i01_signal', 'UNKNOWN', False),
    ('kore', 'Once the party looks down', 'Kore · a nursery adrift', 'Course set for Enroth. Planting on arrival.',
     'i02_kore', 'TENDING', True),
    ('fallow', 'After the ending', 'Kore · lying fallow', 'Course cancelled. Nights again.', 'i03_fallow',
     'FALLOW', False),
]

# ---------------------------------------------------------------------------------------------------------------
# Difficulty, engine, production
# ---------------------------------------------------------------------------------------------------------------
DIFFICULTY = [
    ('The Rind', 'Kreegfall\'s first half', 'Few enemies, wide spaces. Teaches leaks, patrols and the three-way '
                                            'fight.'),
    ('Firstleaf', 'Kreegfall\'s second half', 'Herds and swarms in the open; Gardener sweeps on a timer.'),
    ('Lastleaf', 'Vharakesh', 'Tiller columns and the Regard make open ground dangerous. Heavier stock.'),
    ('The Sun Rail and Midsummer', 'The Hive-Ship and the Brood Throne', 'The hardest fights on Kore.'),
]

ARSENAL = [
    ('Grass and meadow', 'Three meadow mixes, clover, standing grain, frost grass, hedge', 'exists', 'Hesper had almost no vegetation'),
    ('Sky presets with a fixed sun', 'Morning on one deck, afternoon on the other, from one lamp', 'exists', 'sun_direction per preset'),
    ('Sky swap by QBit', 'The year turns: summer, first snow, night', 'exists', 'Hesper\'s cleansed sky'),
    ('Orbit ring', 'Drawn as the lamp\'s rail across the vault', 'exists', 'Made for Hesper\'s debris ring'),
    ('Weather', 'Sunshowers, autumn rain, snow on the Rind and at the Fall, lightning after the ending', 'exists', ''),
    ('Mist and fog volumes', 'River mist, the Glasshouse spray cycle, steam over the Midden, cloud under the Skylight', 'exists', ''),
    ('Liquids and see-through water', 'The Sluice, the Lilymere, the cisterns; honey as a world liquid that slows', 'exists', 'Hesper\'s ichor is the precedent; the slowing is to check'),
    ('Surface materials', 'Glass, wax, amber sap, brass, mirror, glowing caps', 'exists', ''),
    ('Translucent faces, indoors and on outdoor BModels', 'Glasshouse panes, wax walls, ice, the Skylight', 'exists', ''),
    ('Indoor open sky', 'The Glasshouse, the Aviary, the crown of the Tree, the fin crown, the Sun Rail', 'exists', ''),
    ('Baked lighting, indoors and out', 'One fixed lamp per deck suits a bake; a second bake after the ending', 'exists', ''),
    ('Rotating movers and ladders', 'Mill wheels, the threshing drum, the orrery, valves, the climb up the Tree', 'exists', ''),
    ('Destructibles', 'Spore sacs, ice shelves over leaks, sensor posts, hung hives, the Byre\'s pillars', 'exists', ''),
    ('Animated decorations', 'Cradle growth, watering arms, canister lids, blooms', 'exists', ''),
    ('Relations', 'Gardeners and stock hostile to each other; Gardeners neutral after the ending', 'exists', 'relations.yml'),
    ('Energy shields, modifiers, actor scripts', 'Wardens docking, the Pale Lady\'s camouflage, every boss', 'exists', ''),
    ('Cinematics and camera shake', 'The look down, the Combine starting, the year turning', 'exists', ''),
    ('The Lantern and Directives', 'Unchanged', 'exists', ''),
    ('Web of Worlds chart', 'A second planet is data; the course line to Enroth is new', 'small', 'One dashed thread type'),
    ('Petal, leaf and pollen fall', 'New sheets for the falling kind Hesper\'s ash added', 'small', 'Data and one shader variant'),
    ('Built-sky overlay', 'Panel seams, hull ribs and the broken panel as a sky layer', 'small', 'If a preset texture cannot carry it'),
    ('The Regard', 'A telegraphed circle of light, then damage', 'small', 'Shares Hesper\'s storm strike circles'),
    ('Weather swap by QBit', 'Petals stop, snow starts', 'small', 'To check; the sky already swaps this way'),
    ('Handcar travel', 'Fade, move the party along the rail, fade', 'small', 'Scripted'),
    ('The Skylight', 'A glass BModel over a miniature of Firstleaf, lit from below', 'new', 'Test first; it is the key image'),
]

NEW_CREATURES = [
    ('Pruner', 'Rigid', 'Modelled in Blender. Two blades, one hover bob, no skin weights.'),
    ('Tiller', 'Rigid', 'Tracks, prow, one eye. Scales up to Old Share.'),
    ('Heliostat', 'Rigid', 'Two rings of mirror plates.'),
    ('Bloomstag', 'Quadruped', 'The quadruped playbook; blossom antlers as attachments. Scales to the White Hart.'),
    ('Snapdragon', 'Stationary', 'One stalk chain, three clips.'),
    ('Decanting bank', 'Stationary', 'A prop with animated lids, like Hesper\'s spawn pod.'),
    ('The Husbandman', 'Boss', 'A torso and six rigid arms on a tree. The one expensive model.'),
]

PRODUCTION = [
    ('Creatures', '7 new families, 5 machine kitbashes on Hesper rigs, 21 reused bodies in show colours'),
    ('Props', 'About 40: hull kit, monorail kit, glasshouse kit, comb kit, silos, the Cradle in four states, '
              'decanting bank, tubes, canisters, sensor posts, taps and basins'),
    ('Large structures', 'The First Tree, the Combine, the Skylight, the Season Lock wall and the Spill as BModels'),
    ('Vegetation', 'A tree and hedge kit with levels of detail: blossom, broadleaf, russet, bare; plant layers for '
                   'three meadow mixes and grain'),
    ('Textures', '7 tile sets of about 8 faces each with relief, gloss and glow maps; about 20 terrain materials'),
    ('Skies', '3 held presets and their after-states, the night vault, the rail'),
    ('Audio', 'Ambience per deck, the ship\'s voice, three scores and the finale'),
]

SLICES = [
    ('1 · Proof', 'The Rind · the Lock · the Cold Stacks · the west third of Firstleaf · the Glasshouse',
     'Proves the look down, the built sky, grass at frame rate, a three-way fight and the Cradle loop. From a '
     'finished save: Web of Worlds, Kore, read the manifest, plant a seed, kill the Pale Lady, go home.'),
    ('2 · Spring', 'The rest of Firstleaf · the Apiary · Heartwood · the Aviary · the Rimeworks',
     'Two Almanacs taken. The Season Lock opens.'),
    ('3 · Autumn', 'Lastleaf · the Granary · the Sunken Terraces · the Rot · the Byre · the Threshing Hall',
     'Third Almanac. Tillers, the Regard, the Sire.'),
    ('4 · Midsummer', 'The Sun Rail · Midsummer · the turned year',
     'The second sky, weather and tint sets for both decks, the night garden, the star chart\'s last state.'),
    ('5 · Balance', 'All', 'Against finished MM6, MM7 and MM8 parties, Standard and MAW.'),
]

RISKS = [
    ('Bright meadow reads as generic fantasy', 'The built sky is in every outdoor view. Planting is in rows and '
                                               'rings. A machine or a monorail is always in sight.'),
    ('Foliage cost on two big maps', 'Slice 1 measures the west third of Firstleaf before anything else is built. '
                                     'The Rind has no vegetation at all.'),
    ('Killing stags and unicorns satisfies less than killing devils', 'The stock is oversized, aggressive and in '
                                                                      'colours no animal chose. The Gardeners carry '
                                                                      'the menace, in a calm voice.'),
    ('Known bodies in new colours', 'Holotypes change silhouette: four wings on the griffin, crests on the hydra, '
                                    'blossom antlers. Six machine families are new shapes.'),
    ('Three Almanacs is three wards again', 'Each Almanac changes its map at once (the shears stop, the Lock opens, '
                                            'the Combine runs) and the route is a line, not a hub.'),
    ('Two looks per deck after the ending', 'Only sky, weather and ground tint change. No geometry.'),
]

QUESTIONS = [
    ('Is Kore the one?', 'Phosphor and Solstice are drafted in full beside it and could still be built instead.'),
    ('No night inside until the ending', 'It makes the first night the reward and suits a single lighting bake per '
                                         'deck. It also means night-only play is locked for most of the world.'),
    ('When Kore opens', 'With the Web of Worlds itself, like Hesper, so players can take either planet first. The '
                        'alternative is after Hesper is cleansed, as the star chart hints today.'),
    ('Living grafts in the implants table', 'Three rows of data. Yes makes Implants the Web\'s system. No keeps '
                                            'Kore free of anything Hesper added.'),
    ('The tall drawers', 'One beat in the Cold Stacks implies the peoples were grown here too. It can stay a hint, '
                         'or go.'),
    ('Fourteen dungeons or twelve', 'The Aviary and the Byre are optional and small. Dropping them changes nothing '
                                    'on the main line.'),
]

# Captions for every painting, by id.
CAPTIONS = {
    'k01_look_down': 'The look down. The Great Skylight on the Rind, and Firstleaf far below.',
    'r01_dock': 'The Dock. The gate, the service track and a glow on the horizon that is not a sunrise.',
    'r02_spill': 'The Spill. A river blown out through a breach, frozen in mid-arc with its fish inside.',
    'r03_rimeworks': 'The Rimeworks. Radiator fins shedding the ship\'s heat as aurora.',
    'r04_drift': 'The Drift. Ejected canisters; one is thawing.',
    'r05_antenna': 'The Antenna Field and the hatch of the Lock.',
    'f01_terrace': 'Firstleaf from the Arrival Terrace. The lamp hangs over the Season Lock at the far end.',
    'f02_river_meads': 'The river meads: a Cradle, the monorail, a Gardener going about its day.',
    'f03_the_fall': 'The Fall. A broken sky panel and a thousand years of snow on one circle of meadow.',
    'f04_apiary': 'The comb spires of the Apiary in the blossom orchards.',
    'f05_lilymere': 'The Lilymere, the Aviary on its cliff, and the Islandback.',
    'f06_season_lock': 'The Season Lock. The lamp sits on its rail directly above the wall.',
    'f07_parterre': 'The Parterre. A hedge garden laid out by machines, a thousand years unclipped.',
    'l01_gold_fields': 'Lastleaf. The Gold Fields and the Combine at the end of its one swath.',
    'l02_russetwood': 'The Russetwood and the Sire, first of the gold dragons.',
    'l03_granary': 'The seven silos of the Granary; the Midden steams behind them.',
    'l04_sunken_terraces': 'The Sunken Terraces. Something with several necks is in the third pool.',
    'l05_sun_rail_tower': 'The Sun Rail tower beside the Season Lock, climbing through the sky to the lamp.',
    'l06_tillers': 'A Tiller column, and the Regard picking out its next circle.',
    'l07_midden': 'The Midden and the hatch of the Rot.',
    'd01_lock': 'D01 The Lock. Frost above, moss below.',
    'd02_cold_stacks': 'D02 The Cold Stacks.',
    'd03_rimeworks': 'D03 The Rimeworks, inside a fin.',
    'd04_glasshouse': 'D04 The Glasshouse. One of those orchids is the Pale Lady.',
    'd05_apiary': 'D05 The Apiary.',
    'd06_heartwood': 'D06 Heartwood, inside the First Tree.',
    'd07_aviary': 'D07 The Aviary and the Sunbird.',
    'd08_granary': 'D08 The Granary.',
    'd09_sunken_terraces': 'D09 The Sunken Terraces.',
    'd10_rot': 'D10 The Rot.',
    'd11_byre': 'D11 The Byre.',
    'd12_threshing_hall': 'D12 The Threshing Hall, inside the Combine.',
    'd13_sun_rail': 'D13 The Sun Rail. Both decks through the floor of the sky.',
    'd14_midsummer': 'D14 Midsummer. The bridge, the tree and the Husbandman.',
    's01_sky_rind': 'Sky: the Rind.',
    's02_sky_firstleaf': 'Sky: Firstleaf, held at morning.',
    's03_sky_lastleaf': 'Sky: Lastleaf, held at late afternoon.',
    's04_night_garden': 'After the ending: the first night.',
    's05_high_summer': 'After the ending: Firstleaf in high summer.',
    's06_first_snow': 'After the ending: first snow on Lastleaf.',
    'b01_gardeners': 'The Gardeners: Pruner, Sower, Mister, Arborist, Tiller, Heliostat.',
    'b02_spring_stock': 'Spring stock: Bloomstag, Snapdragon, orchid mantis, pollinator, blossom treant, unicorn, '
                        'first griffin, decanting bank.',
    'b03_autumn_stock': 'Autumn and hull stock: peacock hydra, russet treant, First Bull, furrowback, mycoid, '
                        'greenwolf, Rime Walker, yeti.',
    'b04_wardens': 'The Winter, Spring and Harvest Wardens, the Archivist and the Lamplighter.',
    'b05_husbandman': 'The Husbandman.',
    'p01_cradle': 'A Cradle: empty, planted, fruiting, harvested.',
    'p02_seeds_fruit': 'The seven seeds and their fruit.',
    'p03_station': 'A monorail halt and its handcar.',
    'p04_decanting_bank': 'A decanting bank, the thing that keeps making monsters.',
    'p05_kit': 'Kit: specimen tube, sensor post, honey tap, dew basin, bed marker, canister, signal lamp.',
    'p06_loot': 'Gardener tools and living armour.',
    'm01_atlas_rind': 'The Rind, painted from the layout.',
    'm02_atlas_firstleaf': 'Firstleaf, painted from the layout.',
    'm03_atlas_lastleaf': 'Lastleaf, painted from the layout.',
}

# What is still open after the baseline and the second set of rulings.
STILL_OPEN = [
    ('Whether Kore ships', 'Kore stays out of the default mounted worlds and out of releases until the user says, '
                           'at the first gate or later.'),
    ('The proofs of slice 0', 'The look down through glass, the ceiling drop in both its forms, a swimming monster, '
                              'the held hour, frame rate on four vegetation patches. Each has a fallback, and every '
                              'fallback changes rooms or tree counts, which is why they run first.'),
    ('MAW at the end', 'Under MAW the first three stages pay within a tenth of Hesper; the Sun Rail and Midsummer '
                       'are off by a quarter to a third, because MAW multiplies Directive experience. It is '
                       'corrected in MAW\'s own Kore balance file in slice 5.'),
    ('Voices', 'The Lantern\'s and the ship\'s lines are written and unvoiced.'),
]
