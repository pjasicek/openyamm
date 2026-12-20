#!/usr/bin/env python3
"""Hesper's first outdoor map on the v2 grid: the design data and the review page.

Round 2 of the two-map design (2026-11-25, Claude session openyamm-81), after the user's notes on round 1: a Kreegan
name for map 1; Kreegan wells, fountains, hive ichor and +4 stat casks; meteors striking the map; arrival in one
corner and the way on to the second map in the opposite corner, with natural edges; one L dungeon on map 1 the size
of MM6's Supreme Temple of Baa. The second map is designed after map 1 is done end to end.

Coordinates are cells of 512 units on the proposed 160 x 160 grid (x east, y south, as the Studio sketches); the
party walks cells 23.5 to 136.5.

    python3 design.py            writes index.html and layout.json beside this file
"""
import html
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

GRID = 160
WALK = (23.5, 136.5)
S = 4                                    # SVG units per cell
LABEL_AT = {'rib': (40, 47.5), 'camp': (75, 109), 'mesa': (33, 110), 'hall': (81, 79), 'mere': (76, 50.5), 'gapfort': (122, 43)}

# Shipped MM6-MM8 late-game outdoor maps: expected actors when the map fills (map_stats count ranges over the spawn
# markers), measured by lane O on 2026-11-23 (maps/cinder/NOTES.md). Walkable square 90 x 90 cells on every one.
SHIPPED = [
    ('Sweet Water (MM6)', 60), ('Kriegspire (MM6)', 98), ('Shadowspire (MM8)', 112), ('Land of the Giants (MM7)', 132),
    ('Plane of Fire (MM8)', 140), ('Mount Nighon (MM7)', 142), ('Dragonsand (MM6)', 206), ('Mire of the Damned (MM6)', 386),
]
SLICE1 = ('Cinder Reach, slice 1', 194)

# MM6's Supreme Temple of Baa (6t6.blv) against slice 1's Hall of Sins, read from the installed BLVs with
# tools/mm_export/map_export.py (sectors are rooms and passages).
BAA = {'name': 'Supreme Temple of Baa (MM6)', 'sectors': 67, 'faces': 2898, 'extent': '14,688 × 11,136'}
HALL_NOW = {'name': 'Hall of Sins, slice 1 (M)', 'sectors': 29, 'faces': 2252, 'extent': '2,816 × 8,145'}

NAMES = [
    ('Kreegfall', 'Where the first hive pod fell. Reads as Kreegan at once, in the MM manner of Kriegspire and Blackshire.',
     True),
    ('The Ashmaw', 'The land as one burnt mouth: ash plain, the Gullet, the Leviathan\'s jaw.', False),
    ('Xel\'Gorath', 'A name in the Kreegan\'s own harsh tongue. More alien, harder to say.', False),
    ('Vharakesh', 'The Kreegan name for the beachhead. Matches Vharg the Kennelmaster.', False),
]
MAP_NAME = 'Kreegfall'

MAP = {
    'id': 'kreegfall',
    'name': MAP_NAME,
    'stem': 'hh_kreegfall.odm',
    'regions': [
        {'name': 'The Cinder lowlands', 'tint': 'ash',
         'poly': [(23.5, 136.5), (23.5, 58), (70, 62), (104, 80), (136.5, 96), (136.5, 136.5)]},
        {'name': 'The Creepmire', 'tint': 'creep',
         'poly': [(23.5, 23.5), (136.5, 23.5), (136.5, 96), (104, 80), (70, 62), (23.5, 58)]},
    ],
    'edges': [
        ('sea', 'The Ember Sea', [(40, 128), (136.5, 126), (136.5, 136.5), (23.5, 136.5), (23.5, 134), (40, 132)]),
        ('cliff', 'The Glass Wall', [(23.5, 23.5), (27.5, 23.5), (28, 108), (23.5, 110)]),
        ('cliff', 'The Creep Ridge', [(23.5, 23.5), (122, 23.5), (120, 27.5), (27.5, 27.5)]),
        ('rift', 'The Rift', [(132.5, 40), (136.5, 40), (136.5, 126), (131, 124)]),
    ],
    'areas': [
        ('mesa', 'Gate Mesa', [(25, 112), (42, 112), (43, 127), (25, 129)]),
        ('camp', 'Ashgate', [(64, 84), (86, 83), (88, 104), (66, 105)]),
        ('glass', 'Glassfall', [(28, 56), (50, 58), (50, 88), (28, 90)]),
        ('strike', 'Strike Field', [(96, 106), (124, 104), (126, 122), (98, 124)]),
        ('ridge', 'Derelict on the Rift', [(112, 84), (131, 84), (131, 100), (112, 100)]),
        ('hall', 'Hall of Sins', [(71, 58), (91, 58), (91, 75), (71, 75)]),
        ('rib', 'Rib Forest', [(28, 28), (58, 28), (58, 46), (28, 50)]),
        ('clutch', 'Clutch Fields', [(102, 40), (130, 38), (130, 58), (104, 60)]),
        ('gapfort', 'Gap fort', [(118, 26), (134, 26), (134, 40), (118, 40)]),
    ],
    'circles': [('crater', 'Fallen Pod', 56, 108, 5.5)],
    'ichor': [[(66, 38), (88, 36), (90, 46), (68, 48)]],
    'fossil': [(62, 31), (80, 33), (98, 30)],
    'lava': [
        [(131, 104), (114, 108), (100, 104), (92, 112), (88, 128)],
        [(27.5, 52), (46, 53), (60, 49), (76, 52), (96, 53), (110, 60), (132, 66)],
    ],
    'roads': [
        [(33, 120), (44, 104), (56, 100), (66, 96)],
        [(76, 84), (78, 76)],
        [(72, 66), (50, 70), (38, 74)],
        [(90, 68), (104, 78), (118, 90)],
        [(40, 122), (64, 124), (92, 117), (110, 114)],
        [(82, 58), (84, 52), (80, 46), (96, 34)],
        [(72, 60), (46, 53), (46, 36)],
        [(88, 46), (106, 46), (118, 54)],
        [(118, 90), (118, 62), (118, 54), (124, 44), (130, 30), (136.5, 28)],
    ],
    'bridges': [(46, 53, 'Basalt arch'), (84, 52, 'Rib bridge'), (118, 62, 'Sinew bridge'), (92, 113, 'Crust causeway')],
    'dungeons': [
        ('D01', 'Imp Crucible', 'S', 70, 90, 'Inside Ashgate: the crucible chimney. The Crucible Mother.'),
        ('D02', 'The Kennels', 'S', 83, 98, 'Inside Ashgate: the kennel hive. Vharg and Three-Jaws.'),
        ('D03', 'The Derelict', 'S', 123, 92, 'An Ancient hull hanging over the Rift\'s lip. The Grafted Custodian.'),
        ('D05', 'Hall of Sins', 'L', 81, 66, 'The temple complex in the middle of the map: Ward I, then the '
         'Sin-Harvester and the Archive of the Eaten.'),
        ('D04', 'Spawning Pits', 'S', 116, 48, 'Below the Clutch Fields. The Brood Mother.'),
        ('D06', 'The Gullet', 'M', 44, 36, 'A living throat in the Rib Forest that breathes. The Gullet Maw.'),
        ('D07', 'Ossuary of the Eaten', 'M', 98, 31, 'In the Leviathan fossil\'s skull: Ward II. The Ossuary Tyrant.'),
    ],
    'arrival': (33, 120),
    'exit': (134, 28),
    'pois': [
        ('Gate Mesa', 33, 120, 'Arrival and Web beacon 1: the pale Ancient ring on a basalt table above the Ember Sea.'),
        ('The Fallen Pod', 56, 108, 'The first landmark from the mesa: a hive pod cracked open in its crater.'),
        ('Ashgate', 66, 94, 'The walled Kreegan war camp: 44 defenders, four brood tents, the camp\'s ichor stores.'),
        ('Strike Field', 110, 114, 'Old drop craters on the shore. Meteors fall here three times as often.'),
        ('Glassfall', 38, 72, 'The black glass forest under the Glass Wall. Ashkite flocks; Ashjaw hunts at night.'),
        ('Ashjaw\'s den', 30, 62, 'A glass cave at the forest\'s north end: the night boss\'s lair and the Queen\'s Spring.'),
        ('Ancient pylon', 31, 96, 'A dead Ancient relay. The Lantern restores it: a permanent +5 to one stat of your choice.'),
        ('Ichor Mere', 78, 41, 'A lake of glowing hive ichor crossed by sinew bridges. Gloamers rise from it.'),
        ('Leviathan fossil', 80, 32, 'A skeleton half a kilometre long along the Creep Ridge; the Ossuary in its skull.'),
        ('Clutch Fields', 112, 44, 'Hundreds of egg pods. Clusters hatch as you pass; brood waves at night.'),
        ('Creep beacon', 106, 66, 'Web beacon 2: an Ancient pylon under the creep. Clear the creep round it to light it.'),
        ('Brimstone Gap', 134, 28, 'The only way out: a canyon between the Creep Ridge and the Rift, held by a fort.'),
        ('Lava-island cache', 104, 131, 'A hoard on a rock in the Ember Sea, reached only with the Ember Skin Font.'),
    ],
    'fonts': [
        ('F1', 46, 104), ('F2', 77, 91), ('F3', 122, 56), ('F4', 92, 36), ('F5', 116, 120), ('F6', 100, 122),
        ('F7', 37, 58.5),
    ],
    'casks': [(67, 101), (69, 101), (71, 101), (73, 101), (75, 101), (67, 103), (69, 103),
              (104, 110), (106, 110), (120, 96), (122, 96), (110, 52), (126, 34), (128, 34)],
    'pods': [(52, 92), (94, 100), (60, 116), (108, 96), (40, 80), (64, 72),
             (36, 40), (54, 58), (100, 56), (124, 50), (70, 30), (112, 72)],
    'monsters': [
        ('Cinder lowlands', 'Gate Mesa and the shore road', 'Drudges, Troopers, Ash Hounds', '40-60', 6, 22,
         'The mesa is cleared first; nothing respawns there'),
        ('Cinder lowlands', 'Fallen Pod and the ash plain', 'Drudges, Cinderling swarms, Pyre-Gogs', '30-65', 8, 40,
         '8 imp vents spit 6 Cinderlings each until smashed'),
        ('Cinder lowlands', 'Ashgate war camp', 'Drudges, Troopers, Overseers, Hellhounds, Pyre-Gogs', '45-75', 10, 44,
         '4 brood tents (stationary, hatch while alive)'),
        ('Cinder lowlands', 'Glassfall', 'Ashkite flocks', '35-65', 5, 25, 'Ashjaw (boss) at night'),
        ('Cinder lowlands', 'Strike Field', 'Troopers, Pyre-Gogs, meteor squads', '50-70', 5, 20,
         'Meteor strikes 3x as often; meteor drops land squads of 3-5'),
        ('Cinder lowlands', 'Derelict on the Rift', 'Corrupted Drones, Sentinels, Troopers', '50-70', 6, 20, ''),
        ('Cinder lowlands', 'Hall of Sins court', 'Pyre-Gogs, Pyre-Magogs, Overseers', '50-75', 6, 22, ''),
        ('Cinder lowlands', 'Roads', 'Hound packs (Hellhound and Cerberus lead)', '40-85', 5, 20,
         'You hear the howl first'),
        ('Creepmire', 'Rib Forest', 'Acid crawlers, Brood', '50-70', 6, 30, ''),
        ('Creepmire', 'Gullet mouth', 'Brood, Overseers', '55-75', 3, 14, ''),
        ('Creepmire', 'Ichor Mere and the fossil', 'Gloamers, Bile Bloats, Overseers, a Pit Lord at the skull', '55-85',
         12, 38, 'Bloats burst into poison clouds; the Pit Lord guards D07'),
        ('Creepmire', 'Clutch Fields', 'Brood, Brood Mothers', '55-80', 5, 25,
         '8 egg clusters hatch 4 each; 2 brood waves of 10 at night'),
        ('Creepmire', 'Gap fort', 'Overseers, Troopers, a Pit Lord at the gate', '65-90', 4, 16,
         'Holds the way to the second map'),
    ],
    'directives': [
        'Raze Ashgate: every defender and the four brood tents. The camp burns, stays empty, and its ichor stores open.',
        'Burn the Pods: the twelve spawning pods (six in each half).',
        'The Crucible Mother (D01), Three-Jaws (D02), the Grafted Custodian (D03).',
        'First Ward: the High Pyre and the Ward Heart in the Hall of Sins (D05).',
        'The Archive of the Eaten: the Sin-Harvester, deepest in the Hall of Sins (D05).',
        'Crack the Clutch: the Brood Mother (D04). Cut out the Gullet: the Gullet Maw (D06).',
        'Second Ward: the Ossuary Tyrant and the Ward Heart (D07).',
        'Break the Gap fort: the way to the second map opens.',
        'Ashjaw, the night hunter of Glassfall.',
    ],
}

