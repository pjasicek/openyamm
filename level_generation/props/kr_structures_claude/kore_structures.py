"""Lane P's structure registry (route S): one row per Map Studio structure model (`kind: model`, `from: {glb}`),
with the placement helpers a map's hook (`kore/maps/<key>/landmarks_p.py`) uses to swap lane O's or lane D's
stand-in shells (`thing:lm_<name>`) for these GLBs. Copied in spirit from Hesper's hh_landmarks_claude/landmarks.py.

Every GLB is in out/ (never installed; Studio reads it beside the project): map units, X east, Y north, Z up,
exported with Blender's +Y up; its face or door modelled facing -Y; a skirt below the ground line (`raise` =
-skirt puts the ground line on the land). Materials are lane T's texture names; until T delivers a name, the row's
`textures` map (TEXTURE_STANDINS) sends it to a texture the root has.

Rows: id, GLB, title, raise, footprint (x by y, map units, the skirt and bends included), and where it goes.
"""
import json
import math
import os
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / 'out'
CELL = 512.0

# Lane P's requests of lane T (wave 0), and the texture each stands on while the package lacks it: `structure()`
# maps a missing name to its stand-in through the structure's `textures` map, so Studio builds today and picks up
# lane T's picture by its own name the day it lands (no edit here). The package is looked up in KORE_ASSETS
# (default output/kore/root; assets_dev once lane E's mount switch lands).
TEXTURE_STANDINS = {
    'kr_hullpn': 'kr_rahull', 'kr_hullms': 'kr_ramoss', 'kr_hulltr': 'kr_ratrim', 'kr_hullrb': 'kr_rawall',
    'kr_hedgewl': 'kr_hwmoss', 'kr_hedgetp': 'kr_hwmoss', 'kr_hedgebr': 'kr_hwbark',
    'kr_skypn': 'kr_raplate', 'kr_skybrk': 'kr_swcomb',
    # Wave 2 (stint 4): the First Tree's bark and crown leaves.
    'kr_ftbark': 'kr_hwbark', 'kr_ftleaf': 'kr_hedgetp',
    # the comb spires' bone-white comb plates with honey-gold seams; the Season Lock's double gate; the inner gate
    'kr_cbspir': 'kr_cbcell', 'kr_lockgt': 'kr_ghgate', 'kr_ragate': 'kr_rahatch',
}
REQUESTED_TEXTURES = list(TEXTURE_STANDINS)
ASSETS = Path(os.environ.get('KORE_ASSETS', '/home/pjasicek/github/OpenYAMM/output/kore/root'))


def has_texture(name):
    """Whether the game (and Studio) find a face texture of the package. Found 2026-12-05: once a world has a
    textures_x4 folder, the x2 PNGs beside it are not looked at (only kr_rawall, cooked into x4, was found; lane T's
    x2 placeholders were 'no texture'), so the x4 folder decides when it exists."""
    folder = ASSETS / 'worlds' / 'kore'
    if (folder / 'textures_x4').is_dir():
        return (folder / 'textures_x4' / f'{name}.oytex').exists() or (folder / 'textures_x4' / f'{name}.png').exists()
    return any((folder / sub / f'{name}.png').exists() for sub in ('textures_x2', 'textures'))


LAST_RESORT = 'kr_rawall'   # the one texture found on 2026-12-05


def texture_standins():
    """{requested name: stand-in} for every requested name the package does not hold yet (the stand-in itself if
    the game finds it, else LAST_RESORT)."""
    out = {}
    for k, v in TEXTURE_STANDINS.items():
        if not has_texture(k):
            out[k] = v if has_texture(v) else LAST_RESORT
    return out


# Collision-only faces (no picture): the balustrade's plane between its balusters (material kr_railblk).


