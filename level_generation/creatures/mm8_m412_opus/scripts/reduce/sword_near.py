"""sword_near.py skin <cutlass.glb> <tmp.glb> : LOD0 with one dummy joint, so that qem.py (made for skinned meshes) reads it.
sword_near.py put <base.glb> <out.glb> <level>=<npz>:<target> ... : writes the lists of qem.py as LOD0 or LOD1 of the cutlass; corners, UVs and normals are LOD0's own."""
import json, sys; from pathlib import Path; import numpy as np; sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'mm7_m246_opus/scripts/reduce')); import glb
mode, src, out, *sets = sys.argv[1:]; d, B = glb.load(src); a = d['meshes'][0]['primitives'][0]; n = d['accessors'][a['attributes']['POSITION']]['count']
if mode == 'skin': a['attributes'].update(JOINTS_0=glb.add(d, B, np.zeros((n, 4), 'u1'), 5121, 'VEC4'), WEIGHTS_0=glb.add(d, B, np.tile([1., 0, 0, 0], (n, 1)).astype('<f4'), 5126, 'VEC4')); d.setdefault('animations', [])
else:
    A = {k: glb.acc(d, B, i) for k, i in a['attributes'].items()}
    for x in sets:
        L, y = x.split('='); f, t = y.rsplit(':', 1); u, i = np.unique(np.load(f)[f'tris_{t}'][:, 1:4], return_inverse=True); p = d['meshes'][int(L)]['primitives'][0]; assert d['meshes'][int(L)]['name'] == ('Sword' if L == '0' else f'Sword_LOD{L}')
        p['attributes'] = {k: glb.add(d, B, v[u].astype('<f4'), 5126, 'VEC2' if k == 'TEXCOORD_0' else 'VEC3', *([True] if k == 'POSITION' else [])) for k, v in A.items()}; p['indices'] = glb.add(d, B, i.reshape(-1)[:, None], 5123, 'SCALAR'); print('LOD', L, len(i.reshape(-1)) // 3, 'triangles', len(u), 'vertices')
glb.save(out, d, B)
