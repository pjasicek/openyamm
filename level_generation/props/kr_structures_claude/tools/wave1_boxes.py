#!/usr/bin/env python3
"""A wave's names first (P.md section 5): a true-size box GLB for every decoration of wave1.py (or wave<n>.py with
`--wave n`; boxes/<name>.glb, no Blender) and its binding row in its project's binding.yml (the block between the
wave's markers).

    tools/wave1_boxes.py [--wave 2]  write the boxes and the three binding blocks
    tools/install.sh <name> ...     then install the boxes (a box only when named)

A box: origin at the bottom centre (or under it by z0), the front toward glTF +Z with a dark plate on its lower half
so its facing shows in a capture; a 12-sided prism for `cyl` and `dome`. Flat colours, one material each. A
finished model replaces the box under the same name; never rerun this for a name whose model is installed (the
binding block keeps its row, and `--skip` names the finished ones).
"""
import argparse
import json
import math
import os
import struct
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
PROPS = HERE.parent
sys.path.insert(0, str(HERE))
import importlib  # noqa: E402

WAVE = int(sys.argv[sys.argv.index('--wave') + 1]) if '--wave' in sys.argv else 1
wave1 = importlib.import_module(f'wave{WAVE}')   # the wave's table (wave1.py, wave2.py)

BOXES = HERE / 'boxes'
BINDINGS = {'structures': HERE / 'binding.yml', 'kit': PROPS / 'kr_kit_claude' / 'binding.yml',
            'trees': PROPS / 'kr_trees_claude' / 'binding.yml'}
START = f'# --- wave {WAVE} names (boxes until each model is installed; kr_structures_claude/wave{WAVE}.py) ---'
END = f'# --- end of wave {WAVE} names ---'


def prism(w, d, h, sides):
    """Vertices and outward CCW faces (Blender frame: x right, y back, z up) of a box or an n-gon prism."""
    if sides == 4:
        ring = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    else:
        ring = [(w / 2 * math.cos(2 * math.pi * i / sides - math.pi / 2),
                 d / 2 * math.sin(2 * math.pi * i / sides - math.pi / 2)) for i in range(sides)]
    n = len(ring)
    verts = [(x, y, 0.0) for x, y in ring] + [(x, y, h) for x, y in ring]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    return verts, faces


def mesh(verts, faces, z0=0.0, dy=0.0):
    """Flat-shaded triangles in glTF axes (x, z up -> y, -y back -> +z front)."""
    pos, nrm = [], []
    for f in faces:
        pts = [np.array(verts[i], float) + (0, dy, z0) for i in f]
        n = np.cross(pts[1] - pts[0], pts[2] - pts[0])
        n /= np.linalg.norm(n)
        for k in range(1, len(pts) - 1):
            for p in (pts[0], pts[k], pts[k + 1]):
                pos.append((p[0], p[2], -p[1]))
                nrm.append((n[0], n[2], -n[1]))
    return np.array(pos, np.float32), np.array(nrm, np.float32)


def write_glb(path, parts):
    """parts: [(name, positions, normals, rgba)] -> one mesh, one primitive a part."""
    blob, views, accessors, prims, mats = bytearray(), [], [], [], []
    for k, (name, pos, nrm, rgba) in enumerate(parts):
        for arr, kind in ((pos, 'POSITION'), (nrm, 'NORMAL')):
            views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': arr.nbytes, 'target': 34962})
            blob += arr.tobytes()
            acc = {'bufferView': len(views) - 1, 'componentType': 5126, 'count': len(arr), 'type': 'VEC3'}
            if kind == 'POSITION':
                acc['min'] = arr.min(0).tolist()
                acc['max'] = arr.max(0).tolist()
            accessors.append(acc)
        idx = np.arange(len(pos), dtype=np.uint32)
        views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': idx.nbytes, 'target': 34963})
        blob += idx.tobytes()
        accessors.append({'bufferView': len(views) - 1, 'componentType': 5125, 'count': len(idx), 'type': 'SCALAR'})
        prims.append({'attributes': {'POSITION': len(accessors) - 3, 'NORMAL': len(accessors) - 2},
                      'indices': len(accessors) - 1, 'material': k})
        mats.append({'name': name, 'pbrMetallicRoughness': {'baseColorFactor': list(rgba), 'metallicFactor': 0.0,
                                                             'roughnessFactor': 0.9}})
    doc = {'asset': {'version': '2.0', 'generator': 'kore lane P wave1_boxes.py'}, 'scene': 0,
           'scenes': [{'nodes': [0]}], 'nodes': [{'name': path.stem, 'mesh': 0}],
           'meshes': [{'name': path.stem, 'primitives': prims}], 'materials': mats, 'accessors': accessors,
           'bufferViews': views, 'buffers': [{'byteLength': len(blob)}]}
    encoded = json.dumps(doc, separators=(',', ':')).encode()
    encoded += b' ' * (-len(encoded) % 4)
    blob += b'\0' * (-len(blob) % 4)
    tmp = path.with_suffix('.tmp')
    tmp.write_bytes(struct.pack('<III', 0x46546c67, 2, 28 + len(encoded) + len(blob))
                    + struct.pack('<II', len(encoded), 0x4e4f534a) + encoded
                    + struct.pack('<II', len(blob), 0x004e4942) + bytes(blob))
    os.replace(tmp, path)


