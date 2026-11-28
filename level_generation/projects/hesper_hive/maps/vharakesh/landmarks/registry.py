"""Lane V-L's landmark registry for Vharakesh (hh_vharakesh.odm, the 160-cell v2 grid; cells (x, y), y south).

Rows live in one file per group, each owned by one agent so nobody edits another's rows:
`rows_shelf.py` (the Brimstone Shelf), `rows_crown.py` (rim, passes, dome, D11-D14 mouths), `rows_hornholt.py`
(H-80's city kit). Each defines ROWS (row(...) below) and SHOTS (the paintings' cameras).

Model convention (every GLB): map units, x east, y north, z up; origin (0, 0, 0) = the anchor (the door's foot, middle,
for a dungeon mouth), z = 0 the ground line, a foundation skirt below it; the door modelled facing -y (south).
`turn` (degrees clockwise from above, as Studio turns) points it on the map; `cell` is where the origin lands.
The structure's `at` (the model's middle) is computed from the GLB's bounds, so a model may grow without moving its
door. `raise` = the GLB's lowest z (computed) puts z = 0 on the land at the model's middle.
"""
import importlib
import json
import math
import os
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = HERE / 'out'
CELL = 512.0
SIDE = 160
GROUPS = ('shelf', 'crown', 'hornholt')


def row(id, glb, title, cell, turn=0, skirt=0, into=None, hint=None, door='door', group=None, notes='',
        replaces=(), extra=None):
    """id: the structure id V-O's shell uses (`thing:lm_<name>`); `replaces`: more V-O shell ids it stands for."""
    return dict(id=id, glb=glb, title=title, cell=tuple(cell), turn=turn, skirt=skirt, into=into, hint=hint,
                door=door, group=group, notes=notes, replaces=tuple(replaces), extra=extra or {})


def shot(name, painting, cam, look, eye=200, notes='', look_h=300):
    return dict(name=name, painting=painting, cam=tuple(cam), look=tuple(look), eye=eye, notes=notes, look_h=look_h)


def rows(groups=GROUPS):
    out = []
    for g in groups:
        try:
            mod = importlib.import_module(f'rows_{g}')
        except ModuleNotFoundError:
            continue
        importlib.reload(mod)
        for r in mod.ROWS:
            r = dict(r)
            r['group'] = g
            out.append(r)
    return out


def shots(groups=GROUPS, close=False):
    """The paintings' cameras (SHOTS); with close=True also the close-ups (CLOSE: doors, special pieces, joins)."""
    out = []
    for g in groups:
        try:
            mod = importlib.import_module(f'rows_{g}')
        except ModuleNotFoundError:
            continue
        for s in getattr(mod, 'SHOTS', []) + (getattr(mod, 'CLOSE', []) if close else []):
            s = dict(s)
            s['group'] = g
            out.append(s)
    return out


def door_meshes(r):
    return list(r['door']) if isinstance(r['door'], (list, tuple)) else [r['door']]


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


def to_cells(cell, turn, dx, dy):
    """A model-space offset (map units, before the turn) to a cell, after turning clockwise by `turn`."""
    a = -math.radians(turn)
    rx, ry = dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a)
    return cell[0] + rx / CELL, cell[1] - ry / CELL


def at_of(r):
    lo, hi = glb_box(r['glb'])
    return to_cells(r['cell'], r['turn'], (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2)


def footprint(r, margin=0.0):
    """The model's ground outline (its xy bounds turned) as four cell corners, plus `margin` cells."""
    lo, hi = glb_box(r['glb'])
    m = margin * CELL
    corners = [(lo[0] - m, lo[1] - m), (hi[0] + m, lo[1] - m), (hi[0] + m, hi[1] + m), (lo[0] - m, hi[1] + m)]
    return [tuple(round(c, 2) for c in to_cells(r['cell'], r['turn'], x, y)) for x, y in corners]


def studio_turn(t):
    t = t % 360
    return t - 360 if t > 180 else t


def structure(r, base=None, budget=None):
    glb = OUT / r['glb']
    path = os.path.relpath(glb, base) if base else str(glb)
    at = at_of(r)
    s = {'id': r['id'], 'kind': 'model', 'from': {'glb': path}, 'at': [round(at[0], 3), round(at[1], 3)],
         'turn': studio_turn(r['turn']), 'title': r['title']}
    if budget:
        s['from']['face_budget'] = budget
    # Studio sets the model's lowest point on the land: raise by that depth so z = 0 (the ground line) lands there,
    # whatever hangs below it (skirts, a fall into a gorge). The row's `skirt` is only a note now.
    lo, _ = glb_box(r['glb'])
    if abs(lo[2]) > 0.5:   # below (skirts, falls) or above (a part floating over its ground line)
        s['raise'] = round(lo[2])
    if r.get('into'):
        s['into'] = {'map': r['into']}
        s['click'] = list(r['door']) if isinstance(r['door'], (list, tuple)) else [r['door']]
        s['hint'] = r['hint']
    s.update(r.get('extra') or {})
    s['notes'] = f"V-L landmark ({r['glb']}, maps/vharakesh/landmarks)." + (f" {r['notes']}" if r['notes'] else '')
    return s


def structures(groups=GROUPS, base=None, budget=None, only_built=True):
    out = []
    for r in rows(groups):
        if only_built and not (OUT / r['glb']).exists():
            continue
        out.append(structure(r, base, budget))
    return out


def cell_to_map(cell):
    half = SIDE / 2
    return (cell[0] - half) * CELL, (half - cell[1]) * CELL
