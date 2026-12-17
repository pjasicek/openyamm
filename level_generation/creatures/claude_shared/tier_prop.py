"""Helpers for adding a small rigid part (a crown, a headdress) to a finished runtime GLB for some tiers only, without
rebuilding it: the part is a new primitive in a mesh, skinned rigidly to one joint, painted from the texels of the
surface under it (its UVs are looked up on that mesh's own surface, so every LOD uses its own atlas), and shown by
KHR_materials_variants (the tiers that do not wear it map a copy of their material that draws nothing: alphaMode MASK,
alpha 0, as drop_parts.py hides parts). Audit fix lane F4 (Rise of Baa, 2026-12-12).

ray_surface(P, T, origins, dirs) -> (t, triangle, barycentric) of the first hit along each ray (NaN where none).
append_part(g, mesh_index, base_primitive, P, N, UV, T, src_vertices, joint, shown) adds the primitive: non-skin
  vertex attributes such as colours are copied from src_vertices; shown maps variant index -> material
  for the tiers that wear it; the others get hidden copies of the base primitive's material for them.
"""
import json

import numpy as np


def ray_surface(P, T, origins, dirs):
    """First hit of each ray (origin, direction) on triangles T of positions P: distance, triangle index and
    barycentric weights; NaN distance where a ray hits nothing."""
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    e1, e2 = b - a, c - a
    out_t = np.full(len(origins), np.nan)
    out_k = np.full(len(origins), -1)
    out_w = np.zeros((len(origins), 3))
    for i, (o, d) in enumerate(zip(origins, dirs)):
        p = np.cross(d, e2)
        det = (e1 * p).sum(1)
        ok = np.abs(det) > 1e-12
        inv = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
        s = o - a
        u = (s * p).sum(1) * inv
        q = np.cross(s, e1)
        v = (q * d).sum(1) * inv
        t = (e2 * q).sum(1) * inv
        hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0)
        if hit.any():
            k = np.flatnonzero(hit)[np.argmin(t[hit])]
            out_t[i], out_k[i], out_w[i] = t[k], k, (1 - u[k] - v[k], u[k], v[k])
    return out_t, out_k, out_w


def hidden_copy(doc, mi, cache):
    """A copy of material mi that draws nothing (alphaMode MASK, base colour alpha 0)."""
    if mi not in cache:
        m = json.loads(json.dumps(doc['materials'][mi]))
        m['name'] = m['name'] + '_Hidden'
        m['alphaMode'] = 'MASK'
        m['alphaCutoff'] = 0.5
        m['doubleSided'] = True
        m.setdefault('pbrMetallicRoughness', {})['baseColorFactor'] = [1.0, 1.0, 1.0, 0.0]
        doc['materials'].append(m)
        cache[mi] = len(doc['materials']) - 1
    return cache[mi]


def append_part(g, mesh_index, base, P, N, UV, T, src_vertices, joint, shown, hidden_cache=None):
    """Adds the part as a new primitive of mesh mesh_index, modelled on primitive `base` of that mesh."""
    doc = g.doc
    hidden_cache = {} if hidden_cache is None else hidden_cache
    bp = doc['meshes'][mesh_index]['primitives'][base]
    prim = {'attributes': {}, 'mode': 4}
    data = {'POSITION': np.asarray(P, np.float32), 'NORMAL': np.asarray(N, np.float32),
            'TEXCOORD_0': np.asarray(UV, np.float32)}
    jw = np.zeros((len(P), 4))
    jw[:, 0] = 1.0
    data['WEIGHTS_0'] = jw
    data['JOINTS_0'] = np.tile([joint, 0, 0, 0], (len(P), 1))
    for name, acc in bp['attributes'].items():
        if name not in data:
            # A reduced body can have >4 influences. A rigid part already has
            # its full weight on one joint, even when it shares those UVs.
            if name.startswith(('JOINTS_', 'WEIGHTS_')):
                data[name] = np.zeros((len(P), 4))
            else:
                data[name] = g.accessor(acc)[src_vertices]
    for name, arr in data.items():
        if name not in bp['attributes']:
            continue
        a = dict(doc['accessors'][bp['attributes'][name]])
        a.pop('sparse', None)
        doc['accessors'].append(a)
        prim['attributes'][name] = len(doc['accessors']) - 1
        g.set_accessor(prim['attributes'][name], arr)
    ia = dict(doc['accessors'][bp['indices']])
    ia.pop('sparse', None)
    ia['componentType'] = 5125
    doc['accessors'].append(ia)
    prim['indices'] = len(doc['accessors']) - 1
    g.set_accessor(prim['indices'], np.asarray(T, np.uint32).reshape(-1))
    maps = []
    for mp in bp['extensions']['KHR_materials_variants']['mappings']:
        for v in mp['variants']:
            maps.append({'material': shown[v] if v in shown else hidden_copy(doc, mp['material'], hidden_cache),
                         'variants': [v]})
    prim['extensions'] = {'KHR_materials_variants': {'mappings': maps}}
    prim['material'] = next(m['material'] for m in maps if m['variants'] == [0])
    doc['meshes'][mesh_index]['primitives'].append(prim)
    return len(doc['meshes'][mesh_index]['primitives']) - 1