# Wells and fountains: (code, name, kind, where, upside, downside, limit, image key, engine note)
FONTS = [
    ('F1', 'Ember Font', 'fountain', 'On the road below Gate Mesa',
     'Restores the whole party\'s hit points and spell points and cures Weak.',
     'None. Hesper has no temples or inns; this is the base camp.', 'Once a day', 'hive_fount', ''),
    ('F2', 'Well of Fury', 'well', 'Ashgate\'s square, once the camp is razed',
     '+40 Might, +40 Speed and +40 Accuracy for the drinker until the next rest.',
     '-40 Intellect and -40 Personality until the next rest.', 'Once a day per character', 'ichor_well', ''),
    ('F3', 'Brood Well', 'well', 'The Clutch Fields',
     '+5 Endurance for the drinker, permanently.', 'The drinker falls Diseased.', 'Once per character', 'ichor_well', ''),
    ('F4', 'Font of the Hive Mind', 'fountain', 'The Ichor Mere\'s north shore, by the fossil',
     '+40 skill points for the drinker, permanently.', 'The drinker ages 5 years.', 'Once per character',
     'hive_fount', ''),
    ('F5', 'Furnace Well', 'well', 'The Strike Field shore',
     '+20 fire resistance for the drinker, permanently.', 'Burns away half the drinker\'s current hit points.',
     'Once per character', 'ichor_well', ''),
    ('F6', 'Ember Skin Font', 'fountain', 'The shore of the Ember Sea',
     'The party walks on lava for 30 minutes: the only way to the lava-island cache and other hoards on the lava.',
     'None: it is a key.', 'Once a day', 'hive_fount', 'Needs a lava-walking party buff (small engine change).'),
    ('F7', 'Queen\'s Spring', 'well', 'Hidden in Ashjaw\'s den',
     'Two in three: +10 to a random stat of the drinker, permanently.', 'One in three: the drinker goes Insane.',
     'Once per character', 'ichor_well', ''),
    ('—', 'Black Ichor Pool', 'pool', 'One in every M and L dungeon (D05, D06, D07)',
     'Hive Sight: every monster in the dungeon shows on the minimap for two hours.',
     'The hive notices: a brood wave of 6–8 hatches near the party.', 'Once a day', 'ichor_pool', ''),
]

CASK_COLOURS = [('Might', 'blood red'), ('Intellect', 'ember orange'), ('Personality', 'sulphur yellow'),
                ('Endurance', 'sickly green'), ('Accuracy', 'cold blue'), ('Speed', 'violet'), ('Luck', 'pale white')]
CASK_PLACES = [('Ashgate\'s stores (one of each colour)', 7), ('Strike Field supply drop', 2), ('Derelict camp', 2),
               ('Clutch Fields', 1), ('Gap fort', 2), ('Small dungeons D01–D04 (2 each)', 8),
               ('Medium dungeons D06, D07 (4 each)', 8), ('Hall of Sins (L)', 8)]

HALL_WINGS = [
    ('The Nave', 'Built in slice 1: horn pillars, braziers, two gallery levels. The way in.'),
    ('The Gallery Ring', 'Two levels of galleries round the nave; Pyre-Gog firing lines.'),
    ('Four Pyre Chapels', 'Small side chapels, each with a guardian and a pyre. Lighting all four opens the altar '
     'stair, MM-style.'),
    ('The Altar of Ward I', 'The High Pyre and the first Ward Heart in its rib cage (built in slice 1).'),
    ('The Catacombs of the Eaten', 'A lower level of bone niches: the remains of the races the hive ate. Brood, '
     'Gloamers, a Black Ichor Pool.'),
    ('The Brood Cloister', 'A garden of egg pods round a court open to the red sky.'),
    ('The Sanctum', 'The Sin-Harvester: a Kreegan noble-priest who cuts implants out of the champions of eaten worlds. '
     'The final boss of map 1.'),
    ('The Archive of the Eaten', 'Behind the Sanctum, sealed until the Sin-Harvester dies: the Kreegan\'s hoard of '
     'Ancient implant cradles, stolen from the worlds they ate. Here the party learns the Implants skill.'),
]


