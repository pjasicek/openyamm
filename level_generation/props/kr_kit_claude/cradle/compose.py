#!/usr/bin/env python3
"""The Cradle's rows with real trees (lane P, stint 2): a tree of Kore's tree pipeline
(`props/kr_trees_claude/work/<species>/kr_tree_<species>.glb`: one node, an LOD chain of four meshes, leaf cards
already cut) scaled to its height in map units and stood on the bed's soil, plus the bed's parts (`export/parts/
<row>.glb` from build_cradle.py: bed, lamp, arm, water, plate, fruit, one mesh) added to every level of the chain, so
the bed and its fruit never vanish at distance and the tree keeps its levels. No Blender: GLB JSON and numpy.

    compose.py anchors        writes cradle/anchors.json: each tree's scale and four fruit points on its crown
    compose.py merge          writes export/<row>.glb for every row of cradle/rows.json that names a tree
                              (rows without a tree are copied from their parts file)

Coordinates: glTF (x right, y up, z toward the front: the lamp's side). Blender's build gets the anchors in its own
(x, -z, y) frame from anchors.json.
"""
import json
import math
import os
import shutil
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
TREES = os.path.join(KIT, '..', 'kr_trees_claude', 'work')
SOIL = 88.0          # the tree's foot: 4 under the soil disc (build_cradle.py H_SOIL 92)
# Tree heights in map units over its foot (painting p01: the ripe tree about 2.7 times the party, the young 1.7 times).
TREE_HEIGHT = {'cradle_grown': 560.0, 'cradle_young': 330.0, 'cradle_sapling': 130.0,
               'cradle_type_grown': 560.0, 'cradle_type_young': 330.0}
COMPONENTS = {5126: (np.float32, 4), 5125: (np.uint32, 4), 5123: (np.uint16, 2), 5121: (np.uint8, 1)}
WIDTH = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def read_glb(path):
    raw = open(path, 'rb').read()
    size = struct.unpack_from('<I', raw, 12)[0]
    doc = json.loads(raw[20:20 + size])
    return doc, bytearray(raw[28 + size:])


def write_glb(path, doc, binary):
    binary = bytearray(binary)
    binary += b'\0' * (-len(binary) % 4)
    doc['buffers'] = [{'byteLength': len(binary)}]
    encoded = json.dumps(doc, separators=(',', ':')).encode()
    encoded += b' ' * (-len(encoded) % 4)
    tmp = path + '.tmp'
    with open(tmp, 'wb') as fh:
        fh.write(struct.pack('<III', 0x46546c67, 2, 28 + len(encoded) + len(binary)))
        fh.write(struct.pack('<II', len(encoded), 0x4e4f534a) + encoded)
        fh.write(struct.pack('<II', len(binary), 0x004e4942) + binary)
    os.replace(tmp, path)


def accessor(doc, binary, index):
    a = doc['accessors'][index]
    view = doc['bufferViews'][a['bufferView']]
    dtype, size = COMPONENTS[a['componentType']]
    n = WIDTH[a['type']]
    assert view.get('byteStride', size * n) == size * n, 'interleaved buffers are not handled'
    start = view.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(bytes(binary[start:start + a['count'] * n * size]), dtype).reshape(a['count'], n)


def chain(doc):
    nodes = [n for n in doc['nodes'] if 'mesh' in n]
    assert len(nodes) == 1, 'a tree GLB has one node'
    base = nodes[0]['mesh']
    return [base] + list(doc['meshes'][base].get('extras', {}).get('openyamm_lods', []))


def tree_path(species):
    return os.path.join(TREES, species, f'kr_tree_{species}.glb')


def tree_scale(doc, binary, species):
    lod0 = doc['meshes'][chain(doc)[0]]
    pos = np.concatenate([accessor(doc, binary, p['attributes']['POSITION']) for p in lod0['primitives']])
    return TREE_HEIGHT[species] / float(pos[:, 1].max() - pos[:, 1].min()), float(pos[:, 1].min())


def anchors():
    """Four fruit points a tree: the outermost leaf-card corners of the crown's lower half, at azimuths -65, -22, 22
    and 65 degrees from the front, pushed 10 units out (cradles.md 3: four glowing fruit, seen from the lamp's side)."""
    out = {}
    for species in TREE_HEIGHT:
        path = tree_path(species)
        if not os.path.exists(path):
            continue
        doc, binary = read_glb(path)
        s, y0 = tree_scale(doc, binary, species)
        lod0 = doc['meshes'][chain(doc)[0]]
        leaf = [p for p in lod0['primitives'] if doc['materials'][p['material']]['name'] == 'Leaves']
        pts = np.concatenate([accessor(doc, binary, p['attributes']['POSITION']) for p in leaf]).astype(np.float64)
        pts = (pts - [0, y0, 0]) * s + [0, SOIL, 0]
        lo, hi = pts[:, 1].min(), pts[:, 1].max()
        band = pts[(pts[:, 1] > lo + 0.12 * (hi - lo)) & (pts[:, 1] < lo + 0.55 * (hi - lo))]
        azimuth = np.degrees(np.arctan2(band[:, 0], band[:, 2]))       # 0 = front (+z), positive toward +x
        radius = np.hypot(band[:, 0], band[:, 2])
        fruit = []
        for want in (-65.0, -22.0, 22.0, 65.0):
            near = np.abs(azimuth - want) < 14.0
            if not near.any():
                near = np.abs(azimuth - want) < 30.0
            k = np.flatnonzero(near)[np.argmax(radius[near])]
            p = band[k].copy()
            out_dir = np.array([p[0], 0.0, p[2]]) / max(radius[k], 1e-6)
            p -= out_dir * 14.0     # wave 1: into the crown (the fruit hung outside the leaves before)
            fruit.append([round(float(p[0]), 1), round(float(-p[2]), 1), round(float(p[1]), 1)])   # Blender x, y, z
        out[species] = {'scale': s, 'y0': y0, 'height': TREE_HEIGHT[species], 'fruit_blender': fruit,
                        'crown_top': round(float(hi), 1)}
    with open(os.path.join(HERE, 'anchors.json'), 'w') as fh:
        json.dump(out, fh, indent=1)
    print('anchors', {k: v['fruit_blender'] for k, v in out.items()})


