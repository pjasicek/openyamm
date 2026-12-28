"""motion.py [glb]: what trace.py, arm_in_body.py, cloth_motion.py and the stretch and stance tests ask, for every clip, read from the exported GLB (their shared versions hold the names of other models).
in = skin points of one part under the skin of another (more than 4 mm), depth in cm. slide = travel of the ball of a planted foot against the floor. rev = share of the points of tail or beard that turn back within one frame at speed."""
import sys
from oldglb import *
from scipy.spatial import cKDTree
from pathlib import Path
P = Path(__file__).resolve().parents[1]; G = Glb(sys.argv[1] if len(sys.argv) > 1 else P / 'export/clay.glb'); nm = [G.N[i]['name'] for i in G.sk['joints']]; own = np.array(nm)[G.J[np.arange(len(G.V)), G.W.argmax(1)]]; F = G.F; has = lambda *k: np.array([any(x in o for x in k) for o in own])
g = np.load(P / 'work/rig.npz'); pn = [str(x) for x in g['parts']]; pt = g['part']; skin = None
Y0 = np.stack([G.V[:, 0], -G.V[:, 2], G.V[:, 1]], -1); near, q = cKDTree(g['v']).query(Y0); part = np.array(pn)[pt[q]]; sk = part == 'Skin'
SETS = {'arm in trunk': (has('_L_Forearm', '_R_Forearm', '_L_Hand', '_R_Hand', 'Finger') , sk & has('Spine', 'Pelvis')), 'arm in head': (has('Forearm', 'Hand', 'Finger'), sk & has('B_Head', 'B_Jaw', 'B_Neck')), 'arm in legs': (has('Forearm', 'Hand', 'Finger'), sk & has('Thigh', 'Calf')), 'tail in legs': (has('Tail') & ~has('B_Tail1'), sk & has('Thigh', 'Calf', 'Foot', 'Toe0')), 'tail in trunk': (has(*[f'B_Tail{i}' for i in (4, 5, 6, 7, 8, 9, 10)]), sk & has('Spine', 'Pelvis')), 'beard in body': (part == 'Goatee', sk & has('Spine', 'Neck', 'Clavicle')), 'leg in leg': (sk & has('_L_Calf', '_L_Foot', '_L_Toe0'), sk & has('_R_Calf', '_R_Foot', '_R_Toe0')), 'spike in head': (np.array([x.startswith(('Spine', 'ShoulderSpike', 'Shoulder')) for x in part]), sk & has('B_Head', 'B_Neck'))}
def under(X, a, b):
    f = F[b[F].all(1)]; t = X[f]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); c = t.mean(1); d, i = cKDTree(c).query(X[a], 6); s = ((X[a][:, None] - c[i]) * n[i]).sum(2); deep = np.where((s < 0).all(1) & (d[:, 0] < .07), -s.max(1), 0); return deep
edges = np.unique(np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); edges = edges[sk[edges].all(1)]; L0 = np.linalg.norm(Y0[edges[:, 0]] - Y0[edges[:, 1]], axis=1); sho = has('Clavicle', 'UpperArm')[edges].any(1) & (L0 > .008); print('parts', sorted(set(part))[:60], 'match mm', round(float(near.max() * 1000), 2))
for c in G.clips:
    T = G.dur(c); n = round(T * 30) + 1; Xs, Js = [], []
    for k in range(n): x, _, j = G.verts(c, k / 30); Xs.append(x); Js.append(j)
    X = np.array(Xs); st = 3 if c in ('Standing', 'Dead') else 1; o = []
    for lab, (a, b) in SETS.items():
        r = [(under(X[k], a, b), k) for k in range(0, n, st)]; m = max(((d > .004).sum(), d.max(), k) for d, k in r)
        if m[0] > 0: o.append(f'{lab}: {m[0]} pts {m[1] * 100:.1f} cm at {m[2]}')
    e = np.linalg.norm(X[:, edges[:, 0]] - X[:, edges[:, 1]], axis=2) / L0; w = np.unravel_index(np.where(sho, e, 0).argmax(), e.shape); w2 = np.unravel_index(np.where(L0 > .008, e, 0).argmax(), e.shape)
    print(f'{c:9s} {n} frames | shoulder edge x{e[w]:.2f} at {w[0]}, any edge x{e[w2]:.2f} at {w2[0]} ({own[edges[w2[1], 0]]}) | ' + ' | '.join(o or ['nothing inside another part']))
    if c in ('Standing', 'Attack', 'Cast', 'Hit', 'Fidget'):
        s = []
        for q in 'LR': b = np.flatnonzero(sk & (own == f'B_{q}_Toe0')); b = b[X[0][b, 2].argsort()[:30]]; m = X[:, b].mean(1); s.append(f'{q} {np.linalg.norm(m - m[0], axis=1).max() * 1000:.1f}')
        print('          planted feet slide mm:', ', '.join(s))
    V = np.diff(X, axis=0) * 1000
    for lab, s in (('tail', has('Tail')), ('beard', part == 'Goatee')):
        v = V[:, s]; sp = np.linalg.norm(v, axis=2)
        if n > 3: rv = (((v[1:] * v[:-1]).sum(2) < -.3 * sp[1:] * sp[:-1]) & (np.minimum(sp[1:], sp[:-1]) > 4)).mean(1) * 100; print(f'          {lab}: fastest {sp.max():.0f} mm per frame at {np.unravel_index(sp.argmax(), sp.shape)[0]}, median {np.median(sp):.0f}, rev max {rv.max():.0f} %')
