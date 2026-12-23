"""After clips.py: hair, plume, scabbard and (lying) the left arm are turned about their first joint just far enough to stay clear of the armour,
the body and the floor. One direction per clip, smooth angle over time; Dead repeats the last frame of Death. settle.py -> rewrites work/clips.npz."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from geo import *
from scipy.ndimage import gaussian_filter1d as gf, maximum_filter1d as mx
from scipy.spatial.transform import Rotation as Ro
C = dict(np.load(P / 'work/clips.npz')); par = [int(x) for x in g['parent']]; un = lambda a: a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-12); LOOP = ('Walking', 'Jog', 'Sprint', 'Standing')
def below(i): o = [i]; [o.extend(below(k)) for k in range(len(par)) if par[k] == i]; return o
starts = lambda *p: np.array([x.startswith(p) for x in PF]); upR = W[:, [ix[x] for x in ('B_R_UpperArm', 'B_R_UpperArmTwist', 'B_R_Clavicle')]].sum(1); arm = [ix[n] for n in NM if n.startswith('B_L_') and any(k in n for k in ('Arm', 'arm', 'Hand', '_F'))]; armf = W[:, arm].sum(1)[T].min(1) > .9
JOBS = [('Scabbard', starts('Scabbard'), starts('Boot', 'Greave'), ['up', 'left', 'up+left'], None), ('B_L_UpperArm', armf, np.zeros(len(T), bool), ['up'], ('Death',)), ('Pauldron', starts('Pauldron'), starts('Hair', 'Helmet', 'Cheek', 'Goatee', 'Plume'), ['left', 'left+down', 'left+front', 'left+back', 'left+up'], None), ('Hair1', starts('Hair'), starts('Pauldron') | ((PF == 'Skin') & (upR[T].min(1) > .5)), ['back', 'back+up', 'right+back', 'left+back', 'right', 'left'], None),
        ('Plume1', starts('Plume'), ~starts('Plume', 'Knob'), ['up', 'up+right', 'right', 'back', 'up+back', 'front+right', 'left', 'front', 'left+up', 'left+back', 'rest'], None)]
for k in [str(x) for x in sorted({k.split('|')[0] for k in C})]:
    if k == 'Dead': continue
    R, p = C[k + '|R'].copy(), C[k + '|p'].copy()
    for j0, mf, ob, dirs, only in JOBS:
        if only and k not in only: continue
        if j0 == 'Scabbard' and k != 'Death': continue
        i0 = ix[j0]; sub = below(i0); vi = np.unique(T[mf]); lk = np.full(len(V), -1); lk[vi] = np.arange(len(vi)); FM = lk[T[mf]]; ends = sub[-1]; B, _ = skin(R, p); B = np.asarray(B); H = R[:, ix['B_Head' if j0 != 'Scabbard' else 'B_Pelvis']] @ BR[ix['B_Head' if j0 != 'Scabbard' else 'B_Pelvis']].T
        base = {'right': H @ [-1., 0, 0], 'left': H @ [1., 0, 0], 'back': H @ [0, 1., 0], 'front': H @ [0, -1., 0], 'down': H @ [0, 0, -1.], 'up': (H @ [0, 0, 1.] if k != 'Death' or j0.startswith(('Plume', 'Hair')) else np.tile([0, 0, 1.], (len(R), 1)))}
        slide = j0 == 'Pauldron'                           # the plate slides on its straps, up to 42 mm; the rest turns
        def turned(f, ax, a):
            if not ax.any():                               # direction 'rest': the chain goes back towards its bind shape on the head
                w = min(a / .75, 1); Rn = R[f].copy(); pn = p[f].copy()
                for i in sub: h = par[i]; l0 = BR[h].T @ BR[i]; l = R[f][h].T @ R[f][i]; Rn[i] = Rn[h] @ l @ Ro.from_rotvec(Ro.from_matrix(l.T @ l0).as_rotvec() * w).as_matrix(); pn[i] = pn[h] + Rn[h] @ (R[f][h].T @ (p[f][i] - p[f][h]))
                return Rn, pn
            if slide: pn = p[f].copy(); pn[sub] += ax * a * .57; return R[f], pn
            q = Ro.from_rotvec(ax * a).as_matrix(); Rn = R[f].copy(); pn = p[f].copy(); Rn[sub] = q @ R[f][sub]; pn[sub] = p[f][i0] + (p[f][sub] - p[f][i0]) @ q.T; return Rn, pn
        def verts(Rn, pn): A = Rn @ BR.transpose(0, 2, 1); t = pn - np.einsum('jab,jb->ja', A, Bp); return np.einsum('vj,jab,vb->va', W[vi], A, V[vi], optimize=True) + W[vi] @ t
        def bad(f, ax, a):
            x = verts(*turned(f, ax, a)); low = x[:, 2].min() < -.004
            return low or (ob.any() and overlap(x, FM, B[f], T[ob])[0] > 0)
        zero = [f for f in range(len(R)) if bad(f, np.array([0, 0, 1.]), 0)]
        if not zero: continue
        LIM = 5 if slide else 64 if k == 'Death' else 46; best = None; tip = un(np.array([B[f][vi].mean(0) for f in range(len(R))]) - p[:, i0])
        for d in dirs:
            if d == 'rest': AX = np.zeros((len(R), 3))
            else: D = un(sum(base[x] for x in d.split('+'))); AX = D if slide else un(np.cross(tip, D))
            a = np.zeros(len(R)); ok = True
            for f in zero:
                for deg in np.arange(.2, 4.3, .2) if slide else range(3, LIM, 3):
                    if not bad(f, AX[f], np.radians(deg)): a[f] = np.radians(deg); break
                else: a[f] = 0; ok = False
            m = 'wrap' if k in LOOP else 'nearest'; need = a.copy()
            for it in range(6 if slide else 8):
                q = gf(mx(need, 5, mode=m), 1.6, mode=m); left = [f for f in range(len(R)) if bad(f, AX[f], q[f])]
                if not left: break
                for f in left: need[f] = 0 if a[f] == 0 and f in zero else max(need[f], q[f]) + np.radians(.2 if slide else 3)
            s = 1000 * len(left) + np.degrees(q.max()) + np.degrees(q).mean()
            if best is None or s < best[0]: best = (s, d, AX, q, left)
        s, d, AX, q, left = best
        for f in range(len(R)): R[f], p[f] = turned(f, AX[f], q[f])
        print(f'{k:9s} {j0:12s} {d:12s} touching {len(zero)} -> {len(left)}', 'largest', f'{q.max() * 570:.0f} mm' if slide else f'{np.degrees(q.max()):.0f} deg, step {np.degrees(abs(np.diff(q)).max()):.1f}', left[:12])
    C[k + '|R'], C[k + '|p'] = R, p
n = len(C['Dead|R']); C['Dead|R'], C['Dead|p'] = np.repeat(C['Death|R'][-1:], n, 0), np.repeat(C['Death|p'][-1:], n, 0); np.savez_compressed(P / 'work/clips.npz', **C)
