"""Feet, knees and reach of one clip: attack_feet.py [clip]: per frame the balls and heels, their steps in mm, knee angles, how far the legs are stretched, and whether the ends equal Standing."""
import sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}; cl = sys.argv[1] if len(sys.argv) > 1 else 'Attack'
R, p = c[cl + '|R'], c[cl + '|p']; BR, Bp = g['R'], g['pos']; B, H = np.array([0, -.108, -.076]), np.array([0, .056, -.076]); d = lambda a: np.linalg.norm(np.diff(a, axis=0), axis=1) * 1000
for S in 'LR':
    a = ix[f'B_{S}_Foot']; A = np.einsum('nab,cb->nac', R[:, a], BR[a]); b, h = p[:, a] + A @ B, p[:, a] + A @ H; th, ca = ix[f'B_{S}_Thigh'], ix[f'B_{S}_Calf']; x, y = p[:, ca] - p[:, th], p[:, a] - p[:, ca]; L = np.linalg.norm(Bp[ca] - Bp[th]) + np.linalg.norm(Bp[a] - Bp[ca]); u = lambda q: q / np.linalg.norm(q, axis=1)[:, None]
    knee = np.degrees(np.arccos(np.clip((u(x) * u(y)).sum(1), -1, 1))); st = np.linalg.norm(p[:, a] - p[:, th], axis=1) / L; still = b[:-1, 2] < b[:, 2].min() + .004
    print(S, 'ball y', np.round(b[::3, 1], 2), '\n  ball z', np.round(b[::3, 2] * 1000).astype(int), '\n  heel z', np.round(h[::3, 2] * 1000).astype(int), '\n  knee bend', np.round(knee[::3]).astype(int), '\n  stretch max %.3f' % st.max(), 'heel step max mm', round(d(h).max()), 'at', int(d(h).argmax()), 'ball step max', round(d(b).max()), 'slide of the planted ball mm', round(d(b)[still & (d(b) < 12)].sum(), 1))
S0R, S0p = c['Standing|R'][0], c['Standing|p'][0]
for k, n in ((0, 'start'), (-1, 'end')):
    e = np.linalg.norm(p[k] - S0p, axis=1) * 1000; r = np.degrees(np.arccos(np.clip((np.einsum('jab,jab->j', R[k], S0R) - 1) / 2, -1, 1))); i, j = e.argmax(), r.argmax(); print(n, 'against Standing f0: %.1f mm %s, %.1f degrees %s' % (e[i], NM[i], r[j], NM[j]))