def esc(text):
    return html.escape(str(text), quote=True)


def pts(points):
    return ' '.join(f'{x * S:.1f},{y * S:.1f}' for x, y in points)


def svg_map(m):
    w = GRID * S
    a, b = WALK
    out = [f'<svg viewBox="0 0 {w} {w}" role="img" aria-label="Layout of {esc(m["name"])}: arrival at Gate Mesa in the '
           f'south-west corner, the way out at the Brimstone Gap in the north-east corner, natural edges on all four '
           f'sides, dungeon entrances, wells and points of interest" class="map">']
    out.append('<defs><pattern id="rim-' + m['id'] + '" width="12" height="12" patternUnits="userSpaceOnUse" '
               'patternTransform="rotate(45)"><rect width="12" height="12" class="rimfill"/>'
               '<line x1="0" y1="0" x2="0" y2="12" class="rimhatch"/></pattern>'
               '<marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
               '<path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs>')
    out.append(f'<rect x="0" y="0" width="{w}" height="{w}" fill="url(#rim-{m["id"]})"/>')
    for region in m['regions']:
        out.append(f'<polygon points="{pts(region["poly"])}" class="region {region["tint"]}"/>')
    for kind, name, poly in m['edges']:
        out.append(f'<polygon points="{pts(poly)}" class="edge {kind}"><title>{esc(name)}</title></polygon>')
    for key, name, poly in m['areas']:
        out.append(f'<polygon points="{pts(poly)}" class="area {key}"/>')
    for poly in m.get('ichor', []):
        out.append(f'<polygon points="{pts(poly)}" class="ichor"/>')
    for key, name, x, y, r in m.get('circles', []):
        out.append(f'<circle cx="{x * S}" cy="{y * S}" r="{r * S}" class="area {key}"/>')
    out.append(f'<polyline points="{pts(m["fossil"])}" class="fossil"/>')
    for line in m['lava']:
        out.append(f'<polyline points="{pts(line)}" class="lava"/>')
    for road in m['roads']:
        out.append(f'<polyline points="{pts(road)}" class="road"/>')
    for x, y, name in m['bridges']:
        out.append(f'<rect x="{x * S - 7}" y="{y * S - 7}" width="14" height="14" class="bridge"><title>{esc(name)}</title></rect>')
    for x, y in m['pods']:
        out.append(f'<circle cx="{x * S}" cy="{y * S}" r="5" class="pod"><title>Spawning pod</title></circle>')
    for x, y in m['casks']:
        out.append(f'<rect x="{x * S - 3.5}" y="{y * S - 3.5}" width="7" height="7" class="cask"><title>Ichor cask</title></rect>')
    # the route the map is built round: arrival corner to the way out in the opposite corner
    ax, ay = m['arrival']
    ex, ey = m['exit']
    out.append(f'<line x1="{(ax + 6) * S}" y1="{(ay - 6) * S}" x2="{(ex - 6) * S}" y2="{(ey + 6) * S}" class="diag" '
               f'marker-end="url(#arr)"/>')
    out.append(f'<rect x="{a * S}" y="{a * S}" width="{(b - a) * S}" height="{(b - a) * S}" class="walk"/>')
    for key, name, poly in m['areas']:
        lx, ly = LABEL_AT.get(key, (sum(p[0] for p in poly) / len(poly), max(p[1] for p in poly) + 3))
        out.append(f'<text x="{lx * S}" y="{ly * S}" class="lbl area-lbl">{esc(name)}</text>')
    for key, name, x, y, r in m.get('circles', []):
        out.append(f'<text x="{x * S}" y="{(y + r + 3) * S}" class="lbl area-lbl">{esc(name)}</text>')
    edge_lbl = {'The Ember Sea': (88, 134.2, 0), 'The Glass Wall': (17, 66, -90), 'The Creep Ridge': (72, 19, 0),
                'The Rift': (143, 84, 90)}
    for kind, name, poly in m['edges']:
        x, y, rot = edge_lbl[name]
        tr = f' transform="rotate({rot} {x * S} {y * S})"' if rot else ''
        out.append(f'<text x="{x * S}" y="{y * S}" class="lbl edge-lbl"{tr}>{esc(name)}</text>')
    region_lbl = {'The Cinder lowlands': (82, 121), 'The Creepmire': (119, 77)}
    for region in m['regions']:
        x, y = region_lbl[region['name']]
        out.append(f'<text x="{x * S}" y="{y * S}" class="lbl region-lbl">{esc(region["name"].upper())}</text>')
    for code, x, y in m['fonts']:
        out.append(f'<g class="font" data-font="{code}"><path d="M{x * S},{y * S - 10} L{x * S + 9},{y * S + 6} '
                   f'L{x * S - 9},{y * S + 6} z"/><text x="{x * S}" y="{y * S + 4}">{code[1:]}</text>'
                   f'<title>Well or fountain {code}</title></g>')
    for i, (name, x, y, _) in enumerate(m['pois'], 1):
        out.append(f'<g class="poi" data-poi="{m["id"]}-{i}"><circle cx="{x * S}" cy="{y * S}" r="9"/>'
                   f'<text x="{x * S}" y="{y * S + 4}">{i}</text><title>{esc(name)}</title></g>')
    for code, name, size, x, y, _ in m['dungeons']:
        cls = 'dng big' if size == 'L' else 'dng'
        wdt = 44 if size == 'L' else 30
        out.append(f'<g class="{cls}"><rect x="{x * S - wdt / 2}" y="{y * S - 9}" width="{wdt}" height="18" rx="3"/>'
                   f'<text x="{x * S}" y="{y * S + 4}">{code}{" L" if size == "L" else ""}</text>'
                   f'<title>{esc(name)}</title></g>')
    out.append('</svg>')
    return '\n'.join(out)


def svg_grid_compare():
    k = 2.0
    out = ['<svg viewBox="0 0 700 380" role="img" aria-label="To scale: the classic 128-cell outdoor grid with its '
           '90-cell walkable square and 19-cell rim, beside the proposed 160-cell grid with a 113-cell square and '
           'a 23-cell rim" class="gridcmp">']
    for ox, grid, walk, label in ((20, 128, 90, 'Classic ODM'), (330, 160, 113, 'Hesper ODM v2')):
        rim = (grid - walk) / 2
        top = 40 + (160 - grid) * k / 2
        out.append(f'<text x="{ox + grid * k / 2}" y="24" class="gtitle">{label}</text>')
        out.append(f'<rect x="{ox}" y="{top}" width="{grid * k}" height="{grid * k}" class="g-rim"/>')
        out.append(f'<rect x="{ox + rim * k}" y="{top + rim * k}" width="{walk * k}" height="{walk * k}" class="g-walk"/>')
        out.append(f'<text x="{ox + grid * k / 2}" y="{top + grid * k / 2 - 6}" class="gnum">{walk} × {walk} cells walked</text>')
        out.append(f'<text x="{ox + grid * k / 2}" y="{top + grid * k / 2 + 14}" class="gsub">{walk * 512:,} units across</text>')
        out.append(f'<text x="{ox + grid * k / 2}" y="{top + rim * k / 2 + 4}" class="gsub">rim {rim:g} cells</text>')
        out.append(f'<text x="{ox + grid * k / 2}" y="{top + grid * k + 18}" class="gsub">grid {grid} × {grid}</text>')
    out.append('</svg>')
    return '\n'.join(out)


def density_rows():
    classic = 90 * 90 / 100.0
    v2 = 113 * 113 / 100.0
    rows = [(n, a, a / classic, 'shipped') for n, a in SHIPPED]
    rows.append((SLICE1[0], SLICE1[1], SLICE1[1] / classic, 'slice'))
    total = sum(r[5] for r in MAP['monsters'])
    rows.append((f'Hesper: {MAP_NAME}', total, total / v2, 'hesper'))
    return rows


def chart():
    rows = density_rows()
    top = max(r[1] for r in rows)
    out = ['<div class="bars" role="table" aria-label="Monsters on the map when it fills, per map">']
    for name, actors, dens, kind in sorted(rows, key=lambda r: r[1]):
        out.append(f'<div class="bar-row {kind}" role="row"><span class="bar-name" role="cell">{esc(name)}</span>'
                   f'<span class="bar-track" role="cell"><span class="bar" style="width:{actors / top * 100:.1f}%"></span>'
                   f'<span class="bar-tip">{actors} monsters · {dens:.2f} per 100 cells²</span></span>'
                   f'<span class="bar-val" role="cell">{actors}</span><span class="bar-den" role="cell">{dens:.2f}</span></div>')
    out.append('</div>')
    return '\n'.join(out)