def row(id, glb, title, raise_, footprint, use, hint=None, door=None, breakable=None, slots=None, glass=None,
        crown=None, caps=None, glass_raise=None):
    """`door`: the mesh that runs the click (the hook writes `click: [door]` when the shell has `effects`).
    `slots`: (x, y, side) in the model's frame (y north) where the hook adds a kr_glasshouse_pane each, its glass
    facing east (side 1) or west (side -1). `raise_='land'`: the model's z 0 is the land under its middle (its
    lowest point lies under it: roots down a hill), so the raise is the GLB's lowest z. `crown`: a second GLB the
    hook places as `<id>_crown`, ethereal, with the same origin (the First Tree's crown)."""
    return dict(id=id, glb=glb, title=title, raise_=raise_, footprint=footprint, use=use, hint=hint, door=door,
                breakable=breakable, slots=slots, glass=glass, crown=crown, caps=caps, glass_raise=glass_raise)


GLASS_RAISE = 256    # a glasshouse's glazing starts on the dado (256): its lowest point over the land


# The small glasshouse's nine open bays (models/wave1_structures.py SMALL_OPEN): east bays 0-5, west bays 1, 3, 5,
# counted from the south gable, each 512 long; the pane's foot 20 over the dado (256).
# The pane sits 3 inside the wall plane (x 765): its faces then lie in no plane of the house's ribs or purlins.
SMALL_SLOTS = [(765.0, -1536.0 + 256.0 + 512.0 * b, 1) for b in range(6)] + \
              [(-765.0, -1536.0 + 256.0 + 512.0 * b, -1) for b in (1, 3, 5)]
PANE_RAISE = 276


