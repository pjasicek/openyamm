"""Hornholt (DECISIONS H-80), lane V-L's fork V-L/hornholt: the city plan and its kit pieces
(models/hornholt_kit.py, built by models/hornholt_build.py into out/hh_*.glb).

The plan (cells on the 160 grid, y south): a compact crescent round the crater's south half (crater (104, 46); V-O's
ring lane at r 10.5 round it), everything inside V-O's lava ring (d 21.7-23.7 round (102, 52)): every footprint
within d 20.3. The gatehouse stands in the south pass's notch outside the ring (102, 77.5); the processional avenue
crosses the ring by V-O's pass bridge (102, 74.7), runs north between two horn towers into the square (98-106 x
64.5-69.5; F6 best in its middle, (102, 67)), then off-centre west along the square's north-west corner and north on
x 96 over the avenue bridge (96, 62.5) to the crater lip at (96.5, 53.5). The view from the pass runs on north over
the open ground (x 100.5-105.5) to the crater and the ship (H-90): the treasury vault court stands west of that line
(court 97.4-101.3 x 56.9-65.1, turn 90), its iris gate (98, 61) facing west onto the avenue. The Blooding Ring (89.5, 66.5) stays open (r <= 2.5).
Lava gutters (V-O) under the three rib bridges: the avenue's (96, 62.5) running E-W, the ring lane's (94.5, 49.75) and
(112.25, 52.25) (radial, under decks on V-O's ring-lane segments). West flank: the long hall, the dome hall, a shrine and a watch tower; east
flank: the apse hall, the kennels, the twin hall, a shrine; the Demon Gate's approach (80-93 x 36-46.5) and the
Descent's (111-125 x 38-48.5) stay clear. Plan sheet: output/hesper_hive/VL/hornholt_plan.png.

Each intact hall/spire has a razed twin row (`..._razed`) at the same cell and turn: V-O/V-W show the intact one until
the raze, then hide it and show the twin (face bits). Towers, the gatehouse, the vault walls and the bridges stay;
the vault's iris gate (`thing:lm_hh_vault_iris`) is hidden when the treasury opens.

VL_HORN_STATE=intact|razed (env) limits ROWS to one state for the private test field; unset, both are listed (V-O).
"""
import os

from registry import row, shot

# (id suffix, kit piece, cell, turn, title); turn: 0 door south, 90 west, 180 north, 270 east.
def _front(centre, turn, cells=2.0):
    """A spire is placed by its centre (the layout's cell); its origin is the niche front `cells` out."""
    dx, dy = {0: (0, 1), 90: (-1, 0), 180: (0, -1), 270: (1, 0)}[turn % 360]
    return (centre[0] + dx * cells, centre[1] + dy * cells)


PLAN = [
    # Brood spires (centres near the layout's cells, pulled inside V-O's lava ring, d <= 20.5 round (102, 52));
    # the niche (the brood heart's place) faces a lane.
    ('spire_1', 'spire_a', _front((88, 62), 90, 1.5), 90, 'A brood spire'),
    ('spire_2', 'spire_a', _front((94.5, 68.5), 90, 1.5), 90, 'A brood spire'),
    ('spire_3', 'spire_b', _front((108.5, 68), 270, 1.5), 270, 'A brood spire'),
    ('spire_4', 'spire_b', _front((115.5, 62.5), 270, 1.5), 270, 'A brood spire'),
    ('spire_5', 'spire_a', _front((112, 58), 180, 1.5), 180, 'A brood spire'),
    ('spire_6', 'spire_b', _front((92, 58), 180, 1.5), 180, 'A brood spire'),
    # Rib-dome halls (style A).
    ('hall_long', 'hall_long', (86, 53), 270, 'A sealed hall of Hornholt'),
    ('hall_apse', 'hall_apse', (119, 51), 180, 'A sealed hall of Hornholt'),
    ('hall_dome', 'hall_dome', (87, 57.5), 270, 'A sealed dome of Hornholt'),
    ('hall_twin', 'hall_twin', (110, 62), 270, 'A sealed hall of Hornholt'),
    ('shrine_w', 'shrine', (88.5, 48.5), 180, 'A sealed brood shrine'),
    ('shrine_e', 'shrine', (111, 66.5), 90, 'A sealed brood shrine'),
    # Horn and chitin towers (style B).
    ('tower_watch_w', 'tower_watch', (91.5, 50), 180, 'A Kreegan watch tower'),
    ('tower_watch_e', 'tower_watch', (91.5, 54.5), 270, 'A Kreegan watch tower'),
    ('tower_horn_w', 'tower_horn', (99.8, 70), 270, 'A horn tower'),
    ('tower_horn_e', 'tower_horn', (104.2, 70), 90, 'A horn tower'),
    ('kennels', 'tower_kennel', (115.5, 57.5), 90, 'The kennels of Hornholt'),
    # The gate (in the south pass's notch outside the ring), the treasury and the bridges (on V-O's gutters).
    ('gatehouse', 'gatehouse', (102, 77.5), 0, 'The south gate of Hornholt'),
    ('vault', 'vault', (98, 61), 90, 'The treasury of Hornholt'),
    ('vault_iris', 'vault_iris', (98, 61), 90, 'The treasury is sealed by a great iris.'),
    ('bridge_avenue', 'bridge', (96, 62.5), 0, 'A rib bridge'),
    ('bridge_ring_w', 'bridge', (94.5, 49.75), 338, 'A rib bridge'),
    ('bridge_ring_e', 'bridge', (112.25, 52.25), 211, 'A rib bridge'),
]
RAZED = {'spire_a', 'spire_b', 'hall_long', 'hall_dome', 'hall_twin', 'hall_apse', 'shrine'}
SKIRT = 256

