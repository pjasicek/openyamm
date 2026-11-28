#!/usr/bin/env python3
"""Hesper map 2 (working name Vharakesh): the design data and the review page.

Designed 2026-11-25 by the orchestrator (Claude session openyamm-84) after the user played map 1 (Kreegfall) and asked
for "concrete, detailed stuff for the second outdoor map + the dungeons", leaving the look to the deciders. Rulings:
DECISIONS.md H-68 (regions keep their key colours; an Ancient thread in the Ruins of the Eaten and D10's core; the
Crown pure Kreegan), H-69 (arrive in the south-west from map 1's Brimstone Gap; the finale in the north-east),
H-70 (three sky stages), H-71 (the Crown caldera inside the walkable square, passes shut by the shield).

Same grid and conventions as map 1 (concept/two_maps/design.py): cells of 512 units on the 160-cell ODM v2 grid,
x east, y south, walkable 23.5..136.5.

    python3 design.py            writes index.html and layout.json beside this file
"""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location('map1', HERE.parent / 'two_maps' / 'design.py')
map1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(map1)
esc, pts, CSS, JS, SHIPPED = map1.esc, map1.pts, map1.CSS, map1.JS, map1.SHIPPED

GRID, WALK, S = 160, (23.5, 136.5), 4
NAME = 'Vharakesh'

