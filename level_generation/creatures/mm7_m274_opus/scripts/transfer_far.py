"""lod_repair_claude/scripts/transfer_textures.py (same arguments). In LOD2 and LOD3 a texel reads only triangles of its own part (a lining made of its turned outer cloth reads the lining), and on hair, beard and skin only
those that light reaches (work/Head_ao.png): the reduced beard took the dark hidden sides of its locks."""
import inspect, sys; from pathlib import Path; import numpy as np; from PIL import Image; from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
import transfer_textures as t, build_far as B
import os
argv = sys.argv
names = sorted(set(B.fp)); ids = {n: i for i, n in enumerate(names)}; key = lambda p: [tuple(x) for x in np.round(p, 4).tolist()]; at = {}
for tri, n in zip(B.g['f'], B.fp):
    for k in key(B.V[tri]): at.setdefault(k, set()).add(n)
h = np.load(P / 'work/geo_Head.npz'); ao = np.asarray(Image.open(P / 'work/Head_ao.png').convert('L'), float) / 255; uv = (h['uv'][:, None] * np.array([[4, 1, 1], [1, 4, 1], [1, 1, 4], [2, 2, 2]])[None, :, :, None] / 6).sum(2); s = ao.shape[0]
flip = lambda y: 1 - y if FLIP else y
FLIP = False; lit = ao[np.clip((uv[..., 1] * s).astype(int), 0, s - 1), np.clip((uv[..., 0] * s).astype(int), 0, s - 1)].mean(1); hc = cKDTree(h['v'][h['f']].mean(1) @ B.C.T); hn = np.array([str(x) for x in B.g['parts']])[h['part']]; hx = h['v'][h['f']].mean(1) @ B.C.T; face = (hn == 'Skin') & (hx[:, 2] > B.FRONT) & (hx[:, 1] > 1.6) & (hx[:, 1] < 1.8); hide = (lit < .3) & np.isin(hn, ('Hair', 'Beard', 'Skin')) & ~face      # the eye sockets are dark and seen: without them they read the brows
for n in ('Hair', 'Beard', 'Skin'): print('left out', n, int((hide & (hn == n)).sum()), 'of', int((hn == n).sum()))
def seen(p, f):
    if len(f) != len(h['f']): return f
    d, i = hc.query(p[f].mean(1)); assert d.max() < 1e-4; return f[~hide[i]]
def own(p, f):
    lab = B.label(p.astype(float), f); return np.array([ids[x] for x in lab]), None
def part_of(q):
    out = np.zeros(len(q), int); c = q.mean(1); n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; d, i = B.ft.query(c, k=200); lost = 0
    for k in range(len(q)):
        s = set.intersection(*[at.get(x, set()) for x in key(q[k])]); s = s or set(B.fp[i[k][:1]]); lost += not s; j = [m for m in i[k] if B.fp[m] in s and B.FN[m] @ n[k] > 0] or [m for m in i[k] if B.fp[m] in s]; m = next((m for m in i[k] if B.fp[m] in s), i[k][0]); out[k] = ids[B.TWIN[B.fp[m]] if B.fp[m] in B.TWIN and B.FN[m] @ n[k] < -.3 else B.fp[j[0]] if j else sorted(s)[0]]
    print('parts', dict(zip(*np.unique(np.array(names)[out], return_counts=True)))); return out
src = inspect.getsource(t.transfer)
for a, b in (('f0 = source_faces(doc, binary, lod0_primitive)', 'f0 = SEEN(p0, source_faces(doc, binary, lod0_primitive))'), ('pieces(p0, f0)', 'OWN(p0, f0)'), ('lod_piece = piece_of_point[unique_index[nearest]]', 'lod_piece = PART(lod_positions[corners].astype(float))')): assert src.count(a) == 1, a; src = src.replace(a, b)
t.SEEN, t.OWN, t.PART, t.CANDIDATES = seen, own, part_of, 48; exec(src, t.__dict__); 
for level in '3' if os.environ.get('ONLY3') else '23': sys.argv = argv[:4] + [level]; t.main()
