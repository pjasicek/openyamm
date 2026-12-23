#!/usr/bin/env python3
"""merge_shadow_doubles.py <in.glb> <out.glb>: joins the vertices of every shadow mesh that have the same position, joints and weights (split only by UV or normal, which the shadow pass of an opaque model does not
read) and leaves NORMAL and TEXCOORD_0 out, as in the installed mm7_m372. Checks itself: every triangle keeps its corners' positions, joints and weights bit for bit, in the same order; every other mesh, clip, skin,
image and material stays byte for byte. Refuses models with cut-out or blended materials (their shadows need the UVs)."""
import copy, sys; from pathlib import Path; import numpy as np
R = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / 'tools'), str(R / 'level_generation/creatures/lod_repair_claude/scripts')]
from build_actor_lods import read_glb, write_glb, accessor_bytes, append_accessor
import splice_lods as sp
src, dst = map(Path, sys.argv[1:3]); d, B = read_glb(src); B = bytearray(B); d0, B0 = copy.deepcopy(d), bytes(B)
assert all(m.get('alphaMode', 'OPAQUE') == 'OPAQUE' for m in d['materials']), 'a cut-out shadow needs its UVs'
ids = sorted({i for m in d['meshes'] for i in (m.get('extras') or {}).get('openyamm_shadow_lods', [])}); assert ids, 'no shadow meshes'
colour = {n['mesh'] for n in d['nodes'] if 'mesh' in n} | {i for m in d['meshes'] for i in (m.get('extras') or {}).get('openyamm_lods', [])}; assert not colour & set(ids), 'a shadow slot is a colour mesh'
raw = lambda D, b, i: np.frombuffer(accessor_bytes(D, b, i), 'u1').reshape(D['accessors'][i]['count'], -1)
IDX = {5121: 'u1', 5123: '<u2', 5125: '<u4'}; index = lambda D, b, i: np.frombuffer(accessor_bytes(D, b, i), IDX[D['accessors'][i]['componentType']]).astype(np.int64)
keys = lambda p: sorted(k for k in p['attributes'] if k == 'POSITION' or k.startswith(('JOINTS_', 'WEIGHTS_')))
a = b = 0
for i in ids:
    for p in d['meshes'][i]['primitives']:
        K = keys(p); V = np.concatenate([raw(d, B, p['attributes'][k]) for k in K], 1); u, first, to = np.unique(V, axis=0, return_index=True, return_inverse=True); to = to.ravel(); order = np.argsort(first); rank = np.empty_like(order); rank[order] = np.arange(len(order))
        first = first[order]; F = rank[to[index(d, B, p['indices'])]]; new = {}
        for k in K:
            A = d['accessors'][p['attributes'][k]]; q = {x: A[x] for x in ('componentType', 'type', 'normalized', 'min', 'max') if x in A}; data = raw(d, B, p['attributes'][k])[first].tobytes()
            if k == 'POSITION': xyz = np.frombuffer(data, '<f4').reshape(-1, 3); q.update(min=xyz.min(0).tolist(), max=xyz.max(0).tolist())
            new[k] = append_accessor(d, B, dict(q, count=len(first)), data)
        small = len(first) < 65536; p['attributes'] = new; p['indices'] = append_accessor(d, B, dict(componentType=5123 if small else 5125, type='SCALAR', count=int(F.size)), F.astype('<u2' if small else '<u4').tobytes()); a += len(V); b += len(first)
B = sp.compact(d, B); d['buffers'][0]['byteLength'] = len(B); dst.parent.mkdir(parents=True, exist_ok=True); write_glb(dst, d, B)
n, N = read_glb(dst); assert len(n['meshes']) == len(d0['meshes'])
def same(x, y): return accessor_bytes(d0, B0, x) == accessor_bytes(n, N, y) and all(d0['accessors'][x].get(k) == n['accessors'][y].get(k) for k in ('componentType', 'type', 'count', 'normalized', 'min', 'max'))
for i, (m0, m1) in enumerate(zip(d0['meshes'], n['meshes'])):
    assert m0.get('extras') == m1.get('extras') and len(m0['primitives']) == len(m1['primitives'])
    for p, q in zip(m0['primitives'], m1['primitives']):
        if i in ids:
            f, g = index(d0, B0, p['indices']), index(n, N, q['indices']); assert all((raw(d0, B0, p['attributes'][k])[f] == raw(n, N, q['attributes'][k])[g]).all() for k in keys(p)), m0['name']
            assert all(np.allclose(n['accessors'][q['attributes']['POSITION']][k], d0['accessors'][p['attributes']['POSITION']][k]) for k in ('min', 'max') if k in d0['accessors'][p['attributes']['POSITION']])
        else: assert p['attributes'].keys() == q['attributes'].keys() and same(p['indices'], q['indices']) and all(same(p['attributes'][k], q['attributes'][k]) for k in p['attributes']) and p.get('material') == q.get('material') and p.get('extensions') == q.get('extensions'), m0['name']
for x, y in zip(d0.get('animations', []), n.get('animations', [])): assert x['name'] == y['name'] and x['channels'] == y['channels'] and all(same(s['input'], t['input']) and same(s['output'], t['output']) for s, t in zip(x['samplers'], y['samplers']))
assert len(d0.get('animations', [])) == len(n.get('animations', [])) and d0['nodes'] == n['nodes'] and d0['materials'] == n['materials']
for x, y in zip(d0.get('skins', []), n.get('skins', [])): assert x['joints'] == y['joints'] and same(x['inverseBindMatrices'], y['inverseBindMatrices'])
def img(D, b, x): v = D['bufferViews'][x['bufferView']]; return bytes(b[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])
assert all(img(d0, B0, x) == img(n, N, y) for x, y in zip(d0.get('images', []), n.get('images', [])) if 'bufferView' in x)
print(f'{src.stem:12s} shadow vertices {a:6d} -> {b:6d} (-{100 * (a - b) / a:.0f}%)  file {src.stat().st_size / 1e6:.2f} -> {dst.stat().st_size / 1e6:.2f} MB  every shadow triangle and all else identical')