ROWS = [
    row('thing:lm_hull_wall', 'kr_hull_wall.glb', 'The hull wall', -512, (3072, 480),
        'A module six cells long (3,072) and 4,096 tall over its foot; its face on the wall line (cells 27.5 and '
        '152.5 of a deck), the body 384 behind it, the plinth 64 and the cornice 96 in front. Modules end to end '
        'along a wall line; the panels run on from one to the next.'),
    row('thing:lm_hull_wall_end_l', 'kr_hull_wall_end_l.glb', 'The hull wall', -512, (0, 480),
        'The end cap of a run of modules where nothing closes it (a deck\'s corners need none): the profile at '
        'the run\'s end, facing out along the wall (_l the module\'s -x end, _r its +x end). The hook places them.'),
    row('thing:lm_hull_wall_end_r', 'kr_hull_wall_end_r.glb', 'The hull wall', -512, (0, 480), 'See _l.'),
    row('thing:lm_hull_wall_rib', 'kr_hull_wall_rib.glb', 'The hull wall', -512, (384, 1100),
        'A rib set against the wall face every eight cells, 4,096 tall and bending forward over the cornice (top '
        'at about 4,300, reaching about 560 in front of the face).'),
    row('thing:lm_terrace_rail', 'kr_terrace_rail.glb', 'The Arrival Terrace', -64, (1536, 128),
        'A balustrade module 1,536 long and about 100 tall along the terrace shelf\'s edge (waist height, as '
        'first_v1 paints it), an invisible plane over it to 256 (the party steps 128). Symmetric about its line.'),
    row('thing:lm_hedge_wall', 'kr_hedge_wall.glb', 'A hedge', -32, (512, 256),
        'A hedge panel 512 long, 256 thick, 384 tall, its crest ragged by the leaf picture\'s alpha. Symmetric.'),
    row('thing:lm_hedge_wall_thin', 'kr_hedge_wall_thin.glb', 'A thin hedge', -32, (512, 192),
        'The breakable thin hedge (120 hit points; a structure of its own), brown and sparse, 192 thick.',
        breakable=120),
    row('thing:lm_fall_panel', 'kr_fall_panel.glb', 'The broken sky', 0, (6144, 6144),
        'The broken sky panel over the Fall, 6,144 square with a hole about 3,000 across; seen from below only. '
        'Its middle over the frost circle\'s middle; its underside 7,168 over the ground (raise: panel_raise(), '
        'the shards hang about 600 under it); kr_snow_column (a decoration) stands under it at the same middle.'),
    # --- Wave 1 (models/wave1_structures.py, stint 3).
    row('thing:lm_halt', 'kr_halt.glb', 'A monorail halt', -64, (1536, 1024),
        'outdoor.yml monorail: a flagstone platform 1,536 by 1,024, 128 over the land, three steps down its front '
        '(the -y side, toward the turn\'s south), a curved white canopy 1,344 long on leaning legs, 832 over the '
        'platform (opaque: shade from the Regard). The signal lamp and the handcar are decorations on it.'),
    row('thing:lm_glasshouse_s', 'kr_glasshouse_s.glb', 'A glasshouse', -64, (1536, 3072),
        'Nursery Rows: a small glasshouse 1,536 across and 3,072 long (the long axis along the model\'s y), 1,536 '
        'tall, its door gable toward the turn\'s south; nine breakable panes (kr_glasshouse_pane, ids <id>_pane1 '
        'to _pane9) added by the hook in its open bays. A shell id or `variant` with `fog` gives fogged glass '
        '(F-1\'s tell).', slots=SMALL_SLOTS, glass='kr_glasshouse_s_glass.glb'),
    row('thing:lm_glasshouse_l', 'kr_glasshouse_l.glb', 'The Glasshouse', -64, (3072, 6144),
        "D04's glasshouse: 3,072 across, 6,144 long, 2,560 tall, the gable with D04's gate (mesh `door`, 768 by 640 "
        "under a glazed fanlight, in a portal 96 deep) toward the turn's south; the gate's foot is the origin's "
        "y minus 3,168.", door='door', glass='kr_glasshouse_l_glass.glb'),
    row('thing:lm_glasshouse_pane', 'kr_glasshouse_pane.glb', 'A glasshouse pane', PANE_RAISE, (472, 24),
        'one breakable pane (30 hit points), 472 by 472 by 24, in a small glasshouse\'s bay (the hook places '
        'nine a house); a shell of its own also works (its foot 276 over the land)', breakable=30),
    row('thing:lm_ice_block', 'kr_ice_block.glb', 'An ice block', -32, (640, 640),
        "the ice round the Fall's canister (150 hit points): eight-sided, 640 across, 512 tall", breakable=150),
    row('thing:lm_lift_door_frame', 'kr_lift_door_frame.glb', 'The lift door', -64, (1536, 448),
        "the Arrival Terrace's lift house: 1,536 wide, 1,408 tall, 448 deep; its back (y +224) in the hull wall's "
        "face, so place the origin 216 in front of the face; the hatch 768 by 640 (mesh `door`) in a portal 96 "
        "proud of its front", door='door'),
    # --- Wave 2 (stint 4).
    row('thing:lm_first_tree', 'kr_first_tree_trunk.glb', 'The First Tree', 'land', (5900, 5900),
        "the First Tree (models/first_tree.py): origin at the trunk's middle on the hilltop (Firstleaf (90, 71.5)), "
        "the trunk 2,048 across at its foot and 4,240 tall, eight roots down the hill, Heartwood's door (mesh "
        "`door`, a pointed leaf 640 wide and 1,428 tall in a pale frame) on the south face, the leaf 728 and the "
        "frame's front 980 south of the origin (cells 72.9 and 73.4 on Firstleaf); the hook also places the crown (kr_first_tree_crown.glb, 9,216 across, "
        "about 3,700 to 6,400 over the hilltop) as `<id>_crown`, ethereal", door='door',
        crown='kr_first_tree_crown.glb'),
    row('thing:lm_apiary_spire', 'kr_apiary_spire.glb', 'A comb spire', -64, (1360, 1360),
        "a comb spire (models/wave2_structures.py) 3,584 tall, 1,280 across its drum, origin at its middle; two "
        "breakable wax caps (kr_wax_cap) the hook adds as `<id>_cap1`, `_cap2` on its south-east and south-west drum "
        "facets, their middle 360 up", caps=[(-60.0, 640.0), (-120.0, 640.0)]),
    row('thing:lm_apiary_spire_door', 'kr_apiary_spire_door.glb', 'The Apiary', -64, (1680, 2000),
        "the comb spire with D05's door: 1,600 across its drum, the door (mesh `door`, 448 x 896) in a propolis "
        "portal on its south facet, the door's face 820 south of the origin; two wax caps as the plain spire's",
        door='door', caps=[(-60.0, 800.0), (-120.0, 800.0)]),
    row('thing:lm_wax_cap', 'kr_wax_cap.glb', 'A wax cap', 200, (320, 64),
        "one breakable capped comb cell (80 hit points), a hexagonal plug 320 across, 48 proud of a spire's drum "
        "facet, its bottom 200 over the land (the hook places them)", breakable=80),
    row('thing:lm_aqueduct', 'kr_aqueduct.glb', "The aqueduct", -384, (10240, 1312),
        "the arcade along the north wall's foot, 1,280 deep, walk at 1,152 with a parapet; origin at the fall's foot "
        "on the wall's face line (x -4,096 to -1,024 and 1,024 to 6,144 along the wall: the gap over the fall); the "
        "hook places it, `_pier` and `_fallen` (hidden) with the aqueduct's hull module"),
    row('thing:lm_aqueduct_pier', 'kr_aqueduct_pier.glb', 'A cracked aqueduct pier', -384, (1024, 1440),
        "the arcade's bay from 2,048 to 3,072 east of the fall with its cracked, leaning pier (400 hit points): "
        "Firstleaf cells 72.5 to 74.5", breakable=400),
    row('thing:lm_aqueduct_fallen', 'kr_aqueduct_fallen.glb', 'The fallen arch', -384, (1460, 3000),
        "the pier bay's arch fallen: a slab from the land 3,584 in front of the wall up to the walk's level across "
        "the gap (the ramp onto the walk); hidden until the pier breaks"),
    row('thing:lm_hull_wall_aqueduct', 'kr_hull_wall_aqueduct.glb', 'The hull wall', -512, (3072, 480),
        "the hull module with the aqueduct's mouth at its middle (1,280 x 1,024, sill 1,472 over its foot); placed "
        "for a north module with `variant: aqueduct` whose middle is the fall's cell"),
    row('thing:lm_lock_wall', 'kr_lock_wall.glb', 'The Season Lock wall', -512, (3072, 900),
        "a Season Lock wall module, six cells (3,072) long and 3,072 tall, its body 768 behind the face; _c1 to _c5 "
        "and _c5h (5.5 cells) close a run"),
    row('thing:lm_lock_gate', 'kr_lock_gate.glb', 'The Season Lock', -512, (3072, 1728),
        "the Season Lock's gate house, six cells (3,072) along the wall, its middle the gate's: the opening 2,048 "
        "wide and 2,048 tall with the inner gate 1,024 behind the front, rounded towers to 3,584, the river's culvert "
        "in its +x cell; the leaves are `<id>_door` (kr_lock_gate_door), a structure of their own an event hides"),
    row('thing:lm_lock_gate_door', 'kr_lock_gate_door.glb', 'The Season Lock', 0, (2048, 8),
        "the Season Lock's two gate leaves (2,048 x 2,048), 96 behind the gate house's front"),
    row('thing:lm_aviary_dome', 'kr_aviary_dome.glb', 'The Aviary', -64, (5184, 5400),
        "the Aviary's dome 5,120 across and 3,840 tall (a lantern to 3,960), origin at its middle, sealed (K-5): its "
        "door (mesh `door`, kr_ghgate 704 x 1,184) toward the turn's south, the door's face 2,700 from the origin; "
        "the glazing (kr_aviary_dome_glass) the hook places as `<id>_glass`, translucent", door='door',
        glass='kr_aviary_dome_glass.glb', glass_raise='land'),
]