def map_section(m):
    total = sum(r[5] for r in m['monsters'])
    groups = sum(r[4] for r in m['monsters'])
    rows, last = [], None
    for zone, area, fams, lv, g, n, ev in m['monsters']:
        head = f'<th scope="rowgroup" class="zone">{esc(zone)}</th>' if zone != last else '<td></td>'
        last = zone
        rows.append(f'<tr>{head}<td>{esc(area)}</td><td>{esc(fams)}</td><td class="num">{esc(lv)}</td>'
                    f'<td class="num">{g}</td><td class="num">{n}</td><td class="ev">{esc(ev)}</td></tr>')
    dng = ''.join(f'<li><b>{c}</b> {esc(n)} <span class="size{" big" if s == "L" else ""}">{s}</span><br>'
                  f'<span>{esc(t)}</span></li>' for c, n, s, x, y, t in m['dungeons'])
    poi = ''.join(f'<li data-poi="{m["id"]}-{i}"><b>{i}</b><span><strong>{esc(n)}</strong> {esc(t)}</span></li>'
                  for i, (n, x, y, t) in enumerate(m['pois'], 1))
    dirs = ''.join(f'<li>{esc(d)}</li>' for d in m['directives'])
    return f'''
<section class="mapsec" id="map">
  <div class="sechead">
    <span class="eyebrow">Map 1 · {esc(m['stem'])} · working name</span>
    <h2>{esc(m['name'])}</h2>
    <p class="lede">The party arrives in the south-west corner on Gate Mesa and leaves through the Brimstone Gap in the
      north-east corner, so the whole map lies between. Threat rises along that diagonal: the Cinder lowlands first
      (Threat I), the Creepmire after (Threat II). Seven dungeons, one of them an L; {len(m['pois'])} points of
      interest, seven wells and fountains, {len(m['casks'])} ichor casks outdoors, {total} monsters in {groups} groups
      when the map fills.</p>
  </div>
  <div class="mapgrid">
    <figure class="mapfig">{svg_map(m)}
      <figcaption>Cells of 512 units on the 160-cell grid; the dotted square is the walkable area, the hatched band the
        rim. The arrow runs from arrival to the way out. Red lines and the south band are lava; dashed lines roads;
        small squares on roads bridges; orange dots spawning pods; small squares off roads ichor casks; triangles
        wells and fountains (F1–F7); numbers the points of interest.</figcaption>
    </figure>
    <div class="side">
      <h3>Dungeons</h3><ul class="dlist">{dng}</ul>
      <h3>Points of interest</h3><ol class="plist">{poi}</ol>
    </div>
  </div>
  <div class="edges">
    <h3>Edges the party can't cross, and why it looks natural</h3>
    <div class="edgegrid">
      <div><b>South: the Ember Sea</b><span>Lava from the shore to the horizon. Gate Mesa stands over its west end. The
        shore road follows it; stepping in burns. The lava-island cache sits in it.</span></div>
      <div><b>West: the Glass Wall</b><span>Black obsidian cliffs, sheer and too steep to climb, behind Glassfall. In
        the rim they keep rising into glass peaks.</span></div>
      <div><b>North: the Creep Ridge</b><span>Ribbed ridges under living creep, too steep to climb; the Leviathan
        fossil lies along its foot. In the rim it rises into a wall of flesh and bone.</span></div>
      <div><b>East: the Rift</b><span>A chasm dropping to lava far below; the Derelict hangs over its lip. The far
        wall stands in the rim.</span></div>
    </div>
    <p class="callout"><b>Rule for every edge:</b> the natural barrier starts at least four cells inside the
      walkable square, so the party meets the cliff, the lava or the chasm first and never the invisible boundary
      behind it. The rim carries each barrier on to the horizon. Only the Brimstone Gap breaks through, in the
      far corner from the arrival.</p>
  </div>
  <h3>Monsters by zone</h3>
  <div class="tablewrap"><table class="mon">
    <thead><tr><th>Zone</th><th>Area</th><th>Families</th><th class="num">Levels</th><th class="num">Groups</th>
      <th class="num">Monsters</th><th>Events on top</th></tr></thead>
    <tbody>{''.join(rows)}</tbody>
    <tfoot><tr><td></td><td>Total when the map fills</td><td></td><td></td><td class="num">{groups}</td>
      <td class="num">{total}</td><td>plus pods, timed events and meteors</td></tr></tfoot>
  </table></div>
  <h3>Directives on this map</h3><ul class="dirs">{dirs}</ul>
</section>'''


def fonts_section():
    imgs = [('ichor_well.webp', 'An ichor well'), ('hive_fount.webp', 'A hive fount'),
            ('ichor_pool.webp', 'Hive ichor lying in the land')]
    imgs = [i for i in imgs if (HERE / i[0]).exists()]
    figs = ''.join(f'<figure class="paint"><img src="{p}" alt="{esc(c)}" loading="lazy"><figcaption>{esc(c)}'
                   f'</figcaption></figure>' for p, c in imgs)
    rows = ''.join(f'<tr><td class="code">{esc(c)}</td><td><b>{esc(n)}</b><br><span class="muted">{esc(k)} · {esc(w)}</span></td>'
                   f'<td class="up">{esc(u)}</td><td class="down">{esc(d)}</td><td>{esc(l)}'
                   f'{"<br><span class=muted>" + esc(e) + "</span>" if e else ""}</td></tr>'
                   for c, n, k, w, u, d, l, img, e in FONTS)
    return f'''
<section id="fonts">
  <div class="sechead"><span class="eyebrow">Wells, fountains and hive ichor</span><h2>Drink from the hive</h2>
    <p class="lede">Hive ichor is the Kreegan's living fluid: thick, glossy, dark oxblood glowing from within, each
      source in its own colour. It lies in the land as pools and as the Ichor Mere: a new liquid for the Hesper world
      (a data entry in the liquids table, drawn by the existing liquid shader like tar). The party wades it but
      can't drink it, except at wells and fountains. Each one does one clear thing. Most give something lasting and
      take something back, so the player decides who drinks.</p></div>
  {f'<div class="paints">{figs}</div>' if figs else ''}
  <div class="tablewrap"><table class="fonts">
    <thead><tr><th></th><th>Well or fountain</th><th>Gives</th><th>Costs</th><th>Limit</th></tr></thead>
    <tbody>{rows}</tbody>
  </table></div>
  <p class="callout"><b>Built from what exists:</b> MM6–MM8 wells are map events, and every effect above is a stock
    event action: permanent and temporary stats, skill points, age, fire resistance, conditions, hit points, Wizard
    Eye and Detect Life, summoning a wave. The one exception is walking on lava for F6, a party buff the engine
    doesn't have yet. The drinker is whoever clicks, as in MM. Each well tells you its last effect in its hover text
    once someone has drunk, so the player learns them.</p>
</section>'''


def casks_section():
    total = sum(n for _, n in CASK_PLACES)
    img = '<figure class="paint wide"><img src="ichor_casks.webp" alt="Seven ichor casks in the stat colours and one drunk" ' \
          'loading="lazy"><figcaption>The seven cask colours and a drunk, empty cask</figcaption></figure>' \
        if (HERE / 'ichor_casks.webp').exists() else ''
    cols = ''.join(f'<li><span class="sw sw{i}"></span><b>{esc(s)}</b> {esc(c)}</li>'
                   for i, (s, c) in enumerate(CASK_COLOURS))
    places = ''.join(f'<tr><td>{esc(p)}</td><td class="num">{n}</td></tr>' for p, n in CASK_PLACES)
    return f'''
<section id="casks">
  <div class="sechead"><span class="eyebrow">Stat casks</span><h2>Ichor casks: +4 to one stat</h2>
    <p class="lede">The Kreegan version of MM's stat barrels: a waist-high pod-vat of chitin with bone bands and a
      glowing membrane top. Click one and the selected character drinks: +4 to that cask's stat, permanently. The
      membrane splits and the cask stays empty. The colours follow MM's barrels, so players read them at once.</p></div>
  {img}
  <div class="twocol">
    <div class="side"><h3>Colours</h3><ul class="swatches">{cols}</ul></div>
    <div class="side"><h3>Where, on map 1</h3>
      <div class="tablewrap"><table style="min-width:0"><tbody>{places}</tbody>
        <tfoot><tr><td>Total</td><td class="num">{total}</td></tr></tfoot></table></div>
      <p class="muted">{total} casks give {total * 4} stat points across the party (about {total} per character if
        shared evenly). The count is a dial: set it after the first full play of the map.</p></div>
  </div>
</section>'''