MAP = {
    'id': 'vharakesh',
    'name': NAME,
    'stem': 'hh_vharakesh.odm',
    'regions': [
        {'name': 'The Brimstone Shelf', 'tint': 'brim',
         'poly': [(23.5, 136.5), (23.5, 23.5), (72, 23.5), (72, 86), (136.5, 86), (136.5, 136.5)]},
        {'name': 'The Crown', 'tint': 'crown', 'poly': [(72, 23.5), (136.5, 23.5), (136.5, 86), (72, 86)]},
    ],
    'ruins': [(50, 96), (98, 94), (100, 128), (50, 130)],
    'edges': [
        ('cliff', 'The Glass Teeth', [(23.5, 23.5), (27.5, 23.5), (28, 118), (23.5, 120)]),
        ('cliff', 'The Ashen Heights', [(23.5, 23.5), (136.5, 23.5), (136.5, 27.5), (27.5, 27.5)]),
        ('sea', 'The Burning Sea', [(124, 86), (136.5, 86), (136.5, 136.5), (110, 136.5), (114, 128), (120, 110)]),
        ('scarp', 'The Sulphur Scarp', [(23.5, 132.5), (110, 132.5), (110, 136.5), (23.5, 136.5)]),
    ],
    'caldera': (102, 52, 25),
    'passes': [(102, 77.5, 'South pass'), (77.5, 50, 'West pass')],
    'areas': [
        ('mouth', 'Gap mouth', [(25, 112), (42, 110), (44, 130), (25, 131)]),
        ('geysers', 'Geyser field', [(54, 64), (70, 62), (70, 82), (54, 84)]),
        ('forge', 'Hellforge cliff', [(30, 58), (46, 56), (46, 76), (30, 78)]),
        ('roost', 'Wyrm cliffs', [(32, 28), (58, 28), (56, 40), (34, 42)]),
        ('ridges', 'Gun ridges', [(78, 80), (126, 80), (126, 86), (78, 86)]),
        ('city', 'Hornholt', [(82, 58), (122, 58), (124, 74), (102, 78), (80, 72)]),
        ('causeway', 'Rib causeway', [(108, 100), (128, 100), (128, 106), (108, 106)]),
    ],
    'circles': [('crater', 'Hive-ship crater', 104, 46, 8)],
    'lava': [[(46, 66), (52, 70), (58, 76), (64, 90), (66, 110), (60, 132)],
             [(76, 92), (90, 96), (106, 98), (120, 100)]],
    'roads': [
        [(34, 122), (48, 112), (62, 104), (76, 100), (96, 92), (102, 84), (102, 78)],
        [(48, 112), (40, 96), (38, 82), (40, 72)],
        [(40, 72), (44, 54), (46, 40)],
        [(62, 104), (76, 112), (92, 114), (108, 104), (128, 103)],
        [(40, 96), (58, 90), (66, 74), (74, 56), (77.5, 50)],
        [(102, 78), (102, 66), (104, 56)],
        [(77.5, 50), (88, 44), (98, 36), (112, 32)],
    ],
    'bridges': [(64, 92, 'Basalt bridge'), (106, 98, 'Crust causeway'), (55, 72, 'Geyser span')],
    'dungeons': [
        ('D08', 'The Hellforge', 'M', 38, 68, 'The war-forge on the west cliff, molten runoff falling into the gorge. '
         'The Forgemaster and his capacitor columns.'),
        ('D09', 'Hellwyrm Roost', 'M', 44, 32, 'Cave mouth in the Wyrm cliffs under the Ashen Heights. Optional, the '
         'hardest M: the Cinder Matriarch.'),
        ('D10', 'Storm Spire', 'M', 130, 103, 'Offshore in the Burning Sea up the rib causeway; an Ancient conductor '
         'taken over by the hive. Ward III; breaking it ends the storm.'),
        ('D11', 'The Demon Gate', 'M', 86, 42, 'The portal yard inside the caldera, west. Gate surges until it is shut.'),
        ('D12', 'The Forsaken Palace', 'M', 114, 32, 'The nobles\' court on the caldera\'s north rim. Three duels.'),
        ('D13', 'The Hive-Ship', 'L', 104, 46, 'The crashed meteor-ship in the crater. The Hierarch at the reactor.'),
        ('D14', 'The Brood Throne', 'L', 120, 44, 'The Descent in the north-east, sealed until the reactor dies. '
         'The Hive Queen: the finale.'),
    ],
    'arrival': (34, 122),
    'finale': (120, 44),
    'pois': [
        ('Gap mouth', 34, 122, 'Arrival from Kreegfall\'s Brimstone Gap and Web beacon 3: a canyon mouth under the '
         'Glass Teeth. Two Lancers watch it; nothing more.'),
        ('Shelf camp', 42, 114, 'An empty Kreegan relay post: the Shelf Font (heals) and a cache. The base camp.'),
        ('Ruins of the Eaten', 74, 114, 'An Ancient facility the hive is digesting: pale alloy towers, hull plates and '
         'cold blue emergency light under red flesh. Corrupted machines; the Ruin Warden.'),
        ('Archive spire', 88, 120, 'The tallest Ancient tower, half swallowed. A locked vault opens with the Ruin '
         'Warden\'s core: implants and a Grandmaster-grade relic.'),
        ('Geyser field', 62, 72, 'Terraces where fire geysers burst on a timer; cross between bursts.'),
        ('Hellforge runoff', 48, 70, 'Molten metal falling from the forge into a gorge; the basalt bridge crosses it.'),
        ('Lightning circles', 52, 46, 'Scorched circles on the terraces; during the storm lightning strikes them.'),
        ('Wyrm cliffs', 46, 34, 'A Hellwyrm circles the heights and lands on a ridge to fight.'),
        ('Gun ridges', 98, 83, 'Six siege turrets on the caldera\'s south rim shell the road until destroyed.'),
        ('Rib causeway', 118, 103, 'A causeway of ribs out to the Storm Spire across the Burning Sea.'),
        ('Crown Shield', 102, 27, 'A red dome over the caldera; its two passes are shut until the three Wards fall.'),
        ('Hornholt', 102, 68, 'The Kreegan hive city round the crater: 112 defenders and six brood spires when the shield '
         'falls. Annihilate it.'),
        ('Blooding Ring', 90, 64, 'Huntmaster Vreth\'s duel arena (optional).'),
        ('Crown beacon', 102, 74, 'Web beacon 4 inside the south pass; lit when the shield falls.'),
        ('Great cannons', 124, 62, 'Four cannons on the caldera rim shell the inner road.'),
    ],
    'fonts': [('F1', 42, 112), ('F2', 76, 120), ('F3', 58, 96), ('F4', 112, 106), ('F5', 50, 36), ('F6', 96, 70)],
    'casks': [(98, 64), (100, 64), (102, 64), (104, 64), (106, 64), (98, 66), (100, 66),
              (70, 118), (72, 118), (36, 70), (42, 110), (124, 106), (54, 40), (110, 36)],
    'pods': [(52, 120), (36, 100), (60, 54), (48, 84), (84, 104), (96, 110), (66, 40), (116, 90)],
    'spires': [(88, 62), (96, 72), (110, 74), (118, 64), (112, 58), (92, 58)],
    'monsters': [
        ('Brimstone Shelf', 'Gap mouth and the camp', 'Two Lancers only (an arrival the party can take)', '100', 1, 2,
         'Nothing else within reach in the first minute'),
        ('Brimstone Shelf', 'Sulphur terraces and geyser field', 'Lancers, Pyre-Magogs, Harrowers', '100-110', 8, 32,
         'Geysers on a timer; lightning circles in the storm'),
        ('Brimstone Shelf', 'Ruins of the Eaten', 'Corrupted Drones, Sentinels, Grafted Wardens, Harrowers', '102-112', 8,
         30, 'The Ruin Warden (mini-boss) guards the Archive spire'),
        ('Brimstone Shelf', 'Hellforge cliff', 'Bulwarks, Troopers, Pyre-Magogs', '104-114', 7, 26, ''),
        ('Brimstone Shelf', 'Wyrm cliffs', 'Hellwyrm whelps; a Hellwyrm lands on a ridge', '108-118', 5, 9, ''),
        ('Brimstone Shelf', 'Causeway and coast', 'Lancers, Harrowers', '104-115', 6, 26, 'Lightning on the causeway'),
        ('Brimstone Shelf', 'Gun ridges', 'Siege turrets (stationary) and crews', '105-112', 6, 24,
         'Turrets shell the road until destroyed'),
        ('Brimstone Shelf', 'Roads', 'Harrower hunting parties, hound packs', '100-112', 6, 22, ''),
        ('The Crown', 'Caldera rim', 'Great cannons (stationary)', '110', 4, 4, 'Shell the inner road'),
        ('The Crown', 'Hornholt city', 'Troopers, Overseers, Nobles, Harrowers, Pyre Zealots, Hellmaws, Cerberi, '
         'Pit Lords at the bridges', '95-125', 22, 112, 'Musters when the shield falls; 6 brood spires hatch while alive'),
        ('The Crown', 'Demon Gate yard', 'Gate guards', '105-120', 4, 16, 'Gate surge of 8 every few minutes until D11'),
        ('The Crown', 'Palace approach', 'Noble patrols with energy shields', '110-125', 4, 12, ''),
        ('The Crown', 'Crater', 'Overseers, Harrowers, Brood', '100-120', 8, 28, ''),
        ('The Crown', 'Blooding Ring', 'Huntmaster Vreth and two hunters (optional)', '125', 1, 3, ''),
    ],
}

