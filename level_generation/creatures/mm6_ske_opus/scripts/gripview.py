"""The right hand, forearm bones and cutlass alone, in the hand's own frame (fingers down, palm to the viewer at az 0, thumb side to the right): work/s_gripview.npz for clay.sh. gripview.py [clip frame]"""
import sys
import numpy as np, glbw, export, clips, cutlass, skel
from rig import *
k, i = (sys.argv[1], int(sys.argv[2])) if len(sys.argv) > 2 else ('Standing', 0); q = clips.clips()[k]; R, p = export.full(k, q); parts, names = body()
h, t = X.FA0(-1), X.BLADE0(-1); pa = -np.cross(h, t); H = np.stack([t, -pa, -h], 1); r, o = R[i, JI['RightHand']], p[i, JI['RightHand']]; out = {}; nn = []
def put(n, v, f, j): w = (R[i, j] @ (v - JX[j]).T).T + p[i, j] if n != 'Sword' else (R[i, j] @ v.T).T + p[i, j]; w = (w - o) @ r @ H; out.update({f'{n}|{a}{b}': c for a in 'hl' for b, c in (('v', w), ('f', f))}); nn.append(n)
for (v, f, m, j, a), n in zip(parts, names):
    if np.ndim(j) == 0 and (J[j].startswith('RightHand') or J[j] in ('RightRadius', 'RightForeArm')): put(n, v, f, j)
for c, (v, f, *_) in enumerate(cutlass.parts): v = v.copy(); put('Sword', v, f, JI['Sword']); nn[-1] = f'Ring{c}'; [out.update({f'Ring{c}|{a}{b}': out.pop(f'Sword|{a}{b}')}) for a in 'hl' for b in 'vf']
np.savez(P / 'work/s_gripview.npz', names=np.array(nn), **out)