def meteors_section():
    return '''
<section id="meteors">
  <div class="sechead"><span class="eyebrow">Meteor strikes</span><h2>Fire from the sky</h2>
    <p class="lede">Every few minutes a burning rock streaks down somewhere near the party. The ground shakes by
      distance, and anything caught in the blast that isn't fire-proof takes heavy damage. The Kreegan are immune to
      fire, so a meteor among them hurts only you, but it can kill Ashkites, Gloamers and Ancient machines. Pulling
      those under a strike is a trick worth learning.</p></div>
  <div class="tablewrap"><table class="spec" style="min-width:0">
    <tbody>
      <tr><th>When</th><td>Outdoors on map 1, about one every 2–4 minutes of real time, three times as often over the
        Strike Field. None in the first minute after arrival. They wait while turn-based combat runs.</td></tr>
      <tr><th>Warning</th><td>Three seconds before impact: a streak across the sky, a rising roar, and a glowing ring
        on the ground where it will land. Enough time to step out at a run.</td></tr>
      <tr><th>Where</th><td>Half land within 1,500 units of the party, the rest elsewhere in sight. Never on Gate Mesa,
        at a dungeon door or a well.</td></tr>
      <tr><th>Blast</th><td>768 units across the impact. 250–500 fire damage at the centre, half at the edge.
        Fire resistance and Protection from Fire count. Under the MAW ruleset the damage scales with MAW's monster
        damage curve instead (the number set with MAW's Hesper balance).</td></tr>
      <tr><th>Who is hurt</th><td>The party; Ashkites, Gloamers, Bile Bloats and Ancient machines. Not the Kreegan:
        the castes, hounds, Cinderlings, Pyre-Gogs and brood are made fire-immune in their monster rows.</td></tr>
      <tr><th>Shake</th><td>Full strength within 1,500 units (about 1.2 seconds), fading to nothing at 6,000. Far
        strikes are a rumble you hear more than feel.</td></tr>
      <tr><th>After</th><td>A smoking crater that burns for ten seconds. One in four leaves a star-iron shard to pick
        up (worth selling).</td></tr>
      <tr><th>Meteor drops</th><td>Slice 1's rarer meteor drops stay: a pod lands with a squad inside.</td></tr>
      <tr><th>Built from</th><td>A map timer in the map's Lua. <code>evt.CastSpell</code> fires a large fire projectile
        from high above at the point (the spell's area damage applies resistances). <code>evt.CameraShake</code> takes
        the impact point with 1,500 and 6,000 as its radii. <code>evt.SpawnWorldEffect</code> draws the warning ring.
        All three are already used by slice 1's meteor drops. The burning crater needs a check: a ground fire that
        hurts may need engine work.</td></tr>
    </tbody>
  </table></div>
</section>'''


def hall_section():
    wings = ''.join(f'<li><span><b>{esc(n)}.</b> {esc(t)}</span></li>' for n, t in HALL_WINGS)
    return f'''
<section id="hall">
  <div class="sechead"><span class="eyebrow">The L dungeon</span><h2>The Hall of Sins, grown to a temple</h2>
    <p class="lede">Map 1's big dungeon is the Hall of Sins, rebuilt at the scale of MM6's Supreme Temple of Baa. It is
      the Kreegan temple in the middle of the map. Ward I stays at its altar halfway in, and the final boss and the
      Archive of the Eaten wait at the deepest point.</p></div>
  <div class="twocol">
    <div class="side">
      <div class="tablewrap"><table style="min-width:0">
        <thead><tr><th></th><th class="num">Rooms and passages</th><th class="num">Faces</th><th class="num">Size (units)</th></tr></thead>
        <tbody>
          <tr><td>{esc(BAA['name'])}</td><td class="num">{BAA['sectors']}</td><td class="num">{BAA['faces']:,}</td><td class="num">{BAA['extent']}</td></tr>
          <tr><td>{esc(HALL_NOW['name'])}</td><td class="num">{HALL_NOW['sectors']}</td><td class="num">{HALL_NOW['faces']:,}</td><td class="num">{HALL_NOW['extent']}</td></tr>
          <tr><td><b>Hall of Sins, target (L)</b></td><td class="num"><b>60–70</b></td><td class="num"><b>4,000–6,000</b></td><td class="num"><b>about 15,000 × 11,000</b></td></tr>
        </tbody>
      </table></div>
      <p class="muted">Read from the installed BLV files. The target has more faces than Baa because Hesper's rooms
        carry more geometry (ribs, horn pillars) than MM6's.</p>
      <p>The Archive is where the party learns <a href="#implants">Implants</a>, the new skill below.</p>
    </div>
    <div class="side"><h3>Wings</h3><ol class="steps">{wings}</ol></div>
  </div>
</section>'''


# Implants: a new per-character skill with its own equipment view beside the jewelry view (the user, 2026-11-25).
# Sockets: (id, label, x, y) in the 176 x 345 logical-pixel overlay, the jewelry panel's size; mastery that opens it.
IMPLANT_SOCKETS = [
    ('cranial', 'Cranial', 68, 22, 'Novice'), ('cardiac', 'Cardiac', 68, 112, 'Novice'),
    ('spinal', 'Spinal', 68, 196, 'Expert'), ('dermal', 'Dermal', 14, 132, 'Expert'),
    ('optic', 'Optic', 122, 38, 'Master'), ('neural', 'Neural', 122, 132, 'Grandmaster'),
]
JEWELRY_SLOTS = [('Gauntlets', 21, 68, 40, 72), ('Amulet', 112, 68, 40, 72),
                 ('Ring', 21, 177, 40, 40), ('Ring', 69, 177, 40, 40), ('Ring', 117, 177, 40, 40),
                 ('Ring', 21, 225, 40, 40), ('Ring', 69, 225, 40, 40), ('Ring', 117, 225, 40, 40)]
MASTERY = [('Novice', 'Learned in the Archive of the Eaten', '2: Cranial, Cardiac'),
           ('Expert', 'Skill 4; the Lantern, after the Archive', '4: + Spinal, Dermal'),
           ('Master', 'Skill 7; the Lantern, after Ward II', '5: + Optic'),
           ('Grandmaster', 'Skill 10; the Lantern, on the second map', '6: + Neural')]
IMPLANTS = [
    ('Ember Lattice', 'Dermal', '+3 fire resistance', 'Master: lava and meteor burns halved'),
    ('Chitin Graft', 'Dermal', '+2 armour class', 'Grandmaster: never knocked back'),
    ('Ichor Filter', 'Cardiac', '+2 poison and disease resistance', 'Master: immune to disease'),
    ('Kreegan Heart', 'Cardiac', '+1 hit point regenerated every 10 seconds', 'Master: also while resting doubled'),
    ('Rage Gland', 'Cardiac', '+2 Might', 'Expert: +1 damage per level with melee weapons'),
    ('Neural Loom', 'Cranial', '+2 Intellect and Personality', 'Master: +1 spell point regenerated every 10 seconds'),
    ('Reflex Mesh', 'Spinal', '1 % faster recovery', 'Grandmaster: immune to Paralysed'),
    ('Hunter\'s Eye', 'Optic', '+2 Accuracy, +1 ranged damage', 'Master: monsters within 2,000 units on the minimap'),
    ('Hive Whisper', 'Neural', '+1 to all seven stats', 'Grandmaster: Kreegan of your level or lower fear you'),
]