FONTS = [
    ('F1', 'Shelf Font', 'fountain', 'The Shelf camp by the arrival',
     'Restores the whole party\'s hit points and spell points.', 'None: the base camp.', 'Once a day'),
    ('F2', 'Coolant Vat', 'Ancient', 'Inside the Ruins of the Eaten',
     'The drinker grows 5 years younger.', 'Frozen: the drinker is Paralysed until cured.', 'Once per character'),
    ('F3', 'Sulphur Spring', 'well', 'On the terraces above the geyser field',
     '+5 Might and +5 Endurance, permanently.', 'The drinker is Poisoned.', 'Once per character'),
    ('F4', 'Storm Well', 'well', 'At the foot of the rib causeway',
     '+20 air resistance, permanently.', 'Lightning strikes the drinker for half their current hit points.',
     'Once per character'),
    ('F5', 'Wyrm Blood Pool', 'pool', 'Hidden on a ledge of the Wyrm cliffs',
     '+15 fire resistance and +3 Might, permanently.', 'The drinker is Afraid.', 'Once per character'),
    ('F6', 'Hive Nectar', 'fountain', 'Hornholt\'s square, once the city is annihilated',
     '+30 to every stat until the next rest.', 'Ages the drinker 2 years.', 'Once a day per character'),
    ('-', 'Black Ichor Pool', 'pool', 'One in each M and L dungeon (D08-D14)',
     'Hive Sight: every monster in the dungeon on the minimap for two hours.',
     'A brood wave of 6-8 hatches near the party.', 'Once a day'),
]

