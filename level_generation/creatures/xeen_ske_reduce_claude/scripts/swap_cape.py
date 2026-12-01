#!/usr/bin/env python3
"""Write a candidate GLB: the source with the cape primitive of LOD0 (and optionally LOD1) replaced by a reduced cape
from cape_mpqem.py, in the colour mesh and in its shadow mesh. Everything else stays as it is (body primitives, LOD2/3,
skin, nodes, clips, materials, images, KHR_materials_variants mappings); unreferenced buffer data is dropped.

    swap_cape.py <source glb> <steps.npz> <out glb> --lod0 r40 [--lod1 r20]

The reduced cape of a level is a subset of the source LOD0 cape's vertices (every attribute copied byte for byte,
JOINTS_1/WEIGHTS_1 included where the level's primitive has them), compacted to the used vertices, with its own index
buffer. A level's colour and shadow primitives share POSITION/NORMAL/TEXCOORD_0/JOINTS_0/WEIGHTS_0 and indices, as
cloth_cape.py wrote them."""
import argparse
import copy
import json
import struct
from pathlib import Path

import numpy as np

import cape_lib as cl
from xeen_tiers import read, write  # noqa: E402 (path set by cape_lib)

DT = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def raw(doc, binary, index):
    acc = doc['accessors'][index]
    view = doc['bufferViews'][acc['bufferView']]
    dt = DT[acc['componentType']]; n = NC[acc['type']]
    start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
    stride = view.get('byteStride', 0); item = np.dtype(dt).itemsize * n
    if stride and stride != item:
        r = np.frombuffer(binary, np.uint8, count=stride * acc['count'], offset=start).reshape(-1, stride)[:, :item]
        return np.frombuffer(r.tobytes(), dt).reshape(acc['count'], n)
    return np.frombuffer(binary, dt, count=acc['count'] * n, offset=start).reshape(acc['count'], n)


def append(doc, binary, arr, like, target):
    arr = np.ascontiguousarray(arr)
    data = arr.tobytes()
    binary += b'\0' * ((-len(binary)) % 4)
    doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': len(data), 'target': target})
    binary += data
    acc = {k: v for k, v in like.items() if k in ('componentType', 'normalized', 'type')}
    acc['bufferView'] = len(doc['bufferViews']) - 1
    acc['count'] = int(len(arr)) if arr.ndim > 1 else int(arr.size)
    if like.get('type') == 'VEC3' and 'min' in like:
        acc['min'] = arr.min(0).astype(float).tolist(); acc['max'] = arr.max(0).astype(float).tolist()
    doc['accessors'].append(acc)
    return binary, len(doc['accessors']) - 1


def repack(doc, binary):
    """keep only referenced buffer views (remake_c make_attachment.repack)"""
    used = {a['bufferView'] for a in doc['accessors'] if 'bufferView' in a}
    used |= {im['bufferView'] for im in doc.get('images', []) if 'bufferView' in im}
    remap, out, views = {}, b'', []
    for i, view in enumerate(doc['bufferViews']):
        if i not in used:
            continue
        start = view.get('byteOffset', 0)
        data = binary[start:start + view['byteLength']]
        out += b'\0' * ((-len(out)) % 4)
        nv = dict(view); nv['byteOffset'] = len(out)
        out += data
        remap[i] = len(views); views.append(nv)
    doc['bufferViews'] = views
    for a in doc['accessors']:
        if 'bufferView' in a:
            a['bufferView'] = remap[a['bufferView']]
    for im in doc.get('images', []):
        if 'bufferView' in im:
            im['bufferView'] = remap[im['bufferView']]
    out += b'\0' * ((-len(out)) % 4)
    doc['buffers'] = [{'byteLength': len(out)}]
    # accessors no primitive or skin or animation uses any more stay (harmless), but drop them to keep the file lean
    return doc, out