def merge_row(row, species, parts_path, out_path):
    doc, binary = read_glb(tree_path(species))
    s, y0 = tree_scale(doc, binary, species)
    levels = chain(doc)
    done = set()
    for mi in levels:
        for p in doc['meshes'][mi]['primitives']:
            ai = p['attributes']['POSITION']
            if ai in done:
                continue
            done.add(ai)
            pos = accessor(doc, binary, ai).astype(np.float64)
            pos = ((pos - [0, y0, 0]) * s + [0, SOIL, 0]).astype(np.float32)
            binary += b'\0' * (-len(binary) % 4)
            doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': pos.nbytes})
            binary += pos.tobytes()
            a = doc['accessors'][ai]
            a['bufferView'] = len(doc['bufferViews']) - 1
            a.pop('byteOffset', None)
            a['min'] = pos.min(0).tolist()
            a['max'] = pos.max(0).tolist()
    pdoc, pbin = read_glb(parts_path)
    binary += b'\0' * (-len(binary) % 4)
    base = len(binary)
    view0, acc0, mat0 = len(doc['bufferViews']), len(doc['accessors']), len(doc['materials'])
    tex0, img0 = len(doc.get('textures', [])), len(doc.get('images', []))
    smp0 = len(doc.get('samplers', []))
    for v in pdoc['bufferViews']:
        v = dict(v)
        v['byteOffset'] = v.get('byteOffset', 0) + base
        v['buffer'] = 0
        doc['bufferViews'].append(v)
    binary += pbin
    for a in pdoc['accessors']:
        a = dict(a)
        a['bufferView'] += view0
        doc['accessors'].append(a)
    for im in pdoc.get('images', []):
        im = dict(im)
        im['bufferView'] += view0
        doc.setdefault('images', []).append(im)
    for t in pdoc.get('samplers', []):
        doc.setdefault('samplers', []).append(t)
    for t in pdoc.get('textures', []):
        t = dict(t)
        t['source'] += img0
        if 'sampler' in t:
            t['sampler'] += smp0
        doc.setdefault('textures', []).append(t)

    def retex(obj):
        if isinstance(obj, dict):
            return {k: (v + tex0 if k == 'index' and isinstance(v, int) else retex(v)) for k, v in obj.items()}
        return obj

    for m in pdoc.get('materials', []):
        doc['materials'].append(retex(m))
    pnodes = [n for n in pdoc['nodes'] if 'mesh' in n]
    assert len(pnodes) == 1 and not any(k in pnodes[0] for k in ('translation', 'rotation', 'scale', 'matrix')), \
        'the parts GLB is one mesh at the origin'
    extra = []
    for p in pdoc['meshes'][pnodes[0]['mesh']]['primitives']:
        p = json.loads(json.dumps(p))
        p['attributes'] = {k: v + acc0 for k, v in p['attributes'].items()}
        p['indices'] += acc0
        p['material'] += mat0
        extra.append(p)
    for mi in levels:
        doc['meshes'][mi]['primitives'] += json.loads(json.dumps(extra))
    node = next(n for n in doc['nodes'] if 'mesh' in n)
    node['name'] = row
    write_glb(out_path, doc, binary)
    lod0 = doc['meshes'][levels[0]]
    pos = np.concatenate([accessor(doc, binary, p['attributes']['POSITION']) for p in lod0['primitives']])
    tris = [sum(doc['accessors'][p['indices']]['count'] // 3 for p in doc['meshes'][mi]['primitives'])
            for mi in levels]
    return round(float(pos[:, 1].max() - pos[:, 1].min()), 3), tris


def merge():
    rows = json.load(open(os.path.join(HERE, 'rows.json')))
    for r in rows:
        parts = os.path.join(KIT, r['parts'])
        out = os.path.join(KIT, 'export', r['row'] + '.glb')
        if r.get('tree'):
            r['extent'], r['lod_triangles'] = merge_row(r['row'], r['tree'], parts, out)
            r['triangles'] = r['lod_triangles'][0]
        else:
            shutil.copyfile(parts, out + '.tmp')
            os.replace(out + '.tmp', out)
            r['lod_triangles'] = [r['triangles']]
        r['glb'] = os.path.relpath(out, KIT)
        print('ROW', r['row'], r.get('tree'), 'extent', r['extent'], 'triangles', r['lod_triangles'])
    with open(os.path.join(HERE, 'rows.json'), 'w') as fh:
        json.dump(rows, fh, indent=1)


if __name__ == '__main__':
    {'anchors': anchors, 'merge': merge}[sys.argv[1]]()