CASK_PLACES = [('Hornholt\'s treasury stores (one of each colour)', 7), ('Ruins of the Eaten', 2),
               ('Hellforge cliff', 1), ('Shelf camp', 1), ('Causeway', 1), ('Wyrm cliffs', 1), ('Palace rim', 1),
               ('Medium dungeons D08-D12 (4 each)', 20), ('Large dungeons D13, D14 (8 each)', 16)]

DIRECTIVES = [
    'Silence the guns: the six siege turrets on the gun ridges.',
    'Burn the Pods: the eight pods on the Shelf.',
    'Purge the Ruins: the Ruin Warden and its corrupted machines; the Archive spire opens.',
    'The Forgemaster (D08). The Cinder Matriarch (D09, optional).',
    'Third Ward: the Conductor and the Ward Heart on the Storm Spire (D10). The storm ends (H-70).',
    'Break the Crown: with all three Wards down the shield falls, the passes open and Hornholt musters.',
    'Shut the Demon Gate (D11). The Forsaken Palace: three nobles (D12).',
    'Annihilate Hornholt: every defender and the six brood spires; the city burns, its treasury opens.',
    'The Hierarch (D13): the reactor dies and the Descent opens.',
    'End the Brood: the Hive Queen in the Brood Throne (D14). The sky clears over all of Hesper.',
]

LOOK = [
    ('The Brimstone Shelf', 'brim',
     'Sulphur-yellow terraces stepping down to black glass cliffs and the Burning Sea. A permanent purple-black storm '
     'with green-white lightning lit from below by the lava; the eclipsed sun stands over the Crown in the north-east. '
     'Shared Kreegfall grounds (ash, basalt, ember crust) plus two new tiles: sulphur crust and glassy cliff.'),
    ('The Ruins of the Eaten', 'ruins',
     'The Custodian\'s look as one zone: pale Ancient alloy towers and hull plates, cold blue emergency light in their '
     'windows, red flesh and violet arteries climbing them, chitin plates growing in the cracks. D03\'s alloy and hull '
     'textures plus overgrown variants and one new tile of buried hull plates. The only place on Hesper where blue '
     'light fights red.'),
    ('The Crown', 'crown',
     'Pure Kreegan. A black caldera floor of resin paving and lava gutters, horn spires, rib bridges, the crashed '
     'hive-ship; crimson and ember under the black sun\'s corona. When Ward III falls the storm ends and this eclipse '
     'sky takes over the whole map; when the Queen dies the sky clears.'),
]


