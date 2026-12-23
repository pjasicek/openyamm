"""thigh.py [clips.npz] [rig.npz] [clip ...]: how deep (mm) the legs lie inside the trunk on every frame of every clip. The trunk is two solids: the vest closed by a cap over its
hem, and the belt ring. Tested are the trouser vertices that lie below the belt in the rest pose. Also: how far (mm) thigh skin stands in front of the belt, measured upwards from
the belt's lower edge, and the bend of the thigh against the pelvis. Prints one line per clip."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from pathlib import Path; import numpy as np; import geo; from geo import P, NM, ix, PV, T, PF, V, sdist
a = [x for x in sys.argv[1:]]; f = [x for x in a if x.endswith('.npz')]; C = np.load(f[0] if f else P / 'work/clips.npz')
if len(f) > 1: q = np.load(f[1]); geo.V, geo.W, geo.BR, geo.Bp = q['v'], q['w'], q['R'], q['pos']
want = [x for x in a if not x.endswith('.npz')] or list(dict.fromkeys(k.split('|')[0] for k in C.files)); W, BR, Bp = geo.W, geo.BR, geo.Bp
VT = T[PF == 'Vest']; BT = T[(PF == 'Belt')]; e = {}
for t in VT:
    for i in range(3): e[(t[i], t[i - 1])] = 1
rim = {b: a_ for a_, b in e if (b, a_) not in e}; loops = []; left = set(rim)
while left:
    s = left.pop(); l = [s]
    while rim.get(l[-1]) in left: l.append(rim[l[-1]]); left.discard(l[-1])
    loops.append(l)
hem = min(loops, key=lambda l: V[l][:, 2].mean()) if loops else []
if len(hem) < 8: hv = np.unique(VT); hv = hv[V[hv][:, 2] < V[hv][:, 2].min() + .012]; hem = hv[np.argsort(np.arctan2(V[hv][:, 1], V[hv][:, 0]))].tolist()
lo = V[np.unique(BT)][:, 2].min(); LEG = np.flatnonzero((PV == 'Trousers') & (V[:, 2] < lo) & (V[:, 2] > .60))
def inside(p, X, F):
    """Winding number of closed or nearly closed surface F round each point."""
    A, B, D = (X[F[:, k]][None] - p[:, None] for k in range(3)); la, lb, ld = (np.linalg.norm(q, axis=2) for q in (A, B, D)); n = (A * np.cross(B, D)).sum(2); m = la * lb * ld + (A * B).sum(2) * ld + (B * D).sum(2) * la + (D * A).sum(2) * lb; return np.abs(np.arctan2(n, m).sum(1) / (2 * np.pi)) > .5
def depth(x):
    """Per LEG vertex: how deep in the vest solid or the belt, metres."""
    X = np.concatenate([x, x[hem].mean(0)[None]]); cap = np.array([[hem[i], hem[i - 1], len(x)] for i in range(len(hem))]); n = np.cross(X[cap[:, 1]] - X[cap[:, 0]], X[cap[:, 2]] - X[cap[:, 0]]).sum(0); u = x[hem].mean(0) - x[np.unique(BT)].mean(0)
    vf = np.concatenate([VT, cap]); vf2 = np.concatenate([VT, cap[:, ::-1]]); p = x[LEG]; o = np.zeros(len(LEG)); c = np.concatenate([X[np.unique(VT)].mean(0)[None]]); vf = vf if inside(c, X, vf)[0] else vf2
    for F in (vf, BT): i = inside(p, X, F); d, _ = sdist(p, X, F, .25); o = np.maximum(o, np.where(i, np.abs(d), 0))
    return o
def over(x, Q, o):
    """Thigh skin outside belt and vest but in front of the belt: height above the belt's lower edge in the pelvis' axes."""
    l = (x - o) @ Q; r = (V - Bp[ix['B_Pelvis']]); bv = np.unique(BT); b = r[bv]; p = l[LEG]; z0 = b[:, 2].min(); an = np.arctan2(b[:, 1], b[:, 0]); out = 0.
    for q in p[(p[:, 2] > z0) & (p[:, 1] < 0)]:
        k = np.abs((an - np.arctan2(q[1], q[0]) + np.pi) % (2 * np.pi) - np.pi) < .22
        if k.any() and np.hypot(*q[:2]) > np.hypot(b[k, 0], b[k, 1]).max(): out = max(out, q[2] - z0)
    return out
if __name__ == '__main__':
    print('rest', round(depth(V).max() * 1000, 1), 'mm; hem', len(hem), 'vertices, legs', len(LEG)); tot = 0
    for k in want:
        R, p = C[k + '|R'], C[k + '|p']; B, _ = geo.skin(R, p) if len(f) < 2 else (np.einsum('vj,njab,vb->nva', W, R @ BR.transpose(0, 2, 1), geo.V, optimize=True) + np.einsum('vj,nja->nva', W, p - np.einsum('njab,jb->nja', R @ BR.transpose(0, 2, 1), Bp), optimize=True), None); D = np.array([depth(b) for b in B]) * 1000; m = D.max(1); Q = R[:, ix['B_Pelvis']] @ BR[ix['B_Pelvis']].T
        ov = np.array([over(b, q, o) for b, q, o in zip(B, Q, p[:, ix['B_Pelvis']])]) * 1000; fl = []
        for s in 'LR': d = p[:, ix[f'B_{s}_Calf']] - p[:, ix[f'B_{s}_Thigh']]; d = np.einsum('fji,fj->fi', Q, d); fl.append(np.degrees(np.arctan2(-d[:, 1], -d[:, 2])).max())
        w = LEG[D[m.argmax()].argmax()]; print(f'{k:9s} deepest {m.max():5.1f} mm at {m.argmax() / 30:.2f} s ({"left" if V[w, 0] > 0 else "right"}), mean of frames {m.mean():5.1f}, vertices inside {(D > 3).sum(1).max():3d} | in front of the belt {ov.max():4.0f} mm at {ov.argmax() / 30:.2f} s | thigh bend L {fl[0]:.0f} R {fl[1]:.0f}')
