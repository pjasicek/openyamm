"""Closes the left hand round the shaft: every finger bone lies on the wood, the thumb closes from the other side. -> work/grip.json (extra bends, degrees)"""
import sys, json, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy.optimize import minimize
from pose import *
S0 = Bp[ix['Staff']]; SD = BR[ix['Staff']][:, 1]; RS = .0203; hj = np.load(P / 'work/hand_joints.npz'); h = ix['B_L_Hand']; RF = {0: (.0085, .0075, .0065), 1: (.0075, .0066, .0056), 2: (.0077, .0068, .0058), 3: (.0074, .0064, .0055), 4: (.0066, .0058, .0050)}; TL = {0: .031, 1: .025, 2: .027, 3: .026, 4: .023}
def dist(p): q = p - S0; return np.linalg.norm(q - np.outer(q @ SD, SD), axis=1)
def chain(f, a, fan=0., turn=0.):
    R = BR[h]; pos = None; out = []
    for i in range(3):
        j = ix[f'B_L_Finger{f}{"" if i == 0 else i}']; pos = Bp[j] if pos is None else pos + R @ loc[j]; q = ax(1, math.radians(a[i]))[0]
        if f == 0 and i == 0: q = ax(2, math.radians(fan))[0] @ ax(0, math.radians(turn))[0] @ q
        R = R @ rel0[j] @ q if i or 1 else R; L = np.linalg.norm(loc[ix[f'B_L_Finger{f}{i + 1}']]) if i < 2 else TL[f]; e = pos - R[:, 0] * L; out.append(np.array([pos + (e - pos) * t for t in np.linspace(0, 1, 13)]))
    return out
A = np.zeros((3, 5)); TH = (0, 0)
for f in range(1, 5):
    def cost(a):
        c = chain(f, a); r = 0
        for i, s in enumerate(c): d = dist(s) - RS - RF[f][i]; r += 40 * (np.minimum(d, 0) ** 2).sum() * 1e4 + (d.min() * 1e2) ** 2 * (1, 1.5, 1)[i] + (d[-1] * 1e2) ** 2 * .15
        return r + 1e-4 * (max(a[0] - 80, 0) ** 2 + max(a[1] - 95, 0) ** 2 + max(a[2] - 62, 0) ** 2 + sum(max(-x, 0) ** 2 for x in a)) * 5 + .00002 * (a[2] - .6 * a[1]) ** 2
    b = min((minimize(cost, x0, method='Nelder-Mead', options=dict(maxiter=1500, xatol=.02, fatol=1e-7)) for x0 in ([45, 60, 35], [65, 70, 40], [30, 80, 50])), key=lambda r: r.fun); A[:, f] = b.x; c = chain(f, b.x); print('finger', f, b.x.round(0), 'gap to the wood mm', [round(float((dist(s) - RS - RF[f][i]).min() * 1e3), 1) for i, s in enumerate(c)], 'cost', round(b.fun, 3))
def cost(a):
    c = chain(0, a[:3], a[3], a[4]); r = 0; tip = c[2][-1]
    for i, s in enumerate(c): d = dist(s) - RS - RF[0][i]; r += 40 * (np.minimum(d, 0) ** 2).sum() * 1e4 + (0 if i == 0 else (d.min() * 1e2) ** 2 * 2)
    q = tip - S0; q = q - SD * (q @ SD); H = BR[h]; want = -H[:, 0] * .55 + H[:, 2] * .84; r += .6 * (1 - q @ want / np.linalg.norm(q)); hgt = (tip - S0) @ SD; k = (Bp[ix['B_L_Finger1']] - S0) @ SD; r += (max(k + .004 - hgt, 0) * 60) ** 2                    # the tip closes over the front, above the index finger
    r += (max(hgt - k - .022, 0) * 60) ** 2
    return r + 2e-4 * (max(abs(a[0]) - 45, 0) ** 2 + max(a[1] - 60, 0) ** 2 + max(a[2] - 70, 0) ** 2 + max(-a[1], 0) ** 2 + max(-a[2], 0) ** 2 + max(abs(a[3]) - 40, 0) ** 2 + max(abs(a[4]) - 50, 0) ** 2)
b = min((minimize(cost, x0, method='Nelder-Mead', options=dict(maxiter=6000, xatol=.02, fatol=1e-7)) for x0 in ([0, 25, 30, 0, 0], [20, 20, 30, 25, 20], [20, 20, 30, -25, -20], [-20, 40, 40, 20, -30], [-10, 40, 40, -30, 30])), key=lambda r: r.fun); A[:, 0] = b.x[:3]; c = chain(0, b.x[:3], *b.x[3:]); print('thumb', b.x.round(0), 'gap mm', [round(float((dist(s) - RS - RF[0][i]).min() * 1e3), 1) for i, s in enumerate(c)], 'cost', round(b.fun, 3))
(P / 'work/grip.json').write_text(json.dumps(dict(a=A.round(1).tolist(), thumb=[float(round(x, 1)) for x in b.x[3:]])))