def svg_map(m):
    w = GRID * S
    a, b = WALK
    out = [f'<svg viewBox="0 0 {w} {w}" role="img" aria-label="Layout of {esc(m["name"])}: arrival from Kreegfall in the '
           f'south-west corner, the Crown caldera and the Brood Throne in the north-east, the Ruins of the Eaten between, '
           f'the Storm Spire offshore in the east" class="map">',
           '<defs><pattern id="rim2" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
           '<rect width="12" height="12" class="rimfill"/><line x1="0" y1="0" x2="0" y2="12" class="rimhatch"/>'
           '</pattern><marker id="arr2" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" '
           'orient="auto"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs>',
           f'<rect x="0" y="0" width="{w}" height="{w}" fill="url(#rim2)"/>']
    for r in m['regions']:
        out.append(f'<polygon points="{pts(r["poly"])}" class="region {r["tint"]}"/>')
    out.append(f'<polygon points="{pts(m["ruins"])}" class="ruins"/>')
    for kind, name, poly in m['edges']:
        out.append(f'<polygon points="{pts(poly)}" class="edge {kind}"><title>{esc(name)}</title></polygon>')
    cx, cy, r = m['caldera']
    out.append(f'<circle cx="{cx * S}" cy="{cy * S}" r="{r * S}" class="caldera"/>')
    out.append(f'<circle cx="{cx * S}" cy="{cy * S}" r="{(r + 1.5) * S}" class="shield"/>')
    for key, name, poly in m['areas']:
        out.append(f'<polygon points="{pts(poly)}" class="area {key}"/>')
    for key, name, x, y, rr in m['circles']:
        out.append(f'<circle cx="{x * S}" cy="{y * S}" r="{rr * S}" class="area crater"/>')
    for line in m['lava']:
        out.append(f'<polyline points="{pts(line)}" class="lava"/>')
    for road in m['roads']:
        out.append(f'<polyline points="{pts(road)}" class="road"/>')
    for x, y, name in m['bridges']:
        out.append(f'<rect x="{x * S - 7}" y="{y * S - 7}" width="14" height="14" class="bridge"><title>{esc(name)}</title></rect>')
    for x, y, name in m['passes']:
        out.append(f'<rect x="{x * S - 10}" y="{y * S - 10}" width="20" height="20" class="pass"><title>{esc(name)} '
                   f'(shut by the shield)</title></rect>')
    for x, y in m['pods']:
        out.append(f'<circle cx="{x * S}" cy="{y * S}" r="5" class="pod"><title>Spawning pod</title></circle>')
    for x, y in m['casks']:
        out.append(f'<rect x="{x * S - 3.5}" y="{y * S - 3.5}" width="7" height="7" class="cask"><title>Ichor cask</title></rect>')
    for x, y in m['spires']:
        out.append(f'<polygon points="{x * S},{y * S - 8} {x * S + 6},{y * S + 5} {x * S - 6},{y * S + 5}" class="spire">'
                   f'<title>Brood spire</title></polygon>')
    ax, ay = m['arrival']
    fx, fy = m['finale']
    out.append(f'<line x1="{(ax + 6) * S}" y1="{(ay - 6) * S}" x2="{(fx - 8) * S}" y2="{(fy + 10) * S}" class="diag" '
               f'marker-end="url(#arr2)"/>')
    out.append(f'<rect x="{a * S}" y="{a * S}" width="{(b - a) * S}" height="{(b - a) * S}" class="walk"/>')
    label = {'mouth': (33.5, 108.5), 'geysers': (62, 87), 'forge': (38, 81), 'roost': (53, 44.5),
             'ridges': (102, 90), 'city': (88, 80.5), 'causeway': (118, 98.5)}
    for key, name, poly in m['areas']:
        x, y = label[key]
        out.append(f'<text x="{x * S}" y="{y * S}" class="lbl area-lbl">{esc(name)}</text>')
    out.append(f'<text x="{104 * S}" y="{57 * S}" class="lbl area-lbl">Hive-ship crater</text>')
    out.append(f'<text x="{76 * S}" y="{126 * S}" class="lbl ruins-lbl">RUINS OF THE EATEN</text>')
    edge_lbl = {'The Glass Teeth': (17, 72, -90), 'The Ashen Heights': (80, 19, 0), 'The Burning Sea': (143, 110, 90),
                'The Sulphur Scarp': (66, 142, 0)}
    for kind, name, poly in m['edges']:
        x, y, rot = edge_lbl[name]
        tr = f' transform="rotate({rot} {x * S} {y * S})"' if rot else ''
        out.append(f'<text x="{x * S}" y="{y * S}" class="lbl edge-lbl"{tr}>{esc(name)}</text>')
    out.append(f'<text x="{40 * S}" y="{100 * S}" class="lbl region-lbl">THE BRIMSTONE SHELF</text>')
    out.append(f'<text x="{128 * S}" y="{30.5 * S}" class="lbl region-lbl">THE CROWN</text>')
    for code, x, y in m['fonts']:
        out.append(f'<g class="font"><path d="M{x * S},{y * S - 10} L{x * S + 9},{y * S + 6} L{x * S - 9},{y * S + 6} z"/>'
                   f'<text x="{x * S}" y="{y * S + 4}">{code[1:]}</text><title>Well or fountain {code}</title></g>')
    for i, (name, x, y, _) in enumerate(m['pois'], 1):
        out.append(f'<g class="poi" data-poi="m2-{i}"><circle cx="{x * S}" cy="{y * S}" r="9"/>'
                   f'<text x="{x * S}" y="{y * S + 4}">{i}</text><title>{esc(name)}</title></g>')
    for code, name, size, x, y, _ in m['dungeons']:
        big = size == 'L'
        wdt = 44 if big else 30
        out.append(f'<g class="dng{" big" if big else ""}"><rect x="{x * S - wdt / 2}" y="{y * S - 9}" width="{wdt}" '
                   f'height="18" rx="3"/><text x="{x * S}" y="{y * S + 4}">{code}{" L" if big else ""}</text>'
                   f'<title>{esc(name)}</title></g>')
    out.append('</svg>')
    return '\n'.join(out)