def box(name, size, shape, z0=0.0):
    w, d, h = size
    sides = 12 if shape in ('cyl', 'dome') else 4
    body = mesh(*prism(w, d, h, sides), z0=z0)
    # The facing mark: a thin plate a third of the width wide on the front's lower half.
    mw, mh = max(w / 3, 8.0), max(h * 0.35, 8.0)
    front = d / 2 * (1.0 if sides == 4 else math.cos(math.pi / sides))
    mark = mesh(*prism(mw, 4.0, mh, 4), z0=z0 + h * 0.1, dy=-front - 2.0 - 0.01)
    write_glb(BOXES / f'{name}.glb', [(f'{name}_box', *body, (0.42, 0.5, 0.36, 1.0)),
                                      (f'{name}_front', *mark, (0.12, 0.14, 0.1, 1.0))])


def q(text):
    return "'" + text.replace("'", "''") + "'"


def rows(project, outside=''):
    """The generated block; a row written by hand outside the block (a finished model with its parts and clips, moved
    out by the worker who finished it) is left out, so a rerun never writes it twice."""
    out = [START]
    for name, proj, size, shape, (hint, radius, light), collision, note in wave1.DECORATIONS:
        if proj != project or f'- name: {name} ' in outside or outside.count(f'- name: {name}\n'):
            continue
        w, d, h = size
        kind = 'model' if name in wave1.FINISHED else 'box'
        out += [f"- name: {name}          # {kind} {w:g} x {d:g} x {h:g}: {note}",
                f"  model: worlds/kore/models/{name}.glb",
                f"  height: {h:g}",
                '  yaw: facing']
        if collision == 'model':
            out.append('  collision: model')
        row = f"hint: {q(hint)}, radius: {radius if collision == 'radius' else 0}, height: {h:g}"
        if light:
            row += f", light: {{radius: {light[0]}, color: [{', '.join(str(c) for c in light[1])}]}}"
        out.append(f'  row: {{{row}}}')
    out.append(END)
    return '\n'.join(out) + '\n'


def write_block(path, block):
    text = path.read_text()
    a, b = text.find(START), text.find(END)
    if a >= 0:
        text = text[:a] + block + text[b + len(END) + 1:]
    else:
        marker = '\nindoor_decorations: *decorations'
        if marker in text:
            i = text.index(marker) + 1
            text = text[:i] + block + text[i:]
        else:
            text = text.rstrip('\n') + '\n' + block
    tmp = path.with_suffix('.yml.tmp')
    tmp.write_text(text)
    os.replace(tmp, path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--skip', nargs='*', default=[], help='names whose finished model is installed (no box)')
    ap.add_argument('--projects', nargs='*', default=list(BINDINGS), help='binding blocks to rewrite (default all)')
    ap.add_argument('--no-boxes', action='store_true', help='write no box GLBs')
    ap.add_argument('--wave', type=int, default=1, help='the wave table (wave1.py or wave2.py)')
    args = ap.parse_args()
    BOXES.mkdir(exist_ok=True)
    made = []
    for name, proj, size, shape, _, _, _ in wave1.DECORATIONS:
        if name in args.skip or name in wave1.FINISHED or args.no_boxes:
            continue
        box(name, size, shape)
        made.append(name)
    for project, path in BINDINGS.items():
        if project not in args.projects:
            continue
        text = path.read_text()
        a, b = text.find(START), text.find(END)
        outside = text if a < 0 else text[:a] + text[b + len(END):]
        write_block(path, rows(project, outside))
    print('boxes', len(made), ' '.join(made))


main()
