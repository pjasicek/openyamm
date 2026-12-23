"""lod_repair_claude/scripts/transfer_textures.py (same arguments) with two rules for this model: a far texel reads only the same garment or limb, and on the plume
only LOD0 triangles that a player can see, on the plates only the outer shell. Otherwise the reduced plume takes colour and normals from the dark inner sides of its locks and turns brown-black at LOD2 and LOD3."""
import struct, sys; from pathlib import Path; import numpy as np; from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
import transfer_textures as t; from geo import V, T, PF
C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); X = (V * 92.8 / 110) @ C.T; tree = cKDTree(X[T].mean(1)); base = np.array([x.split('.')[0].split('_')[0] for x in PF]); vt = cKDTree(X); vb = np.empty(len(V), object); vb[T.ravel()] = np.repeat(base, 3); ids = {n: i for i, n in enumerate(sorted(set(base)))}
ONLY = base == 'Plume'
from openness import openness, inner
OPEN = openness(); HIDE = (ONLY & (OPEN < .45)) | inner()
for n in ('Plume', 'Pauldron', 'Lame1'): print('OPEN', n, np.percentile(OPEN[base == n], [5, 25, 50, 75]).round(2), 'left out', int((HIDE & (base == n)).sum()), 'of', int((base == n).sum()))
def pieces(positions, faces): return np.array([ids[x] for x in base[tree.query(positions[faces].mean(1))[1]]]), np.array([ids[x] for x in vb[vt.query(positions)[1]]])
t.pieces = pieces; read = t.read_glb
def read_glb(path):
    d, b = read(path); b = bytearray(b); node = next(n for n in d['nodes'] if n.get('name') == sys.argv[2] and 'mesh' in n)
    for p in d['meshes'][node['mesh']]['primitives']:
        f = t.source_faces(d, b, p); keep = ~HIDE[tree.query(t.floats(d, b, p['attributes']['POSITION'])[f].mean(1))[1]]; x = f[keep].astype('<u4').tobytes(); b.extend(b'\0' * (-len(b) % 4)); d['bufferViews'].append(dict(buffer=0, byteOffset=len(b), byteLength=len(x))); b.extend(x); d['accessors'].append(dict(bufferView=len(d['bufferViews']) - 1, componentType=5125, count=int(keep.sum()) * 3, type='SCALAR')); p['indices'] = len(d['accessors']) - 1; print('SOURCE triangles', len(f), '->', int(keep.sum()))
    return d, bytes(b)
t.read_glb = read_glb; t.main()