EXTRA_CSS = '''
.map .region.brim { fill: #3a3121; } .map .region.crown { fill: #241012; }
.map .ruins { fill: #9fb4c4; fill-opacity: .14; stroke: #7ec3ee; stroke-width: 1.5; stroke-dasharray: 6 4; }
.map .ruins-lbl { fill: #7ec3ee; font: 400 14px var(--display); letter-spacing: .08em; }
.map .edge.scarp { fill: #0a0708; stroke: var(--brim); stroke-width: 1; }
.map .pass { fill: var(--lava); stroke: #0c0809; stroke-width: 2; }
.look { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 16px; }
.look div { border-top: 3px solid var(--rule); padding-top: 10px; display: grid; gap: 6px; align-content: start; }
.look div.brim { border-color: var(--brim); } .look div.ruins { border-color: var(--blue); }
.look div.crown { border-color: var(--lava); }
.look b { font-family: var(--display); font-weight: 400; font-size: 22px; } .look span { color: var(--muted); font-size: 15px; }
.stages { list-style: none; padding: 0; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }
.stages li { border: 1px solid var(--rule); border-radius: 4px; padding: 10px 12px; display: grid; gap: 4px; }
.stages b { color: var(--ink); } .stages span { color: var(--muted); font-size: 14.5px; }
@media (max-width: 860px) { .stages { grid-template-columns: minmax(0, 1fr); } }
'''


