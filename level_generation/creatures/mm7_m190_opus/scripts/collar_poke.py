"""What comes through the collar: rays from outside towards the collar's own faces; a part met up to 15 mm before the collar pokes through it. collar_poke.py [clip ...] (claude_shared/gltf_venv, scipy not needed)"""
import sys, numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1] / 'work'; g = np.load(P / 'rig.npz'); c = np.load(P / 'clips.npz'); BR, B, V, W, F = g['R'], g['pos'], g['v'], g['w'], g['f']; PN = np.array([str(x) for x in g['parts']])[g['part']]; fp = PN[F[:, 0]]; CO = F[fp == 'Collar']; ot = np.isin(fp, ('Plate_front', 'Plate_back', 'Mail', 'Skin', 'Strap0.L', 'Strap0.R', 'Strap1.L', 'Strap1.R', 'Pauldron.L', 'Pauldron.R')); OT = F[ot]; on = fp[ot]
b = np.array([(i, j, 6 - i - j) for i in range(1, 6) for j in range(1, 6 - i)]) / 6
for a in sys.argv[1:] or ('Standing', 'Walk2', 'Running', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death'):
    R, p = c[a + '|R'], c[a + '|p']; tot = {}; per = []
    for f in range(0, len(R), 1 if len(R) < 50 else 4):
        A = R[f] @ BR.transpose(0, 2, 1); X = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ (p[f] - np.einsum('jab,jb->ja', A, B)); t = X[CO]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); ar = np.linalg.norm(n, axis=1) / 2; n /= 2 * ar[:, None] + 1e-15; T = X[OT]; e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; k = 0
        for q, d, s in zip(np.einsum('bi,fic->fbc', b, t).reshape(-1, 3), np.repeat(n, len(b), 0), np.repeat(ar, len(b)) / len(b)):
            h = np.cross(d, e2); det = (e1 * h).sum(1); det = np.where(np.abs(det) < 1e-14, 1e-14, det); r = q - T[:, 0]; u = (r * h).sum(1) / det; w = np.cross(r, e1); v = (d * w).sum(1) / det; l = (e2 * w).sum(1) / det; m = np.nonzero((u >= 0) & (v >= 0) & (u + v <= 1) & (l > .0003) & (l < .015) & (det > 0))[0]      # det > 0: its outer face
            for i in m[:1]: tot.setdefault(on[i], [0, 0, 0]); o = tot[on[i]]; o[0] += s * 1e4; o[1] = max(o[1], l[i] * 1000); k += s * 1e4
        per.append(round(k, 1))
    print(a, 'cm2 per frame', per, {x: (round(o[0], 1), 'mm %.0f' % o[1]) for x, o in tot.items()}, flush=True)
