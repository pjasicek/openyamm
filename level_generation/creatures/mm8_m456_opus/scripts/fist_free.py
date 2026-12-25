"""Closes the free fist: four fingers rolled tightly into the palm. Writes scripts/fist_free.json (hinges in degrees, base swings; read by clips.py), or the file given. thumb.py then lays the thumb over the first two."""
import json, sys
from motion import *
from scipy.optimize import least_squares
np.set_printoptions(suppress=True, precision=1, linewidth=180); S_ = 'L'; wr, F, A, N = g['handL']; HL = ix['B_L_Hand']; K = [[ix[f'B_L_Finger{f}{i}'] for i in ('', 1, 2)] for f in range(5)]; TIP = [BR[K[f][2]].T @ (g['tipsL'][f] - Bp[K[f][2]]) for f in range(5)]
RAD = np.array([[12.5, 12.5, 11.0], [11.5, 11.0, 9.8], [11.0, 10.8, 9.8], [11.0, 10.8, 9.0], [10.0, 9.5, 8.0]]) * 1e-3; hv = (W[:, HL] > .5) & isp('Hand.L'); HV = V[hv]
def chain(f, base, h):
    R = BR[HL]; p = Bp[HL]; o = []
    for i in range(3): k = K[f][i]; p = p + R @ loc[k]; R = R @ BR[par[k]].T @ (rv(np.asarray(base)) if i == 0 else np.eye(3)) @ BR[k] @ rv(np.array([0, h[i], 0])); o.append(p)
    return np.array(o + [p + R @ TIP[f]])
SGN = np.sign((np.cross(N, F) @ A)); seg = lambda a, b, m=8: a + (b - a) * np.linspace(0, 1, m)[:, None]
def fold(x):                                               # one bend for all four, a little more towards the small finger; sideways swings bring them together
    return [(N * x[3 + j], np.array([x[0], x[1], x[2]]) + x[7] * j * np.array([.5, .5, .2])) for j in range(4)]
def res(x):
    H = fold(x); C = [chain(j + 1, *H[j]) for j in range(4)]; o = [7 * (x[0] - 1.22), 7 * (x[1] - 1.60), 5 * (x[2] - .80), 9 * min(0, x[7]), 5 * max(0, x[7] - .12)] + (12 * (x[3:7] - np.array([-.12, 0, .06, .12]) * SGN)).tolist()
    for j in range(4):
        d = np.linalg.norm(HV[:, None] - np.concatenate([seg(C[j][2], C[j][3])])[None], axis=2).min() - RAD[j + 1, 2]; o.append(.1e3 * d if d > 0 else .35e3 * d)      # the ends press into the palm: a gap would show as a hole, a few mm of glove in glove does not show
    for c in C: o += [1.5e3 * min(0, ((seg(c[2], c[3]) - wr) @ N).min() - .0115), .3e3 * max(0, (c[3] - wr) @ N - .0150)]      # they lie on the palm, not in it
    for j in range(3):
        for i in (1, 2): v = np.linalg.norm(seg(C[j][i], C[j][i + 1])[:, None] - seg(C[j + 1][i], C[j + 1][i + 1])[None], axis=2).min(1)[2:6].mean() - (RAD[j + 1, i] + RAD[j + 2, i]) * .92; o.append(.6e3 * v)
    return np.array(o)
r = least_squares(res, np.r_[1., 1.3, .7, 0, 0, 0, 0, .03], diff_step=1e-4); H = fold(r.x); C = [chain(j + 1, *H[j]) for j in range(4)]; print('fingers cost', round(r.cost, 1), 'bends', np.degrees(r.x[:3]), 'swings', np.degrees(r.x[3:7]), 'more per finger', np.degrees(r.x[7]))
OUT = sys.argv[1] if len(sys.argv) > 1 else P / 'scripts/fist_free.json'
json.dump(dict(base=[[0, 0, 0]] + [h[0].tolist() for h in H], hinge=[[0, 30, 30]] + [np.degrees(h[1]).tolist() for h in H]), open(OUT, 'w'), indent=1); print('now the thumb: thumb.py L', OUT, OUT)
