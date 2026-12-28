"""The tight left fist: solves the turns of all finger joints from the bind pose, in the frame of the hand, and writes them to work/claude/fist.json (pose.py blends to them when the hand closes). fist.py [picture]
Fingers: the first bone 80 degrees over the knuckle, the second straight back, the third rolls in until the finger tip rests in the palm. Thumb: its pad lies across the second bones of fore and middle finger. Skin may press 3 mm into skin."""
import sys, json
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from pose import *
from scipy.spatial import cKDTree
from scipy.optimize import minimize
K = 'B_L_'; b0 = bind[K + 'Hand']; ks = list(bind); s = np.flatnonzero(N == 'PalmL'); lo = s[0]; v0 = V[s] - b0; f = F[np.isin(F, s).all(1)] - lo; w = np.zeros((len(s), 16)); jn = [K + 'Hand'] + [f'{K}Finger{i}{j}' for i in range(5) for j in range(3)]
for c in range(4):
    for r, (j, x) in enumerate(zip(J[s][:, c], W[s][:, c])): w[r, jn.index(ks[j]) if ks[j] in jn else 0] += x
p0 = a([bind[k] - b0 for k in jn]); own = w.argmax(1); bar = a([(i, j, 5 - i - j) for i in range(6) for j in range(6 - i)]) / 5; rv = lambda r: Rotation.from_rotvec(r).as_matrix()
def fk(R):
    """R: {(finger, joint): matrix} in the parent's frame -> skinned points"""
    M = [np.eye(4)] * 16; M = [tr(p0[0])] + [None] * 15
    for i in range(5):
        for j in range(3): k = 1 + 3 * i + j; q = 0 if j == 0 else k - 1; M[k] = M[q] @ tr(p0[k] - p0[q], R.get((i, j), I))
    Z = a([m @ tr(-p) for m, p in zip(M, p0)]); return np.einsum('vk,kab,vb->va', w, Z[:, :3], np.c_[v0, np.ones(len(v0))]), M
own_f = np.where((own[f] == own[f][:, :1]).all(1), own[f][:, 0], own[f].max(1))      # a triangle belongs to its outermost bone
def cloud(v, sel): T = v[f[sel]]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; return np.einsum('bk,fkc->fbc', bar, T).reshape(-1, 3), np.repeat(n, len(bar), 0)
def depth(x, y, ny): d, i = cKDTree(y).query(x); return ((x - y[i]) * ny[i]).sum(1) * np.where(d < 14, 1, 0) + np.where(d < 14, 0, d)
if np.linalg.det(v0[f] - v0.mean(0)).sum() < 0: f = f[:, ::-1]
ang = lambda d: np.degrees(np.arctan2(-d[0], d[1]))      # 0 along the hand, 90 into the palm, 180 back
v, M = fk({}); tipv = [v0[np.flatnonzero(own == 3 * i + 3)][np.argmax(np.linalg.norm(v0[own == 3 * i + 3] - p0[3 * i + 3], axis=1))] for i in range(5)]; base = {}
for i in range(1, 5): q = [p0[3 * i + 1], p0[3 * i + 2], p0[3 * i + 3], tipv[i]]; base[i] = [ang(q[k + 1] - q[k]) for k in range(3)]
print('bind angles', {i: np.round(b).tolist() for i, b in base.items()}); palm = np.isin(own_f, (0, 4, 7, 10, 13)) ; R = {}
WANT = {1: (86, 178), 2: (84, 174), 3: (86, 174), 4: (88, 172)}      # first and second bone; the third is searched: as far in as the palm lets it
for i in range(1, 5):
    best = None; a1, a2 = WANT[i]
    for a3 in range(a2 + 4, a2 + 80, 4):
        t = (np.diff(np.r_[0, a([a1, a2, a3]) - base[i]]) + 180) % 360 - 180; r = {(i, j): rz(x) for j, x in enumerate(t)}; v, _ = fk(r); d = depth(cloud(v, own_f == 3 * i + 3)[0], *cloud(v, own_f == 0)).min(); c = abs(d + 8) + .02 * abs(a3 - a2 - 45)
        if best is None or c < best[0]: best = (c, t, (a1, a2, a3), d)
    R.update({(i, j): rz(x) for j, x in enumerate(best[1])}); _, M = fk(R); d = (M[3 * i + 3][:3, :3] @ (tipv[i] - p0[3 * i + 3]) + M[3 * i + 3][:3, 3]) - M[3 * i + 2][:3, 3]; lean = np.degrees(np.arctan2(d[2], -d[1])); want = (-24, -10, 0, 8)[i - 1]; Q = M[3 * i + 1][:3, :3]; R[i, 1] = Q.T @ rx(lean - want) @ Q @ R[i, 1]      # the folded bones lie side by side and point at the ball of the thumb
    _, M = fk(R); d = (M[3 * i + 3][:3, :3] @ (tipv[i] - p0[3 * i + 3]) + M[3 * i + 3][:3, 3]) - M[3 * i + 2][:3, 3]; print('slant %.0f -> %.0f' % (lean, np.degrees(np.arctan2(d[2], -d[1]))), end=' '); print('finger', i, 'angles', best[2], 'turns', best[1].round(), 'tip in the palm %.1f mm' % best[3], flush=True)
