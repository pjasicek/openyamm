"""How deep the beard's faces lie under the breastplate: from every beard point a ray along the plate's outward direction (away from the trunk axis); the
length to the plate's outer face is the depth. Split into the side a player can see and the hidden back. beard_in_plate.py [clip ...] (python3 with numpy)."""
import sys, numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1] / 'work'; g = np.load(P / 'rig.npz'); c = np.load(P.parent / __import__('os').environ.get('CLIPS', 'work/clips.npz')); N = [str(x) for x in g['names']]; BR, B, V, W, F = g['R'], g['pos'], g['v'], g['w'], g['f']; PN = np.array([str(x) for x in g['parts']])[g['part']]; s1 = N.index('B_Spine1')
FN = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); vn = np.zeros_like(V); [np.add.at(vn, F[:, k], FN) for k in range(3)]; vn /= np.linalg.norm(vn, axis=1)[:, None] + 1e-12
H = np.nonzero(np.char.startswith(PN, 'Beard') | np.char.startswith(PN, 'Moustache') | np.char.startswith(PN, 'Braid'))[0]; see = vn[H, 1] < -.25; T = F[(PN[F[:, 0]] == 'Plate_front')]; C = V[T].mean(1); fn = FN[PN[F[:, 0]] == 'Plate_front']; T = T[((C - [0, -.03, 0])[:, :2] * fn[:, :2]).sum(1) > 0]
for a in sys.argv[1:] or ('Standing', 'Walk2', 'Running', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death'):
    R, p = c[a + '|R'], c[a + '|p']; best = {True: (0, 0, ''), False: (0, 0, '')}
    for f in range(len(R)):
        A = R[f] @ BR.transpose(0, 2, 1); t = p[f] - np.einsum('jab,jb->ja', A, B); X = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t; q = (X - t[s1]) @ A[s1]; tri = q[T]; e1, e2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
        for i, h_ in zip(H, see):
            x = q[i]; d = np.array([x[0], x[1] + .03, 0]); d /= np.linalg.norm(d); h = np.cross(d, e2); det = (e1 * h).sum(1); det = np.where(np.abs(det) < 1e-12, 1e-12, det); s = x - tri[:, 0]; u = (s * h).sum(1) / det; k = np.cross(s, e1); v = (d * k).sum(1) / det; l = (e2 * k).sum(1) / det; m = (u >= 0) & (v >= 0) & (u + v <= 1) & (l > 0) & (l < .12)
            if m.any() and l[m].max() * 1000 > best[bool(h_)][0]: best[bool(h_)] = (round(l[m].max() * 1000, 1), f, f'{PN[i]} {V[i].round(2).tolist()}')
    print(f'{a:9s} seen side', best[True], ' hidden back', best[False], flush=True)