def implants_svg():
    k = 1.4
    w, h = 176, 345
    out = ['<svg viewBox="0 0 560 520" role="img" aria-label="To scale: the existing jewelry overlay with gauntlets, '
           'amulet and six rings beside the proposed implants overlay of the same size, six sockets on a body '
           'schematic, each opened by a mastery of the Implants skill" class="implsvg">']
    for ox, title in ((20, 'Jewelry view (today)'), (310, 'Implants view (new)')):
        out.append(f'<text x="{ox + w * k / 2}" y="22" class="it">{title}</text>')
        out.append(f'<rect x="{ox}" y="36" width="{w * k}" height="{h * k}" rx="4" class="ipanel"/>')
    for name, x, y, sw, sh in JEWELRY_SLOTS:
        out.append(f'<rect x="{20 + x * k}" y="{36 + y * k}" width="{sw * k}" height="{sh * k}" rx="3" class="islot"/>'
                   f'<text x="{20 + (x + sw / 2) * k}" y="{36 + (y + sh / 2) * k + 4}" class="il">{name}</text>')
    ox = 310
    # body schematic: head, neck, torso, spine line
    out.append(f'<circle cx="{ox + 88 * k}" cy="{36 + 42 * k}" r="{24 * k}" class="ibody"/>')
    out.append(f'<path d="M{ox + 52 * k},{36 + 96 * k} Q{ox + 88 * k},{36 + 78 * k} {ox + 124 * k},{36 + 96 * k} '
               f'L{ox + 116 * k},{36 + 250 * k} L{ox + 60 * k},{36 + 250 * k} Z" class="ibody"/>')
    out.append(f'<line x1="{ox + 88 * k}" y1="{36 + 96 * k}" x2="{ox + 88 * k}" y2="{36 + 250 * k}" class="ispine"/>')
    for sid, label, x, y, m in IMPLANT_SOCKETS:
        cls = 'isock' if m in ('Novice', 'Expert') else 'isock locked'
        out.append(f'<rect x="{ox + x * k}" y="{36 + y * k}" width="{40 * k}" height="{40 * k}" rx="20" class="{cls}"/>'
                   f'<text x="{ox + (x + 20) * k}" y="{36 + (y + 20) * k - 2}" class="il">{label}</text>'
                   f'<text x="{ox + (x + 20) * k}" y="{36 + (y + 20) * k + 12}" class="im">{m}</text>')
    out.append(f'<text x="{ox + 88 * k}" y="{36 + 318 * k}" class="im">dark sockets: not yet opened</text>')
    out.append('</svg>')
    return '\n'.join(out)


def implants_section():
    mast = ''.join(f'<tr><td><b>{esc(m)}</b></td><td>{esc(how)}</td><td>{esc(s)}</td></tr>' for m, how, s in MASTERY)
    imps = ''.join(f'<tr><td><b>{esc(n)}</b></td><td>{esc(s)}</td><td>{esc(p)}</td><td class="muted">{esc(x)}</td></tr>'
                   for n, s, p, x in IMPLANTS)
    return f'''
<section id="implants">
  <div class="sechead"><span class="eyebrow">A new skill</span><h2>Implants</h2>
    <p class="lede">Implants is a new skill each character learns on their own, the one exception to "no new skills".
      Ancient implants are a new kind of item, worn in sockets on a view of their own beside the jewelry view. The
      skill decides how many sockets are open and how strong each implant is. The Archive of the Eaten in the Hall of
      Sins teaches it and hands out the first four implants. More come from Kreegan nobles and bosses, who keep what
      they harvest, and from vaults.</p></div>
  <div class="twocol">
    <figure class="mapfig">{implants_svg()}
      <figcaption>The jewelry overlay as it is in <code>character.yml</code> (176 × 345, opened by the magnifier on the
        paperdoll), and the implants overlay at the same size and place, opened by a second button beside the
        magnifier. The button shows only for a character who knows the skill. Implants go in by drag and drop, as
        rings do.</figcaption>
    </figure>
    <div class="side">
      <h3>Mastery and sockets</h3>
      <div class="tablewrap"><table style="min-width:0">
        <thead><tr><th>Mastery</th><th>How</th><th>Sockets open</th></tr></thead><tbody>{mast}</tbody></table></div>
      <p class="muted">Hesper has no trainers, so the Lantern grants the masteries. Every class can reach
        Grandmaster. The skill-point cost follows MM's usual rule.</p>
      <h3>How strong an implant is</h3>
      <p>Each implant gives a fixed amount per skill level, read the same way as a spell's per-level line, plus one
        line that only works from a given mastery. At skill 10 a Rage Gland gives +20 Might.</p>
    </div>
  </div>
  <h3>Examples</h3>
  <div class="tablewrap"><table>
    <thead><tr><th>Implant</th><th>Socket</th><th>Per skill level</th><th>Mastery line</th></tr></thead>
    <tbody>{imps}</tbody></table></div>
  <p class="callout"><b>Engine work, shared by every world:</b> a skill row in the engine tables (and in MAW's ruleset),
    an item type with six equipment slots per character (old saves load with them empty), the overlay and its button
    (layout, drawing and input built on the jewelry panel's), and the effects through the existing item-enchant code.
    The button and slots stay hidden until a character learns the skill, so MM6–MM9 and Xeen look and play the same.
    This is the largest single feature on this page; its size gets estimated from a read of the code before it is
    scheduled.</p>
</section>'''


