"""The K8 landmark registry: one row per Map Studio structure (`kind: model`, `from: {glb}`).

Each row: the structure id, the GLB under out/, title, the map its door enters (None: no event; the door mesh is
`door`, the other meshes say the hint), `raise` (each model has a foundation skirt below its ground line:
raise = -skirt puts the ground line on the land), and the test-field placement.

Placement helpers:
- `glb_box(name)`: the GLB's bounds in map axes (x east, y north, z up).
- `at_for_door(row, door_cell, turn)`: the `at` (model middle, in cells) that puts the door's foot on `door_cell`
  after `turn` (degrees clockwise, as Studio turns).
- `at_for_origin(row, cell, turn)`: the same for the model's origin (0, 0).
"""
import json
import math
import os
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / 'out'
CELL = 512.0

# Ashgate's camp centre on the Kreegfall grid (design.py's camp area); the palisade arcs are modelled round it.
CAMP = (76.0, 94.0)
CAMP_A = 12.0 * 512      # Kreegfall gen.py CAMP_A, CAMP_B (cells), the west gate at angle 180
# Model points the map needs: the ring platform's top (the ring decoration is raised onto it) and the Hall's spire tip
# (Ward I's beam starts there), in model units.
MESA_TOP = 192.0
SPIRE = (0.0, 250.0, 5100.0)


# Lane ST: the landmarks with invisible walking ramps (lib/lm.py RAMP) and the texture their ramp faces name.
RAMP_TEXTURES = {'hall_of_sins.glb': 'hh_basblk', 'mesa_platform.glb': 'hh_obsflr'}


def row(id, glb, title, raise_, test, turn=0, into=None, hint=None, place='middle', door='door'):
    return dict(id=id, glb=glb, title=title, raise_=raise_, test=test, turn=turn, into=into, hint=hint, place=place,
                door=door)


def facing_turn(outward_deg):
    """The turn that points a model's door (modelled facing -Y) toward compass-free math angle outward_deg
    (counter-clockwise from east)."""
    return round(-(outward_deg + 90.0)) % 360


TEST_CAMP = (60.0, 92.0)

ROWS = [
    row('thing:hall_of_sins', 'hall_of_sins.glb', 'Enter the Hall of Sins', -256, (36, 34), into='hh_d05.blv',
        hint='The Hall of Sins'),
    row('thing:hall_beam', 'hall_beam.glb', 'The red beam', 0, (36, 34)),
    row('thing:gap_fort', 'gap_fort.glb', 'The Brimstone Gap fort', -192, (92, 26), door='gate'),
    row('thing:derelict', 'derelict.glb', 'Enter the Derelict', -160, (92, 50), into='hh_d03.blv',
        hint='The Derelict'),
    row('thing:mesa_platform', 'mesa_platform.glb', 'Gate Mesa', -192, (28, 64)),
    row('thing:ossuary_skull', 'ossuary_skull.glb', 'Enter the Ossuary of the Eaten', -192, (104, 74),
        into='hh_d07.blv', hint='The Leviathan skull'),
    row('thing:gullet_throat', 'gullet_throat.glb', 'Enter the Gullet', -192, (104, 100), into='hh_d06.blv',
        hint='The Gullet'),
    row('thing:spawning_mound', 'spawning_mound.glb', 'Enter the Spawning Pits', -192, (30, 108), into='hh_d04.blv',
        hint='The spawning mound'),
    row('thing:ashgate_gatehouse', 'ashgate_gatehouse.glb', 'Ashgate', -256, None, turn=facing_turn(180),
        place='camp_gate'),
    row('thing:kennel_hive', 'ashgate_kennel.glb', 'Enter the Kennels', 0, (TEST_CAMP[0] + 7, TEST_CAMP[1] + 4),
        turn=facing_turn(200), into='hh_d02.blv', hint='The kennel hive'),
    row('thing:crucible_mouth', 'ashgate_furnace.glb', 'Enter the Imp Crucible', -64,
        (TEST_CAMP[0] - 6, TEST_CAMP[1] - 4), turn=facing_turn(-90), into='hh_d01.blv', hint='The crucible'),
] + [row(f'thing:ashgate_wall_{i}', f'ashgate_wall_{i}.glb', 'The horn palisade', -256, None, place='camp_arc')
     for i in range(1, 5)] + [
    row(f'thing:lm_gap_fort_wall_{k}', f'gap_wall_{k}.glb', 'The Gap fort', -1400, None, place='gap_wall')
    for k in ('n', 's1', 's2', 's3', 's4')]


def glb_box(name, mesh=None):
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


def _middle(row):
    lo, hi = glb_box(row['glb'])
    return (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2


def _place(point_xy, cell, turn, middle):
    # Rotate (middle - point) clockwise by turn, then to cells (y south).
    dx, dy = middle[0] - point_xy[0], middle[1] - point_xy[1]
    a = -math.radians(turn)
    rx, ry = dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a)
    return cell[0] + rx / CELL, cell[1] - ry / CELL


def door_point(row):
    lo, hi = glb_box(row['glb'], row.get('door', 'door'))
    return (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2


def at_for_door(row, door_cell, turn):
    return _place(door_point(row), door_cell, turn, _middle(row))


def at_for_origin(row, cell, turn):
    return _place((0.0, 0.0), cell, turn, _middle(row))


def gap_place(row, gate_cell):
    """The Gap's curtain walls, modelled round the fort gate (turn 0)."""
    mx, my = _middle(row)
    return (gate_cell[0] + mx / CELL, gate_cell[1] - my / CELL), 0


def camp_place(row, camp_cell):
    """Palisade arcs (modelled round the camp centre, turn 0) and the gatehouse (at the west gate)."""
    if row['place'] == 'camp_arc':
        mx, my = _middle(row)
        return (camp_cell[0] + mx / CELL, camp_cell[1] - my / CELL), 0
    gate = (-CAMP_A, 0.0)
    cell = (camp_cell[0] + gate[0] / CELL, camp_cell[1] - gate[1] / CELL)
    return at_for_origin(row, cell, row['turn']), row['turn']


def structure(row, at, turn, budget=None, base=None):
    """The sketch.yml structure; `base`: the project folder, so the GLB path is written relative to it."""
    glb = OUT / row['glb']
    path = os.path.relpath(glb, base) if base else str(glb)
    s = {'id': row['id'], 'kind': 'model', 'from': {'glb': path},
         'at': [round(at[0], 3), round(at[1], 3)], 'turn': turn, 'title': row['title']}
    if budget:
        s['from']['face_budget'] = budget
    if row['raise_']:
        s['raise'] = row['raise_']
    if row['glb'] in RAMP_TEXTURES:
        s['textures'] = {'hh_stairramp': {'texture': RAMP_TEXTURES[row['glb']], 'invisible': True}}
    if row.get('into'):
        s['into'] = {'map': row['into']}
        s['click'] = ['door']
        s['hint'] = row['hint']
    return s


def test_structures(budget=None):
    out = []
    for r in ROWS:
        if not (OUT / r['glb']).exists():
            continue
        if r['place'] == 'gap_wall':
            continue
        if r['place'] in ('camp_arc', 'camp_gate'):
            at, turn = camp_place(r, TEST_CAMP)
        else:
            at, turn = r['test'], r['turn']
        out.append(structure(r, at, turn, budget))
    return out
