#!/usr/bin/env python3
"""Write a single-side part GLB: the source pl_<part>.glb with its mesh geometry replaced (materials, images, node
and extras byte for byte). LOD0 = mesh 0, LOD1-3 = the meshes in its extras openyamm_lods. Each level is a welded
mesh with wedge UVs; glTF vertices are split per (vertex, UV); normals are angle-weighted smooth normals of the
welded mesh, the convention of the source (Blender's smooth shading, checked: dot 1.0 on all five parts).
    library: build(source_glb, levels=[(V, F, W), ...], out)   (fewer levels: the rest are dropped from the chain)"""
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
import glb_pose  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fit_parts import compact  # noqa: E402


def smooth_normals(V, F):
    vn = np.zeros((len(V), 3))
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-15)
    for k in range(3):
        a = V[F[:, (k + 1) % 3]] - V[F[:, k]]
        b = V[F[:, (k + 2) % 3]] - V[F[:, k]]
        cos = np.einsum('ij,ij->i', a, b) / np.maximum(np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1), 1e-15)
        np.add.at(vn, F[:, k], fn * np.arccos(np.clip(cos, -1, 1))[:, None])
    return vn / np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-15)


def split(V, F, W):
    """Welded mesh + wedge UVs -> glTF arrays (positions, normals, uvs, indices)."""
    N = smooth_normals(V, F)
    key = np.concatenate([F.reshape(-1, 1).astype(np.float64), np.round(W.reshape(-1, 2) * 1e7)], 1)
    uniq, inv = np.unique(key, axis=0, return_inverse=True)
    vi = uniq[:, 0].astype(int)
    uv = np.zeros((len(uniq), 2))
    uv[inv.ravel()] = W.reshape(-1, 2)
    return V[vi], N[vi], uv, inv.ravel().reshape(-1, 3)


def build(source, levels, out):
    g = glb_pose.Glb(source)
    mesh0 = g.json['meshes'][g.json['nodes'][0]['mesh']]
    chain = [g.json['nodes'][0]['mesh']] + list(mesh0.get('extras', {}).get('openyamm_lods', []))
    assert len(levels) <= len(chain)
    for level, (V, F, W) in enumerate(levels):
        P, N, UV, T = split(np.asarray(V, float), np.asarray(F, int), np.asarray(W, float))
        prim = g.json['meshes'][chain[level]]['primitives']
        assert len(prim) == 1
        prim = prim[0]
        prim['attributes'] = {'POSITION': g.append_accessor(P, 'VEC3'), 'NORMAL': g.append_accessor(N, 'VEC3'),
                              'TEXCOORD_0': g.append_accessor(UV, 'VEC2')}
        idx = T.astype(np.uint32)
        g.bin += b'\0' * (-len(g.bin) % 4)
        g.json['bufferViews'].append({'buffer': 0, 'byteOffset': len(g.bin), 'byteLength': idx.nbytes,
                                      'target': 34963})
        g.bin += idx.tobytes()
        g.json['accessors'].append({'bufferView': len(g.json['bufferViews']) - 1, 'componentType': 5125,
                                    'count': int(idx.size), 'type': 'SCALAR'})
        g.json['buffers'][0]['byteLength'] = len(g.bin)
        prim['indices'] = len(g.json['accessors']) - 1
    if len(levels) < len(chain):
        keep = chain[:len(levels)]
        if len(keep) > 1:
            mesh0.setdefault('extras', {})['openyamm_lods'] = keep[1:]
        else:
            mesh0.get('extras', {}).pop('openyamm_lods', None)
            if mesh0.get('extras') == {}:
                mesh0.pop('extras')
        drop = sorted(set(chain) - set(keep), reverse=True)
        for i in drop:
            g.json['meshes'].pop(i)
    tmp = Path(out).with_suffix('.tmp.glb')
    g.write(tmp)
    compact(tmp, out)
    tmp.unlink()