CSS = r'''
/* Layout: a dark field atlas; one column of sections, the map as a large plate with its lists beside it. */
:root {
  --ground: #110b0d; --panel: #1b1316; --rule: #3b282b; --ink: #ecdcd1; --muted: #b19b92;
  --ember: #f2893d; --lava: #e0482a; --violet: #9c7bc8; --brim: #d6b84a; --good: #8fcf7a; --bad: #e57a6a;
  --display: "Fondamento", "Palatino Linotype", Georgia, serif;
  --body: "Alegreya Sans", "Segoe UI", system-ui, sans-serif;
  color-scheme: dark;
}
html { background: var(--ground); }
body { background: var(--ground); color: var(--ink); font: 16.5px/1.55 var(--body); }
main { max-width: 1240px; margin: 0 auto; padding-block: 36px 72px;
  padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px));
  display: grid; gap: 56px; }
h1, h2, h3 { font-family: var(--display); font-weight: 400; margin: 0; text-wrap: balance; }
h1 { font-size: clamp(40px, 6.5vw, 72px); line-height: 1.02; }
h2 { font-size: clamp(32px, 4.5vw, 48px); }
h3 { font-size: 24px; margin-top: 8px; }
p { margin: 0; }
a { color: var(--ember); }
code { color: var(--violet); font-size: 14px; overflow-wrap: anywhere; }
.muted { color: var(--muted); }
.eyebrow { font-size: 13px; letter-spacing: .1em; text-transform: uppercase; color: var(--ember); }
.lede { color: var(--muted); max-width: 72ch; }
header.top { display: grid; gap: 16px; }
.decisions { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 14px; }
.decisions div { border-top: 2px solid var(--ember); padding-top: 10px; display: grid; gap: 4px; align-content: start; }
.decisions b { font-family: var(--display); font-weight: 400; font-size: 21px; }
.decisions span { color: var(--muted); font-size: 15px; }
section { display: grid; gap: 18px; }
.sechead { display: grid; gap: 8px; }
.twocol { display: grid; grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr); gap: 32px; align-items: start; }
.twocol > * { min-width: 0; }
.gridcmp { width: 100%; height: auto; max-width: 100%; }
.g-rim { fill: #2a1d20; stroke: var(--muted); stroke-width: 1; }
.g-walk { fill: #3d2a24; stroke: var(--ember); stroke-width: 1.5; }
.gtitle { fill: var(--ink); font: 400 19px var(--display); text-anchor: middle; }
.gnum { fill: var(--ink); font: 600 14px var(--body); text-anchor: middle; }
.gsub { fill: var(--muted); font: 12px var(--body); text-anchor: middle; }
ul, ol { margin: 0; padding-left: 1.1em; display: grid; gap: 6px; }
.names { list-style: none; padding: 0; display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px; }
.names li { border: 1px solid var(--rule); border-radius: 4px; padding: 12px 14px; display: grid; gap: 4px; }
.names li.pick { border-color: var(--ember); }
.names b { font-family: var(--display); font-weight: 400; font-size: 26px; }
.names span { color: var(--muted); font-size: 15px; }
.names em { color: var(--ember); font-style: normal; font-size: 13px; letter-spacing: .06em; text-transform: uppercase; }
.mapgrid { display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(0, 1fr); gap: 28px; align-items: start; }
.mapgrid > * { min-width: 0; }
.mapfig { margin: 0; display: grid; gap: 8px; }
figure figcaption { color: var(--muted); font-size: 14px; }
.map { width: 100%; height: auto; max-width: 100%; background: #0c0809; border: 1px solid var(--rule); border-radius: 4px; }
.map .rimfill { fill: #1a1214; } .map .rimhatch { stroke: #2b1d20; stroke-width: 3; }
.map .walk { fill: none; stroke: var(--ink); stroke-width: 1.5; stroke-dasharray: 2 4; opacity: .5; }
.map .region.ash { fill: #3a3332; } .map .region.creep { fill: #3b2238; }
.map .edge.sea { fill: var(--lava); fill-opacity: .6; }
.map .edge.cliff { fill: #0a0708; stroke: #6c5a5c; stroke-width: 1; }
.map .edge.rift { fill: #050304; stroke: var(--lava); stroke-width: 1.5; stroke-dasharray: 3 3; }
.map .area { fill: #ffffff; fill-opacity: .06; stroke: var(--muted); stroke-opacity: .5; stroke-width: 1; }
.map .area.camp { fill: var(--lava); fill-opacity: .22; stroke: var(--lava); stroke-opacity: .9; stroke-width: 1.5; }
.map .area.hall { fill: var(--ember); fill-opacity: .16; stroke: var(--ember); stroke-width: 1.5; }
.map .area.crater { fill: #000; fill-opacity: .45; }
.map .ichor { fill: #8a2a5a; fill-opacity: .75; stroke: #d06aa0; stroke-width: 1.2; }
.map .lava { fill: none; stroke: var(--lava); stroke-width: 9; stroke-linecap: round; stroke-linejoin: round; opacity: .95; }
.map .fossil { fill: none; stroke: #d9cbb0; stroke-width: 7; stroke-dasharray: 3 5; stroke-linecap: round; opacity: .8; }
.map .road { fill: none; stroke: #e8d6b8; stroke-width: 2; stroke-dasharray: 7 6; opacity: .75; }
.map .bridge { fill: #e8d6b8; stroke: #0c0809; stroke-width: 2; }
.map .pod { fill: var(--ember); stroke: #0c0809; stroke-width: 2; }
.map .cask { fill: #c07ad8; stroke: #0c0809; stroke-width: 1.2; }
.map .diag { stroke: var(--ink); stroke-width: 2.5; stroke-dasharray: 14 8; opacity: .35; }
.map .arrowhead { fill: var(--ink); opacity: .6; }
.map .lbl { fill: var(--ink); font: 13px var(--body); text-anchor: middle; paint-order: stroke; stroke: #0c0809; stroke-width: 3px; }
.map .area-lbl { fill: var(--muted); font-size: 12px; }
.map .edge-lbl { fill: var(--muted); font: 400 15px var(--display); letter-spacing: .06em; }
.map .region-lbl { font: 400 16px var(--display); letter-spacing: .08em; fill: var(--ink); opacity: .85; }
.map .poi circle { fill: #0c0809; stroke: var(--ink); stroke-width: 1.5; }
.map .poi text { fill: var(--ink); font: 700 11px var(--body); text-anchor: middle; }
.map .poi.on circle { fill: var(--ember); } .map .poi.on text { fill: #1a0d08; }
.map .font path { fill: #d06aa0; stroke: #0c0809; stroke-width: 2; }
.map .font text { fill: #1a0d08; font: 700 10px var(--body); text-anchor: middle; }
.map .dng rect { fill: var(--ember); stroke: #0c0809; stroke-width: 2; }
.map .dng.big rect { fill: var(--ink); }
.map .dng text { fill: #1a0d08; font: 700 11px var(--body); text-anchor: middle; }
.side { display: grid; gap: 12px; align-content: start; }
.dlist { list-style: none; padding: 0; gap: 8px; }
.dlist b { display: inline-block; min-width: 2.8em; color: var(--ember); font-variant-numeric: tabular-nums; }
.dlist span { color: var(--muted); font-size: 14.5px; }
.dlist .size { font-size: 12px; border: 1px solid var(--rule); border-radius: 3px; padding: 0 5px; margin-left: 4px; color: var(--muted); }
.dlist .size.big { border-color: var(--ink); color: var(--ink); }
.plist { list-style: none; padding: 0; gap: 6px; font-size: 14.5px; }
.plist li { display: grid; grid-template-columns: 1.8em minmax(0, 1fr); gap: 6px; padding: 2px 4px; border-radius: 3px; }
.plist li b { color: var(--ink); font-variant-numeric: tabular-nums; text-align: right; }
.plist li span { color: var(--muted); } .plist li strong { color: var(--ink); font-weight: 500; }
.plist li.on { background: #2a1a1c; }
.edges { display: grid; gap: 12px; }
.edgegrid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px; }
.edgegrid div { display: grid; gap: 4px; align-content: start; }
.edgegrid b { color: var(--ink); } .edgegrid span { color: var(--muted); font-size: 15px; }
.paints { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 14px; }
.paint { margin: 0; display: grid; gap: 6px; }
.paint img { width: 100%; aspect-ratio: 3 / 2; object-fit: cover; border-radius: 3px; }
.paint.wide img { aspect-ratio: auto; }
.paints.one { max-width: 760px; }
.tablewrap { overflow-x: auto; }
table { border-collapse: collapse; width: 100%; font-size: 14.5px; min-width: 760px; }
th, td { text-align: left; padding: 7px 10px; border-bottom: 1px solid var(--rule); vertical-align: top; }
thead th { color: var(--muted); font-weight: 500; font-size: 13px; letter-spacing: .04em; }
th.zone { font-family: var(--display); font-weight: 400; font-size: 17px; color: var(--ember); }
table.spec th { width: 9em; color: var(--ember); font-weight: 500; }
td.code { color: #d06aa0; font-weight: 700; font-variant-numeric: tabular-nums; }
td.up { color: var(--ink); } td.down { color: var(--bad); }
.num { text-align: right; font-variant-numeric: tabular-nums; }
td.ev { color: var(--muted); }
tfoot td { color: var(--ink); font-weight: 600; border-bottom: none; }
.swatches { list-style: none; padding: 0; display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 8px; }
.swatches li { display: flex; gap: 10px; align-items: center; color: var(--muted); }
.swatches b { color: var(--ink); font-weight: 500; }
.sw { width: 18px; height: 18px; border-radius: 50%; flex: none; box-shadow: 0 0 10px currentColor; }
.sw0 { background: #d8302a; color: #d8302a; } .sw1 { background: #f0862e; color: #f0862e; }
.sw2 { background: #e6cf3c; color: #e6cf3c; } .sw3 { background: #8fcf3a; color: #8fcf3a; }
.sw4 { background: #4aa6f0; color: #4aa6f0; } .sw5 { background: #9a5ae0; color: #9a5ae0; }
.sw6 { background: #f2ece2; color: #f2ece2; }
.bars { display: grid; gap: 6px; }
.bar-row, .bars-head { display: grid; grid-template-columns: minmax(0, 15em) minmax(0, 1fr) 3.2em 3.6em; gap: 12px; align-items: center; font-size: 14.5px; }
.bars-head { color: var(--muted); font-size: 12.5px; }
.bars-head span:nth-child(n+3) { text-align: right; }
.bar-name { color: var(--muted); }
.bar-row.hesper .bar-name { color: var(--ink); font-weight: 600; }
.bar-track { position: relative; height: 18px; }
.bar { position: absolute; left: 0; top: 2px; bottom: 2px; background: #6b5a55; border-radius: 0 4px 4px 0; }
.bar-row.slice .bar { background: #9a6c52; }
.bar-row.hesper .bar { background: var(--ember); }
.bar-tip { position: absolute; left: 0; bottom: 120%; background: var(--panel); border: 1px solid var(--rule); color: var(--ink);
  font-size: 13px; padding: 3px 8px; border-radius: 4px; white-space: nowrap; opacity: 0; pointer-events: none; }
.bar-row:hover .bar-tip { opacity: 1; }
.bar-val, .bar-den { text-align: right; font-variant-numeric: tabular-nums; }
.bar-den { color: var(--muted); }
.city { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 16px; }
.city figure { margin: 0; display: grid; gap: 6px; }
.city img { width: 100%; aspect-ratio: 3 / 2; object-fit: cover; border-radius: 4px; }
.steps { counter-reset: s; list-style: none; padding: 0; gap: 10px; }
.steps li { counter-increment: s; display: grid; grid-template-columns: 2em minmax(0, 1fr); gap: 8px; }
.steps li::before { content: counter(s); font-family: var(--display); font-size: 22px; color: var(--ember); line-height: 1.1; }
.implsvg { width: 100%; height: auto; max-width: 100%; }
.implsvg .it { fill: var(--ink); font: 400 17px var(--display); text-anchor: middle; }
.implsvg .ipanel { fill: #1a1214; stroke: var(--rule); stroke-width: 1.5; }
.implsvg .islot { fill: #2a1d20; stroke: var(--muted); stroke-width: 1; }
.implsvg .ibody { fill: none; stroke: #5a4648; stroke-width: 2; }
.implsvg .ispine { stroke: #5a4648; stroke-width: 2; stroke-dasharray: 4 4; }
.implsvg .isock { fill: #3a2228; stroke: var(--ember); stroke-width: 1.5; }
.implsvg .isock.locked { fill: #120c0e; stroke: #5a4648; }
.implsvg .il { fill: var(--ink); font: 600 11px var(--body); text-anchor: middle; }
.implsvg .im { fill: var(--muted); font: 10px var(--body); text-anchor: middle; }
.callout { border-left: 3px solid var(--ember); padding: 4px 0 4px 14px; color: var(--muted); }
.callout b { color: var(--ink); }
@media (max-width: 860px) {
  .mapgrid, .twocol, .city { grid-template-columns: minmax(0, 1fr); }
  .bar-row, .bars-head { grid-template-columns: minmax(0, 9em) minmax(0, 1fr) 2.8em 3.2em; gap: 8px; }
}
'''