# V-O's parametric barracks (Studio, Hornholt's textures; H-80 d: a roofless, lower, blackened twin at the raze).
# (id, centre cell, size in cells (along the door wall, depth), turn of its door side).
BARRACKS = [
    ('thing:hh_barracks_1', (85.5, 48), (3, 2), 180),
    ('thing:hh_barracks_2', (93.5, 66), (3, 2), 0),
    ('thing:hh_barracks_3', (91.25, 62.5), (2, 3), 90),   # V-L2: 0.25 east, off spire 1's lava face (back to back)
]


def _rows():
    state = os.environ.get('VL_HORN_STATE', '')
    out = []
    for suffix, piece, cell, turn, title in PLAN:
        if state != 'razed' or piece not in RAZED:
            out.append(row(f'thing:lm_hh_{suffix}', f'hh_{piece}.glb', title, cell, turn=turn, skirt=SKIRT,
                           notes=f'Hornholt kit piece {piece}.'))
        if piece in RAZED and state != 'intact':
            out.append(row(f'thing:lm_hh_{suffix}_razed', f'hh_{piece}_razed.glb', title.replace('sealed', 'burnt'),
                           cell, turn=turn, skirt=SKIRT, notes='Razed twin: shown after the raze.'))
    if state == 'razed':
        out = [r for r in out if r['id'] != 'thing:lm_hh_vault_iris']
    return out


ROWS = _rows()

_L09 = 'l09_crown_from_pass.webp'
SHOTS = [
    shot('l09_crown_from_pass', _L09, (102, 75), (104, 50), eye=220, look_h=900,
         notes='Hornholt from inside the south gate: tall faceted chitin brood spires with fire-lit slits and '
               'crescent horn crowns, barrel halls under rows of great bone hoops, round chitin domes with bone '
               'ribs and jaw-door porches, horn towers, the walled treasury court with its iris gate, glossy black '
               'resin paving with lava gutters; the city stays at the level of the pass.'),
    shot('hh_square', _L09, (100.5, 74), (95, 69), eye=200, look_h=900,
         notes='The square of Hornholt: a brood spire with a glowing flesh niche at its foot, domed halls with '
               'jaw-door porches under bone hoops around the square, resin paving.'),
    shot('hh_vault_gate', _L09, (95, 64.5), (99.5, 60), eye=200, look_h=400,
         notes='The treasury court: a long chitin wall with horn posts and a round iris gate between two tusks, a '
               'domed strongroom behind the wall.'),
    shot('hh_gatehouse', _L09, (102, 82), (102, 77), eye=200, look_h=1200,
         notes='The south gate of Hornholt seen from the pass: a curtain wall of chitin plates with triangular '
               'merlons, a toothed pointed arch, two faceted towers with horn crowns and glowing slits, two great '
               'tusks over the arch.'),
]

# Close-ups of the doors, the iris, a niche, a bridge deck and the gate's reveal (judged by eye, MAP2_PLAN.md tiling).
CLOSE = [
    shot('close_hall_long_door', _L09, (89.5, 53), (86, 53), eye=200, look_h=450),
    shot('close_hall_dome_door', _L09, (90, 57.5), (87, 57.5), eye=200, look_h=450),
    shot('close_kennel_door', _L09, (114.0, 57.6), (115.5, 57.5), eye=200, look_h=450),
    shot('close_vault_iris', _L09, (95.2, 61), (98, 61), eye=200, look_h=300),
    shot('close_spire_niche', _L09, (83.6, 62), (86.5, 62), eye=200, look_h=500),
    shot('close_bridge_avenue', _L09, (96, 66.2), (96, 62.5), eye=160, look_h=0),
    shot('close_gate_reveal', _L09, (102, 79.6), (102, 77.5), eye=200, look_h=600),
]
