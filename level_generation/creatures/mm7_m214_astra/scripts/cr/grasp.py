"""Pinch of thumb, first and middle finger on the shaft, solved once in the hand's own axes. Writes work/cr/pinch.json: curls, base swings, the point between the pads."""
import json, sys
from joints import *
sys.path.insert(0, str(P / 'scripts')); import motion as m
from scipy.optimize import minimize
H = ix['B_R_Hand']
def pads(curl, base):
    q = m.BR[None].copy(); m.fingers(q, 'R', curl[None], base); p = m.fk(q, m.Bp[0][None])[0]; o = []
    for f in range(5): k = ix[f'B_R_Finger{f}2']; o.append((p[k] - q[0, k][:, 0] * .011 + q[0, k][:, 2] * .0075, q[0, k][:, 2]))
    return [(m.BR[H].T @ (a - m.Bp[H]), m.BR[H].T @ n) for a, n in o]
def full(x):
    c = np.array([[x[3], x[4], x[5]], [x[6], x[7], .55 * x[7]], [x[8], x[9], .55 * x[9]], [38, 48, 24], [44, 50, 26]], float); b = np.zeros((5, 3)); b[0] = x[:3]; b[1] = [0, 0, x[10]]; return c, b
def cost(x):
    c, b = full(x); q = pads(c, b); t, tn = q[0]; i, n1 = q[1]; j, n2 = q[2]; mid = (i + j) / 2; g = mid - t; d = np.linalg.norm(g)
    return 4e4 * (d - .007) ** 2 + 2e4 * max(0, np.linalg.norm(i - j) - .019) ** 2 + .6 * (1 + tn @ unit(n1 + n2)) + .3 * (1 - tn @ (g / (d + 1e-9))) * 0 + .35 * (x[:3] @ x[:3]) + 2e-5 * ((x[3:6] - 14) ** 2).sum() + 3e-5 * ((x[[6, 8]] - 42) ** 2).sum() + 3e-5 * ((x[[7, 9]] - 38) ** 2).sum() + 5 * x[10] ** 2 + 1e-3 * sum(max(0, -v) ** 2 + max(0, v - 60) ** 2 for v in x[3:10])
if __name__ == '__main__':
    best = min((minimize(cost, np.r_[r, [12, 15, 15, 40, 38, 40, 38], 0], method='Powell', options=dict(maxiter=40000, xtol=1e-4, ftol=1e-9)) for r in ([0, 0, 0], [.5, 0, 0], [-.5, 0, 0], [0, .5, 0], [0, 0, .5], [0, 0, -.5])), key=lambda r: r.fun); c, b = full(best.x); q = pads(c, b); pt = (q[0][0] + (q[1][0] + q[2][0]) / 2) / 2; gap = np.linalg.norm(q[0][0] - (q[1][0] + q[2][0]) / 2); print('cost', best.fun, 'gap mm', gap * 1000, 'point', pt, 'pinch axis', unit((q[1][0] + q[2][0]) / 2 - q[0][0]), '\n', c.round(1), b.round(2))
    json.dump(dict(curl=c.tolist(), base=b.tolist(), point=pt.tolist()), open(P / 'work/cr/pinch.json', 'w'))