v, M = fk(R); mid = lambda i: (M[3 * i + 2][:3, 3] + M[3 * i + 3][:3, 3]) / 2; fc = cloud(v, np.isin(own_f, [3 * i + j for i in (1, 2, 3) for j in (1, 2, 3)])); pc = cloud(v, own_f == 0)
goal = mid(1) * .35 + mid(2) * .65 - a([25, 0, 0]); q0 = [p0[1], p0[2], p0[3], tipv[0]]; print('goal', goal.round(), 'thumb joints', np.round(q0).tolist())
hx = np.cross(q0[1] - q0[0], q0[3] - q0[1]); hx = unit(hx); y, ny = fc; tree = cKDTree(y); py, pn = pc
def thumb(x): return {**R, (0, 0): rv(x[:3]), (0, 1): rv(hx * x[3] + a(x[5:8])), (0, 2): rv(hx * x[4])}
ot = np.isin(own_f, (2, 3)); T3 = own_f == 3
def cost(x):
    v, M = fk(thumb(x)); c, cn = cloud(v, ot); d, i = tree.query(c); sg = ((c - y[i]) * ny[i]).sum(1); pen = np.maximum(0, -1.5 - np.where(d < 16, sg, 9)); d2, i2 = cKDTree(py).query(c); sg2 = ((c - py[i2]) * pn[i2]).sum(1); pen2 = np.maximum(0, -2 - np.where(d2 < 16, sg2, 9)) ; pad = M[3][:3, 3] * .4 + (M[3][:3, :3] @ (tipv[0] - p0[3]) + M[3][:3, 3]) * .6
    c3 = cloud(v, T3)[0]; dm = tree.query(c3)[0].min(); q = np.stack([M[3][:3, 3], M[2][:3, 3] * .5 + M[3][:3, 3] * .5, pad]); fl = np.abs(tree.query(q)[0] - [11, 14, 9]).sum(); return .22 * fl + .6 * (pen ** 2).sum() ** .5 + .4 * (pen2 ** 2).sum() ** .5 + .25 * np.linalg.norm(pad - goal) + .5 * dm + 1.0 * np.linalg.norm(x[:3]) + .4 * abs(x[3]) + .5 * abs(x[4] - .5) + 1.5 * np.linalg.norm(x[5:8]) + 4 * (1 + unit(M[3][:3, :3] @ (tipv[0] - p0[3]))[2]) + 3 * max(0, -x[3] - .2) + 3 * max(0, -x[4]) + 4 * holes(v)
from rast import view
from scipy import ndimage
DIR = [(az, el) for el in (-60, -35, -10, 15, 40, 65) for az in range(0, 180, 20)]      # a hole is seen from both ends
def holes(v, res=130):
    o = 0; q = np.c_[-v[:, 0], v[:, 2], -v[:, 1]]
    for az, el in DIR: t = view(q, f, az=az, el=el, at=(0, 35, -80), size=260, res=res, ss=1, buffers=True)[1] >= 0; o += (ndimage.binary_fill_holes(t) & ~t).sum() * (260 / res) ** 2
    return o / 100      # cm2 over all directions
# start: the one of the eight best of 1500 random starts that looks most like the sprite
B = minimize(cost, [-.29, .49, .21, .09, .84, 0, 0, 0], method='Nelder-Mead', options=dict(maxiter=700, xatol=1e-3, fatol=1e-3, adaptive=True)); x = B.x; print('thumb cost %.2f' % B.fun, x.round(2), 'holes cm2', round(holes(fk(thumb(x))[0], 260), 2))
R = thumb(x); v, M = fk(R); c = cloud(v, ot)[0]; print('thumb into fingers %.1f mm, palm %.1f mm' % (depth(c, *fc).min(), depth(c, *pc).min())); json.dump({f'{i}{j}': Rotation.from_matrix(m).as_rotvec().round(5).tolist() for (i, j), m in R.items()}, open(P / 'work/claude/fist.json', 'w')); print('size of the fist mm', np.ptp(v[v[:, 1] > 20], axis=0).round())
if len(sys.argv) > 1:
    from rast import view
    from PIL import Image
    o = [view(v @ a([[1, 0, 0], [0, 0, 1], [0, -1, 0]]).T[:, :] if 0 else np.c_[-v[:, 0], v[:, 2], -v[:, 1]], f, (.62, .42, .32), az=az, el=el, at=(0, 35, -80), size=230, res=520) for az, el in ((0, 0), (-60, 0), (60, 0), (180, 0), (0, -70), (-90, 0), (120, 0), (20, 40))]; Image.fromarray((np.clip(np.vstack([np.hstack(o[:4]), np.hstack(o[4:])]), 0, 1) * 255).astype('u1')).save(sys.argv[1])