JS = r'''
document.querySelectorAll('[data-poi]').forEach(function (el) {
  var key = el.getAttribute('data-poi');
  function set(on) { document.querySelectorAll('[data-poi="' + key + '"]').forEach(function (n) { n.classList.toggle('on', on); }); }
  el.addEventListener('mouseenter', function () { set(true); });
  el.addEventListener('mouseleave', function () { set(false); });
});
'''


def page(format_html):
    med = sorted(a for n, a in SHIPPED)[len(SHIPPED) // 2]
    total = sum(r[5] for r in MAP['monsters'])
    names = ''.join(f'<li class="{"pick" if pick else ""}">{"<em>Suggested</em>" if pick else ""}<b>{esc(n)}</b>'
                    f'<span>{esc(t)}</span></li>' for n, t, pick in NAMES)
    camp = ('<figure class="paint"><img src="war_camp.webp" alt="Ashgate war camp" loading="lazy">'
            '<figcaption>Ashgate before the raid</figcaption></figure>') if (HERE / 'war_camp.webp').exists() else ''
    city = ''
    if (HERE / 'city_garrisoned.webp').exists():
        city = ('<div class="city"><figure><img src="city_garrisoned.webp" alt="Hornholt garrisoned" loading="lazy">'
                '<figcaption>Hornholt garrisoned</figcaption></figure><figure><img src="city_annihilated.webp" '
                'alt="Hornholt annihilated" loading="lazy"><figcaption>Hornholt annihilated</figcaption></figure></div>')
    return f'''<title>Hesper Two-Map Plan</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fondamento&family=Alegreya+Sans:wght@400;500;600;700&display=swap">
<style>{CSS}</style>
<main>
<header class="top">
  <span class="eyebrow">Hesper · design round 2 · for review before work starts · 2026-11-25</span>
  <h1>Hesper on two maps</h1>
  <p class="lede">Hesper becomes two big outdoor maps, each 25 % wider and longer than an MM6–MM8 map with a full
    scenery rim. This round designs the first map in full: arrival in one corner, the way on in the opposite one,
    natural edges, seven dungeons with one L-sized temple, Kreegan wells and stat casks, and meteors. The second map
    gets designed once the first is playable end to end.</p>
  <div class="decisions">
    <div><b>Corner to corner</b><span>Arrive in the south-west on Gate Mesa; leave through the Brimstone Gap in the
      north-east. Lava sea, glass cliffs, creep ridge and a rift close the four sides.</span></div>
    <div><b>An L dungeon, a new skill</b><span>The Hall of Sins grows to the Supreme Temple of Baa's size. Its Archive
      teaches Implants, a per-character skill with its own view beside the jewelry.</span></div>
    <div><b>Wells, casks, ichor</b><span>Seven wells and fountains, each with a clear effect and most with a price.
      {sum(n for _, n in CASK_PLACES)} +4 stat casks. Hive ichor as a new liquid.</span></div>
    <div><b>Meteors and {total} monsters</b><span>Strikes with a warning, distance-based shake and heavy fire
      damage the Kreegan shrug off. The late-game median is {med} monsters.</span></div>
  </div>
</header>

<section id="name">
  <div class="sechead"><span class="eyebrow">Name of map 1</span><h2>A Kreegan name</h2>
    <p class="lede">"Cinder Reach" reads like any fire map. Candidates that sound like the Kreegan; the page uses the
      suggested one as a working name.</p></div>
  <ul class="names">{names}</ul>
</section>

{map_section(MAP)}

{hall_section()}

{implants_section()}

{fonts_section()}

{casks_section()}

{meteors_section()}

<section id="ashgate">
  <div class="sechead"><span class="eyebrow">The settlement to wipe out</span><h2>Raze Ashgate</h2>
    <p class="lede">Ashgate is map 1's Kreegan settlement: a walled war camp with two dungeons inside (the Crucible and
      the Kennels), 44 defenders and four brood tents that hatch defenders while they stand. Kill every defender and
      break the tents. The counter shows on the status line ("Ashgate: 12 defenders, 1 tent left"), and the
      minimap marks the last few. When it reaches zero, the camp switches to its burnt state for good. Its square's
      Well of Fury and its ichor stores (one cask of each colour) open, and the Lantern pays out. The bigger version,
      the city of Hornholt, belongs to the second map.</p></div>
  {f'<div class="paints one">{camp}</div>' if camp else ''}
</section>

<section id="density">
  <div class="sechead"><span class="eyebrow">Monster density</span><h2>More monsters than an MM6–MM8 map</h2>
    <p class="lede">Monsters on the map when it fills, against shipped late-game outdoor maps (spawn markers and
      map_stats group sizes, measured 2026-11-23). The right-hand number is per 100 square cells, which allows for
      the bigger square.</p></div>
  <div class="bars-head"><span>Map</span><span></span><span>Monsters</span><span>/100 c²</span></div>
  {chart()}
  <p class="callout"><b>Where this lands.</b> About 2.6 monsters per 100 square cells against a late-game median of 1.7,
    well under the Mire of the Damned's 4.8. Timed events (meteor drops, vents, egg hatches, night brood waves) come on
    top. Frame time gets measured on the map's first build against Mire of the Damned on the same PC.</p>
</section>

<section id="format">
  <div class="sechead"><span class="eyebrow">Engine and Map Studio</span><h2>A bigger grid: ODM v2</h2></div>
  <div class="twocol">
    <figure class="mapfig">{svg_grid_compare()}
      <figcaption>Both grids to one scale. 25 % per side inside the classic grid would leave about 7 cells of rim, so
        the edge would show; a 160-cell grid keeps 23.</figcaption>
    </figure>
    <div class="side">{format_html}</div>
  </div>
</section>

<section id="later">
  <div class="sechead"><span class="eyebrow">After map 1 is done</span><h2>The second map</h2>
    <p class="lede">The Brimstone Shelf and the Crown with dungeons D08–D14, Ward III, the Crown Shield and the city
      of Hornholt to annihilate. It is reached through the Brimstone Gap and gets its own design round once
      {esc(MAP_NAME)} plays end to end. These paintings are a first look.</p></div>
  {city}
</section>

<section id="decide">
  <div class="sechead"><span class="eyebrow">For you</span><h2>Decisions</h2></div>
  <ol class="steps">
    <li><span><b>The map's name:</b> {esc(MAP_NAME)}, or another from the list?</span></li>
    <li><span><b>Implants:</b> are the six sockets, the masteries that open them and the example implants the right
      shape? Should every class reach Grandmaster?</span></li>
    <li><span><b>Meteors under MAW:</b> scale with MAW's monster damage, to be set with MAW's Hesper balance?</span></li>
    <li><span><b>Cask count:</b> {sum(n for _, n in CASK_PLACES)} casks, {sum(n for _, n in CASK_PLACES) * 4} stat
      points on map 1. Fine as a start?</span></li>
  </ol>
</section>
</main>
<script>{JS}</script>
'''


FORMAT_PENDING = '<p class="lede">Scope of the engine and Map Studio change: being measured.</p>'


def main():
    fmt = HERE / 'format.html'
    (HERE / 'index.html').write_text(page(fmt.read_text() if fmt.exists() else FORMAT_PENDING))
    layout = {'grid': GRID, 'walk_cells': WALK, 'cell_units': 512, 'map': MAP, 'fonts': FONTS,
              'cask_places': CASK_PLACES}
    (HERE / 'layout.json').write_text(json.dumps(layout, indent=1, default=list) + '\n')
    for name, actors, dens, kind in density_rows():
        print(f'{name:32s} {actors:4d}  {dens:.2f}')


if __name__ == '__main__':
    main()