def page():
    m = MAP
    total = sum(r[5] for r in m['monsters'])
    groups = sum(r[4] for r in m['monsters'])
    dens = total / (113 * 113 / 100)
    rows, last = [], None
    for zone, area, fams, lv, g, n, ev in m['monsters']:
        head = f'<th scope="rowgroup" class="zone">{esc(zone)}</th>' if zone != last else '<td></td>'
        last = zone
        rows.append(f'<tr>{head}<td>{esc(area)}</td><td>{esc(fams)}</td><td class="num">{esc(lv)}</td>'
                    f'<td class="num">{g}</td><td class="num">{n}</td><td class="ev">{esc(ev)}</td></tr>')
    dng = ''.join(f'<li><b>{c}</b> {esc(n)} <span class="size{" big" if s == "L" else ""}">{s}</span><br>'
                  f'<span>{esc(t)}</span></li>' for c, n, s, x, y, t in m['dungeons'])
    poi = ''.join(f'<li data-poi="m2-{i}"><b>{i}</b><span><strong>{esc(n)}</strong> {esc(t)}</span></li>'
                  for i, (n, x, y, t) in enumerate(m['pois'], 1))
    look = ''.join(f'<div class="{cls}"><b>{esc(n)}</b><span>{esc(t)}</span></div>' for n, cls, t in LOOK)
    fonts = ''.join(f'<tr><td class="code">{esc(c)}</td><td><b>{esc(n)}</b><br><span class="muted">{esc(k)} · {esc(w)}</span></td>'
                    f'<td class="up">{esc(u)}</td><td class="down">{esc(d)}</td><td>{esc(l)}</td></tr>'
                    for c, n, k, w, u, d, l in FONTS)
    casks = ''.join(f'<tr><td>{esc(p)}</td><td class="num">{n}</td></tr>' for p, n in CASK_PLACES)
    ncask = sum(n for _, n in CASK_PLACES)
    dirs = ''.join(f'<li>{esc(d)}</li>' for d in DIRECTIVES)
    art = HERE / 'art'
    paints = ''
    if art.exists():
        imgs = sorted(art.glob('*.webp'))
        paints = ''.join(f'<figure class="paint"><img src="art/{p.name}" alt="{esc(p.stem)}" loading="lazy">'
                         f'<figcaption>{esc(p.stem.replace("_", " "))}</figcaption></figure>' for p in imgs)
    plans = ''
    plan_dir = HERE / 'plans'
    if plan_dir.exists():
        imgs = sorted(plan_dir.glob('d*.png'))
        plans = ''.join(f'<figure class="paint"><a href="plans/{p.name}"><img src="plans/{p.name}" alt="{esc(p.stem)} plan" '
                        f'loading="lazy" style="aspect-ratio:auto"></a><figcaption>{esc(p.stem.upper())} floor plan</figcaption>'
                        f'</figure>' for p in imgs)
    return f'''<title>Hesper Map 2 Plan</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fondamento&family=Alegreya+Sans:wght@400;500;600;700&display=swap">
<style>{CSS}{EXTRA_CSS}</style>
<main>
<header class="top">
  <span class="eyebrow">Hesper · map 2 design · for review before work starts · 2026-11-25</span>
  <h1>{esc(NAME)}</h1>
  <p class="lede">Hesper's second and last outdoor map: the Brimstone Shelf round the outside and the Crown caldera in the
    north-east, reached through Kreegfall's Brimstone Gap. Seven dungeons (D08–D14), the city of Hornholt to
    annihilate, the Third Ward and the finale. Same 160-cell grid as Kreegfall, built the same way.</p>
  <div class="decisions">
    <div><b>Its own look</b><span>The sulphur storm coast, one digested Ancient ruin with the Custodian's blue light,
      and the eclipse-black Crown (H-68).</span></div>
    <div><b>Corner to corner</b><span>Arrive in the south-west from the Gap; the Brood Throne waits in the far north-east
      (H-69).</span></div>
    <div><b>The sky changes</b><span>Storm, then eclipse when Ward III falls, then clear when the Queen dies (H-70).</span></div>
    <div><b>{total} monsters</b><span>{dens:.2f} per 100 square cells, plus Hornholt's muster and gate surges. Kreegfall
      has 2.63.</span></div>
  </div>
</header>

<section id="look">
  <div class="sechead"><span class="eyebrow">Look</span><h2>Three looks on one map</h2>
    <p class="lede">The concept gives every region its own key colour so a screenshot says where you are. Map 2 holds
      two regions and one Ancient zone between them.</p></div>
  <div class="look">{look}</div>
  <ol class="stages">
    <li><b>1 · The storm</b><span>Purple-black clouds and green-white lightning over the whole map; the black sun's
      corona glows over the Crown. Lightning strikes the scorched circles.</span></li>
    <li><b>2 · Ward III falls</b><span>The storm and lightning stop; the eclipse sky takes over; the shield falls and the
      passes open. The map turns from a storm coast into the Crown's black court.</span></li>
    <li><b>3 · The Queen dies</b><span>The cleansed sky over all of Hesper: the end of the planet.</span></li>
  </ol>
</section>

<section class="mapsec" id="map">
  <div class="sechead"><span class="eyebrow">Map 2 · {esc(m['stem'])} · working name</span><h2>Layout</h2>
    <p class="lede">The party walks out of the Gap's far mouth in the south-west, sees the Crown's red dome on the
      north-east horizon, and works across the Shelf: the terraces and the Hellforge to the north, the Ruins and the
      Storm Spire to the east. With Ward III down the passes open and the Crown is the endgame. {len(m['pois'])} points of
      interest, six wells and fountains, {len(m['casks'])} casks outdoors, {total} monsters in {groups} groups.</p></div>
  <div class="mapgrid">
    <figure class="mapfig">{svg_map(m)}
      <figcaption>Cells of 512 units on the 160-cell grid; dotted square walkable, hatched band the rim. The arrow runs
        from the arrival to the finale. Red: lava and the Burning Sea; dashed: roads; squares on roads: bridges; red
        squares on the caldera ring: the two passes the shield shuts; the dashed blue zone: the Ancient ruins; dots
        pods; small squares casks; yellow triangles Hornholt's brood spires; pink triangles wells (F1–F6).</figcaption>
    </figure>
    <div class="side"><h3>Dungeons</h3><ul class="dlist">{dng}</ul>
      <h3>Points of interest</h3><ol class="plist">{poi}</ol></div>
  </div>
  <div class="edges"><h3>Edges</h3>
    <div class="edgegrid">
      <div><b>West: the Glass Teeth</b><span>Black glass cliffs; the Gap's canyon cuts through them to Kreegfall.</span></div>
      <div><b>North: the Ashen Heights</b><span>Obsidian highlands; the Wyrm cliffs and the Hellwyrm Roost under them.</span></div>
      <div><b>East: the Burning Sea</b><span>Lava to the horizon; the Storm Spire stands in it at the end of the rib
        causeway.</span></div>
      <div><b>South: the Sulphur Scarp</b><span>Sulphur cliffs dropping to lava falls below the walkable square.</span></div>
    </div>
    <p class="callout"><b>Same rules as Kreegfall:</b> each barrier starts four cells inside the walkable square, the rim
      carries it to the horizon, and 30 minutes of Lava Walk opens no shortcut: the Burning Sea's outer reach stays
      impassable, and no lava field skips the shield's passes (H-59).</p>
  </div>
  <h3>Monsters by zone</h3>
  <div class="tablewrap"><table class="mon">
    <thead><tr><th>Zone</th><th>Area</th><th>Families</th><th class="num">Levels</th><th class="num">Groups</th>
      <th class="num">Monsters</th><th>Events on top</th></tr></thead>
    <tbody>{''.join(rows)}</tbody>
    <tfoot><tr><td></td><td>Total</td><td></td><td></td><td class="num">{groups}</td><td class="num">{total}</td>
      <td>Hornholt's 112 appear only when the shield falls</td></tr></tfoot></table></div>
  <h3>Directives</h3><ul class="dirs">{dirs}</ul>
</section>

<section id="fonts">
  <div class="sechead"><span class="eyebrow">Wells and casks</span><h2>New wells for the Shelf</h2>
    <p class="lede">Six new wells and fountains, each a stock event effect with a price, plus the Black Ichor Pool in
      every M and L dungeon. {ncask} ichor casks (+4 to one stat), the same colours as on Kreegfall.</p></div>
  <div class="tablewrap"><table class="fonts">
    <thead><tr><th></th><th>Well or fountain</th><th>Gives</th><th>Costs</th><th>Limit</th></tr></thead>
    <tbody>{fonts}</tbody></table></div>
  <div class="tablewrap"><table style="min-width:0"><tbody>{casks}</tbody>
    <tfoot><tr><td>Total</td><td class="num">{ncask}</td></tr></tfoot></table></div>
</section>

<section id="hazards">
  <div class="sechead"><span class="eyebrow">Hazards</span><h2>The storm coast</h2></div>
  <ul>
    <li><b>Lightning</b> replaces most meteors while the storm lasts: K10's meteor system with an air bolt from the
      clouds, the same warning ring, strikes on the scorched circles and near the party. Air resistance and the Storm
      Well help. Meteors return, rarer, once the storm ends.</li>
    <li><b>Fire geysers</b> burst on a timer across the geyser field; the path between them is the shortcut north.</li>
    <li><b>Siege turrets and great cannons</b> shell the roads until destroyed (the Directives count them).</li>
    <li><b>Gate surges</b> pour from the Demon Gate every few minutes until D11 is done.</li>
  </ul>
</section>

{f'<section id="art"><div class="sechead"><span class="eyebrow">Visual targets</span><h2>Paintings</h2></div><div class="paints">{paints}</div></section>' if paints else ''}

{f'<section id="plans"><div class="sechead"><span class="eyebrow">Dungeons</span><h2>Floor plans</h2><p class="lede">Each dungeon\'s full plan (rooms, fights, loot, boss step by step) is in maps/d08..d14/PLAN.md. Bosses: Forgemaster 130, Conductor 135, Cinder Matriarch 140, Gatekeeper 135, the court trio 130/135/140, Hierarch 145, the Hive Queen 160 (H-72). The Forgemaster is healed by his columns rather than shielded, the Hierarch\'s four conduits are a ship-wide hunt, and only the Queen keeps an in-room shield (H-74).</p></div><div class="paints">{plans}</div></section>' if plans else ''}
</main>
<script>{JS}</script>
'''


def main():
    (HERE / 'index.html').write_text(page())
    (HERE / 'layout.json').write_text(json.dumps({'grid': GRID, 'walk_cells': WALK, 'cell_units': 512, 'map': MAP,
                                                  'fonts': FONTS, 'cask_places': CASK_PLACES,
                                                  'directives': DIRECTIVES}, indent=1, default=list) + '\n')
    print('monsters', sum(r[5] for r in MAP['monsters']))


if __name__ == '__main__':
    main()
