"""lod_repair_claude/scripts/transfer_textures.py (same arguments). In LOD2 and LOD3 a texel reads only triangles of its own part (a lining made of its outer cloth reads the skirt's lining); face and eyes are one part, all hair with
the scalp under it another; and of these only triangles that can be seen from outside (rendered from 90 directions): the reduced face took the insides of the lids otherwise, the hair the dark hidden sides of its locks."""
import inspect, sys; from pathlib import Path; import numpy as np; from PIL import Image; from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
import transfer_textures as t, build_far as B
argv = sys.argv
LITS = ('Hair_back', 'Hair_fringe', 'Hair_lock.L', 'Hair_lock.R', 'Skin'); names = sorted(set(B.fp)); ids = {n: i for i, n in enumerate(names)}; key = lambda p: [tuple(x) for x in np.round(p, 4).tolist()]; at = {}
for tri, n in zip(B.g['f'], B.fp):
    for k in key(B.V[tri]): at.setdefault(k, set()).add(n)
h = np.load(P / 'work/geo_Head.npz')
import fast; hc = cKDTree(h['v'][h['f']].mean(1) @ B.C.T); hn = np.array([str(x) for x in B.g['parts']] + ['Scalp'])[h['part']]; gv, gf = B.g['v'], B.g['f']
GROUP = {'Eye.L': 'Skin', 'Eye.R': 'Skin', **{n: 'Hair_back' for n in LITS[1:4]}}; gid = np.array([ids[GROUP.get(x, x)] for x in names])
hide = np.zeros(len(h['f']), bool)
for parts in (['Skin', 'Eye.L', 'Eye.R'], list(LITS[:4])):
    k, sh = B.shown(parts); sh = np.maximum(sh, B.shown(parts, 1200, (np.array([0, -.03, 1.63]), .34))[1]) if parts[0] == 'Skin' else sh; own_ = np.isin(hn, parts + (['Scalp'] if parts[0] == 'Skin' else [])); tr = cKDTree(np.c_[gv[gf[k]].mean(1), .02 * np.cross(gv[gf[k]][:, 1] - gv[gf[k]][:, 0], gv[gf[k]][:, 2] - gv[gf[k]][:, 0]) / np.maximum(np.linalg.norm(np.cross(gv[gf[k]][:, 1] - gv[gf[k]][:, 0], gv[gf[k]][:, 2] - gv[gf[k]][:, 0]), axis=1), 1e-12)[:, None]])
    T_ = h['v'][h['f'][own_]]; n_ = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); n_ /= np.maximum(np.linalg.norm(n_, axis=1), 1e-12)[:, None]; hide[own_] = sh[tr.query(np.c_[T_.mean(1), .02 * n_])[1]] < .5; print('left out', parts[0], int(hide[own_].sum()), 'of', int(own_.sum()))
tex = np.asarray(Image.open(P / 'work/maps/m428_head_basecolor.png').convert('L'), float); huv = h['uv'].reshape(-1, 3, 2).mean(1); hl = tex[np.clip(((1 - huv[:, 1]) * tex.shape[0]).astype(int), 0, tex.shape[0] - 1), np.clip((huv[:, 0] * tex.shape[0]).astype(int), 0, tex.shape[0] - 1)]; hm = np.isin(hn, LITS[:4]); hide |= hm & (hl < .72 * np.median(hl[hm])); print('hair left out, dark ones too', int((hide & hm).sum()), 'of', int(hm.sum()))
bo = np.load(P / 'work/geo_Body.npz'); ao = np.asarray(Image.open(P / 'work/Body_ao.png').convert('L'), float) / 255; buv = bo['uv'].reshape(-1, 3, 2).mean(1); bn = np.array([str(x) for x in B.g['parts']] + ['Scalp'])[bo['part']]; dark = ao[np.clip(((1 - buv[:, 1]) * ao.shape[0]).astype(int), 0, ao.shape[0] - 1), np.clip((buv[:, 0] * ao.shape[0]).astype(int), 0, ao.shape[0] - 1)] < .4
hideb = dark & np.array([x.startswith(('Armband', 'Flounce', 'Sleeve', 'Bodice', 'Belt')) for x in bn]) & ~np.char.endswith(bn, '_in'); print('dark rims left out', int(hideb.sum())); bc = cKDTree(np.c_[bo['v'][bo['f']].mean(1) @ B.C.T, .02 * bo['n'].reshape(-1, 3, 3).mean(1) @ B.C.T])
NF = [0]; HEADSET = [False]
def seen(p, f):
    """triangles to read; for the head the whole set follows behind (piece -1, used by front() only)"""
    HEADSET[0] = len(f) == len(h['f'])
    if HEADSET[0]: d, i = hc.query(p[f].mean(1)); assert d.max() < 1e-4; r = f[~hide[i]]; NF[0] = len(r); return np.concatenate([r, f])
    x = p[f]; n = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; d, i = bc.query(np.c_[x.mean(1), .02 * n]); r = f[~hideb[i]]; NF[0] = len(r); return r
