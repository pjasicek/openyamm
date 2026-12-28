"""The skeleton of the Claude round. Joints of work/before (names, parents, axes) with an anatomical elbow and knee: Astra's upper arm was .219 m and
her forearm .268, thigh .392 and shin .471; a person has the longer bone on top. Shoulder, wrist, fingers, hip and ankle stay where they were, so every
hand and foot path of the clips stays too; reik.py solves the clips again for the new bones."""
import numpy as np
from mh import P, unit
G0 = P / 'work/bind_c6/rig.npz'                             # the bind of Codex round 6, copied before this round
def old(): return dict(np.load(G0, allow_pickle=True))
g0 = old(); NM = [str(x) for x in g0['names']]; ix = {n: i for i, n in enumerate(NM)}; PAR = g0['parent'].astype(int)
UP, FO, TH, SH = .258, .2300, .4400, .4228                  # upper arm, forearm, thigh, shin
def bend(a, c, l1, l2, pole):
    """joint between a and c for the two lengths, on the side of pole"""
    w = c - a; d = np.linalg.norm(w); w = w / d; e = unit(pole - (pole @ w) * w); q = np.clip((l1 ** 2 + d ** 2 - l2 ** 2) / (2 * l1 * d), -1, 1); return a + l1 * (w * q + e * np.sqrt(1 - q * q))
def frame(a, b, R):
    """old axes R turned the short way so that x runs from b back to a"""
    x = unit(a - b); y = R[:, 1] - x * (R[:, 1] @ x); y = unit(y); return np.c_[x, y, np.cross(x, y)]
def new():
    p, R = g0['pos'].copy(), g0['R'].copy()
    for s, d in (('L', 1), ('R', -1)):
        i = lambda n: ix[f'B_{s}_{n}']; a, b, c = i('UpperArm'), i('Forearm'), i('Hand'); p[b] = bend(p[a], p[c], UP, FO, np.array([.35 * d, 1., .1])); R[a] = frame(p[a], p[b], R[a]); R[b] = frame(p[b], p[c], R[b]); R[i('UpperArmTwist')] = R[a]; R[i('ForearmTwist')] = R[b]; p[i('ForearmTwist')] = .5 * (p[b] + p[c])
        for h in ('Elbow', 'Radius'): p[i(h)] = p[b]; R[i(h)] = R[b]
        a, b, c = i('Thigh'), i('Calf'), i('Foot'); p[b] = bend(p[a], p[c], TH, SH, np.array([.12 * d, -1., 0])); R[a] = frame(p[a], p[b], R[a]); R[b] = frame(p[b], p[c], R[b])
    return p, R
pos, AX = new()
if __name__ == '__main__':
    for n in ('B_L_UpperArm', 'B_L_Forearm', 'B_L_Hand', 'B_L_Thigh', 'B_L_Calf', 'B_L_Foot'): print(n, g0['pos'][ix[n]].round(3), '->', pos[ix[n]].round(3))