def drop_unused_accessors(doc):
    refs = set()
    for m in doc['meshes']:
        for p in m['primitives']:
            refs |= set(p['attributes'].values())
            if 'indices' in p:
                refs.add(p['indices'])
            for t in p.get('targets', []):
                refs |= set(t.values())
    for s in doc.get('skins', []):
        if 'inverseBindMatrices' in s:
            refs.add(s['inverseBindMatrices'])
    for a in doc.get('animations', []):
        for smp in a['samplers']:
            refs.add(smp['input']); refs.add(smp['output'])
    keep = sorted(refs)
    remap = {old: new for new, old in enumerate(keep)}
    doc['accessors'] = [doc['accessors'][i] for i in keep]
    for m in doc['meshes']:
        for p in m['primitives']:
            p['attributes'] = {k: remap[v] for k, v in p['attributes'].items()}
            if 'indices' in p:
                p['indices'] = remap[p['indices']]
            for t in p.get('targets', []):
                for k in t:
                    t[k] = remap[t[k]]
    for s in doc.get('skins', []):
        if 'inverseBindMatrices' in s:
            s['inverseBindMatrices'] = remap[s['inverseBindMatrices']]
    for a in doc.get('animations', []):
        for smp in a['samplers']:
            smp['input'] = remap[smp['input']]; smp['output'] = remap[smp['output']]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('steps'); ap.add_argument('out')
    ap.add_argument('--lod0', required=True); ap.add_argument('--lod1')
    a = ap.parse_args()
    doc, binary = read(a.src)
    binary = bytes(binary)
    steps = np.load(a.steps)
    bi = next(i for i, n in enumerate(doc['nodes']) if 'mesh' in n and 'skin' in n)
    m0 = doc['nodes'][bi]['mesh']
    ex = doc['meshes'][m0].get('extras', {})
    colour = [m0] + list(ex.get('openyamm_lods', []))
    shadow = list(ex.get('openyamm_shadow_lods', []))
    names = [m['name'] for m in doc['meshes']]
    mats = [m['name'] for m in doc['materials']]

    def cape_prim(mesh):
        ps = [i for i, p in enumerate(doc['meshes'][mesh]['primitives']) if mats[p['material']].startswith('Cape_')]
        assert len(ps) == 1
        return ps[0]
    src_prim = doc['meshes'][m0]['primitives'][cape_prim(m0)]
    src_attr = {k: raw(doc, binary, v) for k, v in src_prim['attributes'].items()}
    report = {}
    for level, tag in ((0, a.lod0), (1, a.lod1)):
        if not tag:
            continue
        F = steps[tag].astype(np.int64)
        used = np.unique(F)
        remap = -np.ones(len(src_attr['POSITION']), np.int64); remap[used] = np.arange(len(used))
        idx = remap[F].astype(np.uint32).reshape(-1)
        meshes = [colour[level]] + ([shadow[level]] if level < len(shadow) else [])
        new_acc = {}
        for mesh in meshes:
            pi = cape_prim(mesh)
            prim = doc['meshes'][mesh]['primitives'][pi]
            attrs = {}
            for key, old in prim['attributes'].items():
                if (key, old) not in new_acc or key in ('JOINTS_1', 'WEIGHTS_1'):
                    if key in src_attr:
                        arr = src_attr[key][used]
                    else:
                        like = raw(doc, binary, old)
                        arr = np.zeros((len(used), like.shape[1]), like.dtype)
                    binary, ai = append(doc, binary, arr, doc['accessors'][old], 34962)
                    new_acc[(key, old)] = ai
                attrs[key] = new_acc[(key, old)]
            if ('IDX', prim['indices']) not in new_acc:
                binary, ii = append(doc, binary, idx, doc['accessors'][prim['indices']], 34963)
                new_acc[('IDX', prim['indices'])] = ii
            prim['attributes'] = attrs
            prim['indices'] = new_acc[('IDX', prim['indices'])]
            report[names[mesh]] = {'cape_triangles': int(len(F)), 'cape_vertices': int(len(used))}
    drop_unused_accessors(doc)
    doc, binary = repack(doc, binary)
    write(a.out, doc, binary)
    print('WROTE', a.out, json.dumps(report))


if __name__ == '__main__':
    main()
