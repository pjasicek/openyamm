"""solid.py: which pieces of him run into each other. Pieces are groups of parts; hits(a, b, X) counts the edges of either that pass through a face of the other and says how deep (mm: how far the nearer end of the edge lies behind that face)."""
import json
import motion; from motion import *
PN = np.array(PARTS)[part]; FN = PN[FC[:, 0]]; starts = lambda n, *k: np.array([x.startswith(k) for x in n])
hand_ = lambda s: [f'Hand.plate.{s}'] + [n for n in PARTS if n.startswith('Finger.') and n.endswith('.' + s)]
GROUP = {'helmet': ['Helm.bowl', 'Helm.spike', 'Rim.helm'], 'skull': ['Skull', 'Teeth.up'], 'jaw': ['Jaw', 'Teeth.low'], 'collar': ['Rim.neck'], 'plate': ['Cuirass.plate', 'Cuirass.lip', 'Rim.arm.L', 'Rim.arm.R', 'Rim.waist'], 'neck': ['Bone.neck']}
for s in 'LR': GROUP |= {'humerus' + s: ['Bone.humerus.' + s], 'fore' + s: [f'Bone.ulna.{s}', f'Bone.radius.{s}', f'Cuff.plate.{s}', f'Rim.cuff.{s}'], 'hand' + s: hand_(s), 'boot' + s: [f'Boot.{s}', f'Rim.boot.{s}'], 'shin' + s: [f'Bone.tibia.{s}', f'Bone.fibula.{s}'], 'thigh' + s: [f'Bone.femur.{s}'], 'cap' + s: [f'Bone.patella.{s}'], 'cords' + s: [f'Sinew.knee.{s}']}
def prop(which, pre='', dx=0.):                            # vertices (joint frame) and triangles of sword or arrow
    q = np.load(P / f'work/frozen/geo_{which}.npz'); pn = np.array([str(x) for x in np.load(P / f'work/frozen/props_{which}.npz')['parts']])[q['part']]; f = q['f'][np.array([x.startswith(pre) for x in pn])]; u, i = np.unique(f, return_inverse=True); v = q['v'][u] - [dx, 0, 0]; return np.c_[v[:, 0], v[:, 2], -v[:, 1]], i.reshape(-1, 3), pn[np.array([x.startswith(pre) for x in pn])]
PROPS = {'arrow': ('Arrows', *prop('Arrows', 'High.')[:2]), 'arrowF': ('ArrowsFlank', *prop('Arrows', 'Flank.', 1.)[:2])}
def edges(F): e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); return np.unique(e, axis=0)
MESH = {}
for k, ps in GROUP.items(): f = FC[np.isin(FN, ps)]; u, i = np.unique(f, return_inverse=True); i = i.reshape(-1, 3); MESH[k] = (u, i, edges(i))
for k, (j, v, f) in PROPS.items(): MESH[k] = (None, f, edges(f))
def places(k, A, R, p):                                    # vertices of piece k in one frame: A skinned body (all vertices), R, p joints
    u = MESH[k][0]; return A[u] if u is not None else PROPS[k][1] @ R[ix[PROPS[k][0]]].T + p[ix[PROPS[k][0]]]
def through(xa, ea, xb, fb):
    lo, hi = xb.min(0), xb.max(0); a, b = xa[ea[:, 0]], xa[ea[:, 1]]; k = (np.maximum(a, b) > lo).all(1) & (np.minimum(a, b) < hi).all(1)
    if not k.any(): return 0, 0., None
    a, b = a[k], b[k]; T = xb[fb]; la, ha = np.minimum(a, b).min(0), np.maximum(a, b).max(0); m = (T.max(1) > la).all(1) & (T.min(1) < ha).all(1); T = T[m]
    if not len(T): return 0, 0., None
    d = b - a; e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; h = np.cross(d[:, None], e2[None]); q = (e1[None] * h).sum(2); q = np.where(abs(q) < 1e-14, 1e-14, q); s = a[:, None] - T[None, :, 0]; u = (s * h).sum(2) / q; c = np.cross(s, e1[None]); v = (c * d[:, None]).sum(2) / q; t = (c * e2[None]).sum(2) / q
    ok = (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0) & (t < 1)
    if not ok.any(): return 0, 0., None
    n = unit(np.cross(e1, e2)); w = np.abs(d @ n.T) * np.minimum(t, 1 - t); w = np.where(ok, w, 0); i = np.unravel_index(w.argmax(), w.shape); return int(ok.sum()), float(w.max() * 1000), a[i[0]] + d[i[0]] * t[i]
def hits(ka, kb, A, R, p):
    xa, xb = places(ka, A, R, p), places(kb, A, R, p)
    if (xa.min(0) > xb.max(0)).any() or (xb.min(0) > xa.max(0)).any(): return 0, 0.
    r1, r2 = through(xa, MESH[ka][2], xb, MESH[kb][1]), through(xb, MESH[kb][2], xa, MESH[ka][1]); return r1[0] + r2[0], max(r1[1], r2[1])