PANEL_UNDERSIDE = 7168   # the panel's underside over the land under its middle


def panel_raise():
    """Studio puts a model's lowest point (the shards' tips) on the land: raise so the underside is at 7,168."""
    return int(PANEL_UNDERSIDE + glb_box('kr_fall_panel.glb')[0][2])


def by_id(sid):
    return next(r for r in ROWS if r['id'] == sid)


def glb_box(name, mesh=None):
    """The GLB's bounds in map axes (x east, y north, z up)."""
    data = (OUT / name).read_bytes()
    n = struct.unpack('<I', data[12:16])[0]
    doc = json.loads(data[20:20 + n])
    lo, hi = [1e18] * 3, [-1e18] * 3
    for node in doc['nodes']:
        if 'mesh' not in node:
            continue
        m = doc['meshes'][node['mesh']]
        if mesh is not None and m.get('name') != mesh and node.get('name') != mesh:
            continue
        for prim in m['primitives']:
            acc = doc['accessors'][prim['attributes']['POSITION']]
            for i in range(3):
                lo[i] = min(lo[i], acc['min'][i])
                hi[i] = max(hi[i], acc['max'][i])
    # glTF +Y up, -Z forward from Blender: map x = x, map y = -z, map z = y.
    return (lo[0], -hi[2], lo[1]), (hi[0], -lo[2], hi[1])


