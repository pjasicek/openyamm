"""lod_repair_claude/scripts/transfer_textures.py (same arguments), but a far texel reads only the same garment or limb and only LOD0 triangles that are not hidden (mean of the AO map).
Otherwise the reduced face takes lid insides, nostrils and mouth, and shows dark shards at LOD3."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
import transfer_textures as t
g = np.load(P / 'work/rig.npz'); V = g['v'] + np.load(P / 'work/lace_lift.npy'); T = g['f']; N = np.array([str(x) for x in g['parts']]); base = N[g['part'][T[:, 0]]]; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); X = V @ C.T; tree = cKDTree(X[T].mean(1)); vt = cKDTree(X); vb = N[g['part']]; ids = {n: i for i, n in enumerate([*N, 'SkirtIn', 'ApronIn'])}
TX = X[T]; FN = np.cross(TX[:, 1] - TX[:, 0], TX[:, 2] - TX[:, 0]); FN /= np.maximum(np.linalg.norm(FN, axis=1), 1e-12)[:, None]; AX = TX.mean(1) * [1, 0, 1]; sz = TX[base == 'Skirt'].mean(1)[:, 2]; AX[:, 2] -= .5 * (sz.min() + sz.max()); side = (AX * FN).sum(1) / np.linalg.norm(AX, axis=1)
lab = base.astype('U12'); lab[(base == 'Skirt') & (side < -.1)] = 'SkirtIn'; lab[(base == 'Apron') & (side < 0)] = 'ApronIn'; TWIN = {'Skirt': 'SkirtIn', 'Apron': 'ApronIn'}      # part with its lining apart; TWIN: a lining made of the reduced outer cloth turned round
ao = np.ones(len(T))                                       # openness of each game triangle, from the baked AO (seven points in the triangle)
S = np.array([[1/3, 1/3, 1/3], [.6, .2, .2], [.2, .6, .2], [.2, .2, .6], [.45, .45, .1], [.1, .45, .45], [.45, .1, .45]]); key = {tuple(sorted(f)): i for i, f in enumerate(T.tolist())}
for s in ('Head', 'Body'):
    q = np.load(P / f'work/geo_{s}.npz'); a = np.asarray(Image.open(P / f'work/{s}_ao.png').convert('L'), 'f4') / 255; uv = np.einsum('sk,tkc->tsc', S, q['uv'].reshape(-1, 3, 2)); n = a.shape[0]; val = a[np.clip(((1 - uv[..., 1]) * n).astype(int), 0, n - 1), np.clip((uv[..., 0] * n).astype(int), 0, n - 1)].mean(1); ao[[key[tuple(sorted(f))] for f in q['ri'].reshape(-1, 3).tolist()]] = val
HIDE = ~np.isin(lab, ('ApronIn',)) & ((np.isin(base, ('Skin',)) & (ao < .33)) | ((base == 'Ringlets') & (ao < np.quantile(ao[base == 'Ringlets'], .5))) | ((base == 'Pocket') & (ao < .45)) | (np.isin(base, ('Bodice', 'Apron', 'Band', 'Pocket', 'Frill', 'Hair', 'Bun', 'Sleeve.L', 'Sleeve.R')) & (ao < .12)))
print('left out', {str(n): f'{int((HIDE & (base == n)).sum())} of {int((base == n).sum())}' for n in np.unique(base[HIDE])})
def pieces(positions, faces): return np.array([ids[x] for x in lab[tree.query(positions[faces].mean(1))[1]]]), None
at = {}; key_ = lambda p: [tuple(x) for x in np.round(p, 4).tolist()]
for tri, n_ in zip(T, lab):
    for k_ in key_(X[tri]): at.setdefault(k_, set()).add(str(n_))
def part_of(q):
    """Part of each far triangle: shared by its three corners, on the side it faces; a turned outer cloth reads the lining."""
    n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; _, i = tree.query(q.mean(1), k=200); out = []
    for k in range(len(q)):
        s = set.intersection(*[at.get(x, set()) for x in key_(q[k])]) or {str(lab[i[k][0]])}; near = [m for m in i[k] if lab[m] in s] or [i[k][0]]; j = [m for m in near if FN[m] @ n[k] > 0]
        out.append(TWIN[lab[near[0]]] if not j and lab[near[0]] in TWIN else str(lab[(j or near)[0]]))
    print('parts', dict(zip(*np.unique(out, return_counts=True)))); return np.array([ids[x] for x in out])
import inspect
src = inspect.getsource(t.transfer); a_ = 'lod_piece = piece_of_point[unique_index[nearest]]'; assert src.count(a_) == 1; t.PART = part_of; exec(src.replace(a_, 'lod_piece = PART(lod_positions[corners].astype(float))'), t.__dict__)
t.pieces = pieces; read = t.read_glb
def read_glb(path):
    d, b = read(path); b = bytearray(b); node = next(n for n in d['nodes'] if n.get('name') == sys.argv[2] and 'mesh' in n)
    for p in d['meshes'][node['mesh']]['primitives']:
        f = t.source_faces(d, b, p); keep = ~HIDE[tree.query(t.floats(d, b, p['attributes']['POSITION'])[f].mean(1))[1]]; x = f[keep].astype('<u4').tobytes(); b.extend(b'\0' * (-len(b) % 4)); d['bufferViews'].append(dict(buffer=0, byteOffset=len(b), byteLength=len(x))); b.extend(x); d['accessors'].append(dict(bufferView=len(d['bufferViews']) - 1, componentType=5125, count=int(keep.sum()) * 3, type='SCALAR')); p['indices'] = len(d['accessors']) - 1; print('SOURCE triangles', len(f), '->', int(keep.sum()))
    return d, bytes(b)
t.read_glb = read_glb
if __name__ == '__main__': t.main()
