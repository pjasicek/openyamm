#!/usr/bin/env python3
"""Write a rigid attachment GLB with LOD0 replaced and LOD1-3 added (mesh extras `openyamm_lods`, as on
mm6_dwa1_axe.glb and mm6_ske_sword.glb): every LOD keeps LOD0's primitive order, materials and node.

    rigid_pack.py <source.glb> <out.glb> <prim spec> [<prim spec> ...]      (one spec per primitive of mesh 0)

A prim spec is four comma-separated entries, LOD0..LOD3, each one of
    full               the source primitive's faces
    q:<npz>            rigid_qem.py faces (indices into the source primitive's glTF vertices: all values exact)
    b:<npz>:<level>    a rigid_blend_lods.py level (positions, corner UVs and Blender's corner normals)
    drop               no primitive for this material at this level
Vertices are compacted per primitive; the source's other data (images, materials, samplers, node) stay as they are."""
import sys

import numpy as np

import cape_lib  # noqa: F401 (sys.path)
from swap_cape import raw, append, drop_unused_accessors, repack
from xeen_tiers import read, write


def build(doc, binary, prim, entry):
    a = prim['attributes']
    P = raw(doc, binary, a['POSITION']); N = raw(doc, binary, a['NORMAL']); U = raw(doc, binary, a['TEXCOORD_0'])
    if entry == 'drop':
        return None
    if entry == 'full' or entry.startswith('q:'):
        F = raw(doc, binary, prim['indices']).reshape(-1, 3).astype(np.int64) if entry == 'full' \
            else np.load(entry[2:])['faces'].astype(np.int64)
        used = np.unique(F)
        remap = -np.ones(len(P), np.int64); remap[used] = np.arange(len(used))
        return P[used], N[used], U[used], remap[F]
    _, path, level = entry.split(':')
    d = np.load(path)
    pos, lv, luv, ln, tl = (d[f'{k}{level}'] for k in ('pos', 'lv', 'luv', 'ln', 'tl'))
    key = np.concatenate([lv[:, None].astype(np.float64), np.round(luv, 7), np.round(ln, 6)], 1)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inv = inv.reshape(-1)
    n = ln[first] / np.maximum(np.linalg.norm(ln[first], axis=1, keepdims=True), 1e-12)
    return pos[lv[first]].astype(np.float32), n.astype(np.float32), luv[first].astype(np.float32), inv[tl]


def main():
    src, out, specs = sys.argv[1], sys.argv[2], sys.argv[3:]
    doc, binary = read(src)
    binary = bytes(binary)
    node = next(n for n in doc['nodes'] if 'mesh' in n)
    m0 = node['mesh']
    mesh = doc['meshes'][m0]
    assert len(specs) == len(mesh['primitives']), 'one spec per primitive'
    assert 'openyamm_lods' not in mesh.get('extras', {})
    levels = []
    for level in range(4):
        prims = []
        for prim, spec in zip(mesh['primitives'], specs):
            entry = spec.split(',')[level]
            r = build(doc, binary, prim, entry)
            if r is None:
                continue
            P, N, U, F = r
            newp = {k: v for k, v in prim.items() if k not in ('attributes', 'indices')}
            attrs = {}
            for key, arr in (('POSITION', P), ('NORMAL', N), ('TEXCOORD_0', U)):
                like = dict(doc['accessors'][prim['attributes'][key]])
                if key == 'POSITION':
                    like['min'] = [0, 0, 0]
                binary, attrs[key] = append(doc, binary, np.asarray(arr, np.float32), like, 34962)
            binary, idx = append(doc, binary, F.astype(np.uint32).reshape(-1),
                                 {'componentType': 5125, 'type': 'SCALAR'}, 34963)
            newp['attributes'] = attrs
            newp['indices'] = idx
            prims.append(newp)
            print('LOD%d %s: %d triangles, %d vertices (%s)' % (level, doc['materials'][prim['material']]['name'],
                                                                len(F), len(P), entry))
        levels.append(prims)
    mesh['primitives'] = levels[0]
    lods = []
    for level in (1, 2, 3):
        doc['meshes'].append({'name': '%s_LOD%d' % (mesh.get('name', 'mesh'), level), 'primitives': levels[level]})
        lods.append(len(doc['meshes']) - 1)
    mesh.setdefault('extras', {})['openyamm_lods'] = lods
    drop_unused_accessors(doc)
    doc, binary = repack(doc, binary)
    write(out, doc, binary)
    print('WROTE', out)


if __name__ == '__main__':
    main()