def glb_materials(name):
    data = (OUT / name).read_bytes()
    n = struct.unpack('<I', data[12:16])[0]
    doc = json.loads(data[20:20 + n])
    return {m.get('name', '').split('.')[0] for m in doc.get('materials', [])}


def _middle(r):
    lo, hi = glb_box(r['glb'])
    return (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2


def at_for_origin(r, cell, turn):
    """The `at` (model middle, in cells, y south) that puts the model's origin (0, 0) on `cell` after `turn`
    (degrees clockwise, as Studio turns)."""
    mx, my = _middle(r)
    a = -math.radians(turn)
    rx, ry = mx * math.cos(a) - my * math.sin(a), mx * math.sin(a) + my * math.cos(a)
    return cell[0] + rx / CELL, cell[1] - ry / CELL


def facing_turn(face_toward):
    """The turn that points a model's face (modelled toward -Y, map south) toward 's', 'w', 'n' or 'e'."""
    return {'s': 0, 'w': 90, 'n': 180, 'e': 270}[face_toward]


def norm_turn(turn):
    """Studio's turn runs -180 to 180."""
    t = int(round(turn)) % 360
    return t - 360 if t > 180 else t


def structure(r, at, turn, base=None, sid=None, title=None, extra=None):
    """The sketch.yml structure. `base`: the project folder, so the GLB path is written relative to it."""
    glb = OUT / r['glb']
    path = os.path.relpath(glb, base) if base else str(glb)
    s = {'id': sid or r['id'], 'kind': 'model', 'from': {'glb': path},
         'at': [round(at[0], 3), round(at[1], 3)], 'turn': norm_turn(turn), 'title': title or r['title']}
    if r['raise_'] == 'land':
        s['raise'] = int(round(glb_box(r['glb'])[0][2]))
    elif r['raise_']:
        s['raise'] = r['raise_']
    used = glb_materials(r['glb'])
    textures = {k: v for k, v in texture_standins().items() if k in used}
    if 'kr_pivot' in used:   # the placing face (models/hull_wall.py pivot()): neither drawn nor met
        tex = 'kr_hulltr' if has_texture('kr_hulltr') else texture_standins().get('kr_hulltr', LAST_RESORT)
        textures['kr_pivot'] = {'texture': tex, 'invisible': True, 'untouchable': True}
    if 'kr_railblk' in used:
        tex = 'kr_hulltr' if has_texture('kr_hulltr') else texture_standins().get('kr_hulltr', LAST_RESORT)
        textures['kr_railblk'] = {'texture': tex, 'invisible': True}
    if textures:
        s['textures'] = textures
    if r.get('hint'):
        s['hint'] = r['hint']
    if extra:
        s.update(extra)
    return s


def along(r, a, b, face_toward, length):
    """Modules of `length` (map units) end to end along the line from cell a to cell b, faces toward
    face_toward; yields (at, turn) per module, the last one cut short where the line is not a whole number
    (Studio has no cut: the last module overlaps the one before it instead)."""
    ax, ay = a
    bx, by = b
    total = math.hypot(bx - ax, by - ay) * CELL
    n = max(1, int(math.ceil(total / length - 1e-6)))
    turn = facing_turn(face_toward)
    for i in range(n):
        t = min((i + 0.5) * length, total - length / 2) / total if total > length else 0.5
        cx, cy = ax + (bx - ax) * t, ay + (by - ay) * t
        yield at_for_origin(r, (cx, cy), turn), turn
