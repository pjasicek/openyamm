"""far_sink.py <export.glb>: in LOD2 and LOD3 what lies under a garment (skin under blouse and sleeves, sleeve under the arm band, cloth under the belt) goes 16 mm inwards, or it comes through the coarse cloth. In place, positions only."""
import json, struct, sys; from pathlib import Path; import numpy as np; from scipy.spatial import cKDTree; import fast
P = Path(__file__).resolve().parents[1]; F = Path(sys.argv[1]); b = F.read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); B = bytearray(b[28 + n:]); o = 28 + n
g = np.load(P / 'work/rig.npz'); N = [str(x) for x in g['parts']]; fp = np.array(N)[g['part'][g['f'][:, 0]]]; V, f = g['v'], g['f']; res = 1600; best = np.zeros(len(f)); from itertools import product
for (at, size), el in product(((np.array([0, 0, 1.28]), .88), (np.array([0, 0, .52]), 1.2)), (-35, -10, 15, 40, 65)):
    for az in range(0, 360, 20):
        r, u, w = fast.view_axes(az, el); q = V - at; s = res / size; X = np.c_[res / 2 + q @ r * s, res / 2 - q @ u * s, -(q @ w)].astype('f4'); t = np.ascontiguousarray(X[f[:, [0, 2, 1]]].reshape(-1, 9)); z = np.full(res * res, 1e9, 'f4'); im = np.zeros((res * res, 3), 'f4'); idb = np.full(res * res, -1, 'i4')
        fast.C.raster(len(f), fast.pf(t), fast.pf(np.ones((len(f), 9), 'f4')), fast.pf(np.ones((len(f), 3), 'f4')), res, res, fast.pf(z), fast.pf(im), fast.pi(idb), fast.pf(np.ones(9, 'f4')), 1); best = np.maximum(best, np.bincount(idb[idb >= 0], minlength=len(f)))
pos, inv = np.unique(np.round(V, 5), axis=0, return_inverse=True); inv = inv.ravel(); deep = np.zeros(len(V), bool)
for p in ('Skin', 'Sleeve.L', 'Sleeve.R', 'Chemise', 'Bodice', 'Overskirt', 'Underskirt'):
    k = fp == p; bad = np.zeros(len(pos)); np.maximum.at(bad, inv[f[k]].ravel(), np.repeat(best[k] > 12, 3)); m = np.array(N)[g['part']] == p; deep |= m & (bad[inv] == 0) & (V[:, 2] > (.10 if p == 'Underskirt' else .88)) & (V[:, 2] < 1.50)
nh = g['nh']; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); T = cKDTree(V @ C.T); sh = (np.where(deep[:, None], -.016 * nh, 0)) @ C.T; band = np.zeros_like(V)      # the sleeve cut two notches into LOD3's bands: they go 10 mm outwards
for p in ('Armband.L', 'Armband.R'): k = np.array(N)[g['part']] == p; r_ = V[k].reshape(-1, 16, 3); r_ = r_ - r_.mean(1, keepdims=True); band[k] = (.010 * r_ / np.linalg.norm(r_, axis=2, keepdims=True)).reshape(-1, 3)
band = band @ C.T
for m in d['meshes']:
    if m['name'] not in ('M428_LOD2', 'M428_LOD3'): continue
    for q in m['primitives']:
        a = d['accessors'][q['attributes']['POSITION']]; w = d['bufferViews'][a['bufferView']]; st = w.get('byteStride', 12); o_ = w.get('byteOffset', 0) + a.get('byteOffset', 0); X = np.ndarray((a['count'], 3), '<f4', B, o_, (st, 4)); D, i = T.query(X, k=1); assert D.max() < 1e-4
        same = T.query_ball_point(X, 2e-5); mv = np.array([sh[j].sum(0) / max(1, int(deep[j].sum())) if deep[j].all() else np.zeros(3) for j in same]); mv += (m['name'][-1] == '3') * band[T.query(X)[1]]; X += mv; print(m['name'], 'vertices moved in', int((np.abs(mv).sum(1) > 0).sum()), 'of', a['count']); a['min'], a['max'] = X.min(0).tolist(), X.max(0).tolist()
j = json.dumps(d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); F.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x004E4942) + bytes(B))