def front(point, normal, face, w, p0, f0):
    """The face from its front: what an eye straight ahead sees on LOD0 at the same place, whatever the coarse lids and eyeballs do in depth."""
    if not HEADSET[0]: return face, w
    if not hasattr(front, 'map'):
        full = f0[NF[0]:]; res, x0, y0, s = 2048, -.075, 1.735, 2048 / .20; q = p0[full]; X = np.stack([(q[..., 0] - x0) * s, (y0 - q[..., 1]) * s, -q[..., 2]], -1).astype('f4'); t_ = np.ascontiguousarray(X[:, [0, 2, 1]].reshape(-1, 9)); z = np.full(res * res, 1e9, 'f4'); im = np.zeros((res * res, 3), 'f4'); idb = np.full(res * res, -1, 'i4'); o = np.ones((len(full), 9), 'f4'); o3 = np.ones((len(full), 3), 'f4'); L = np.ones(9, 'f4')
        fast.C.raster(len(full), fast.pf(t_), fast.pf(o), fast.pf(o3), res, res, fast.pf(z), fast.pf(im), fast.pi(idb), fast.pf(L), 1); lab = B.label(p0.astype(float), full); idb = idb.reshape(res, res); idb[(idb >= 0) & ~np.isin(lab, ['Skin', 'Eye.L', 'Eye.R'])[np.maximum(idb, 0)]] = -1; front.map = idb; print('front view of the face:', round(float((idb >= 0).mean()), 2), 'filled')
        front.x = X[..., :2]
        hair = np.isin(lab, LITS[:4]); print('hair in front', int(hair.sum()))
    res, x0, y0, s = 2048, -.075, 1.735, 2048 / .20; px = np.stack([(point[:, 0] - x0) * s, (y0 - point[:, 1]) * s], 1); k = (np.abs(point[:, 0]) < .062) & (point[:, 1] > 1.565) & (point[:, 1] < 1.72) & (point[:, 2] > .05) & (normal[:, 2] > .05) & SKINPIECE[0]
    ij = np.clip(px.astype(int), 0, res - 1); hit = front.map[ij[:, 1], ij[:, 0]]; k &= hit >= 0; t3 = front.x[np.maximum(hit, 0)]; a, e1, e2, d = t3[:, 0], t3[:, 1] - t3[:, 0], t3[:, 2] - t3[:, 0], px - t3[:, 0]; D = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; D = np.where(np.abs(D) < 1e-6, 1e-6, D); u = (d[:, 0] * e2[:, 1] - d[:, 1] * e2[:, 0]) / D; v = (e1[:, 0] * d[:, 1] - e1[:, 1] * d[:, 0]) / D; wf = np.clip(np.stack([1 - u - v, u, v], 1), 0, 1); wf /= wf.sum(1, keepdims=True)
    return np.where(k, hit + NF[0], face), np.where(k[:, None], wf, w)
SKINPIECE = [None]
def own(p, f):
    lab = B.label(p.astype(float), f); r = gid[np.array([ids[x] for x in lab])]
    if HEADSET[0]: r[NF[0]:] = -1
    return r, None
def part_of(q):
    out = np.zeros(len(q), int); c = q.mean(1); n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; d, i = B.ft.query(c, k=200); lost = 0
    for k in range(len(q)):
        s = set.intersection(*[at.get(x, set()) for x in key(q[k])]); s = s or set(B.fp[i[k][:1]]); lost += not s; j = [m for m in i[k] if B.fp[m] in s and B.FN[m] @ n[k] > 0] or [m for m in i[k] if B.fp[m] in s]; m = next((m for m in i[k] if B.fp[m] in s), i[k][0]); out[k] = ids[B.TWIN[B.fp[m]] if B.fp[m] in B.TWIN and B.FN[m] @ n[k] < -.3 else B.fp[j[0]] if j else sorted(s)[0]]
    out = gid[out]; print('far parts', dict(zip(*np.unique(np.array(names)[out], return_counts=True)))); return out
src = inspect.getsource(t.transfer)
for a, b in (('face_id_map(uv0, f0, PARAM', 'face_id_map(uv0, f0[:NF[0]], PARAM'), ('        corner = f0[face]\n', '        SKINPIECE[0] = lod_piece[t] == SKINID\n        face, w = FRONT(point, normal, face, w, p0, f0); normal_face, normal_w = FRONT(point, normal, normal_face, normal_w, p0, f0)\n        corner = f0[face]\n'), ('            ok = found >= 0\n', '            ok = (found >= 0) & np.isin(lod_piece[t], CLOTH) & (piece_of_face[np.maximum(found, 0)] == lod_piece[t])\n'), ('f0 = source_faces(doc, binary, lod0_primitive)', 'f0 = SEEN(p0, source_faces(doc, binary, lod0_primitive))'), ('pieces(p0, f0)', 'OWN(p0, f0)'), ('lod_piece = piece_of_point[unique_index[nearest]]', 'lod_piece = PART(lod_positions[corners].astype(float))')): assert src.count(a) == 1, a; src = src.replace(a, b)
t.SEEN, t.OWN, t.PART, t.CANDIDATES = seen, own, part_of, 96; t.CLOTH = [ids[x] for x in ('Overskirt', 'Overskirt_in', 'Underskirt', 'Underskirt_in')]; t.NF, t.FRONT, t.SKINPIECE, t.SKINID = NF, front, SKINPIECE, ids['Skin']; exec(src, t.__dict__); 
for lod in '23': sys.argv = argv[:4] + [lod]; t.main()
