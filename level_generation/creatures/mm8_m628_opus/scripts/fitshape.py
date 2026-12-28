"""What fitw.py searches and panelfix.py applies. cuff: calf share of the breeches' rows inside and just over the cuff, front and back apart, pull-in of the hidden rows, calf share of the cuff's rim at the back. hem: calf share of the torn hem at the back, front and sides, its height, and a small widening at the back.
w = share of the calf, rest thigh; v = rest positions."""
import numpy as np
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def start(k):
    if k == 'cuff': return [.82, .82, .43, .43, .18, .18, 0, 0, 1, 1, .39, .39, 1, 1], [.1, .1, .1, .1, .1, .1, .04, .06, .05, .05,   .08, .08, .12, .08], [(.4, 1), (.4, 1), (.1, 1), (.1, 1), (0, .8), (0, .8), (0, .3), (0, .4), (.72, 1), (.75, 1), (.25, .8), (.25, .8), (.55, 1), (.75, 1)]
    return [.55, 0, -.03, .05, .565, .635, 0], [.12, .08, .02, .02, .01, .02, .003], [(.2, 1), (0, .6), (-.08, .02), (.0, .09), (.54, .60), (.61, .74), (0, .012)]
def apply(k, x, v, w, ia, ib):
    if k == 'cuff':
        z = v[ia, 2].copy(); b = ss(-.03, .04, v[ia, 1]); r = z < .69; row = [.560, .601, .637, .676]; f = np.interp(z, row, [x[0], x[2], x[4], x[6]]); g = np.interp(z, row, [x[1], x[3], x[5], x[7]]); w[ia] = np.where(r, f * (1 - b) + g * b, w[ia]); s = np.interp(z, [.560, .601, .630], [x[8], x[9], 1]); v[ia, 0] = -.085 + (v[ia, 0] + .085) * s; v[ia, 1] = v[ia, 1] * s * np.where(v[ia, 1] > 0, np.interp(z, [.560, .601, .630], [x[12], x[13], 1]), 1)
        z = v[ib, 2]; b = ss(-.03, .04, v[ib, 1]); up = ss(.575, .605, z); w[ib] = w[ib] * (1 - up) + (x[10] * (1 - b) + x[11] * b) * up
    else:
        z = v[ia, 2].copy(); y = v[ia, 1].copy(); r = z < .76; q = (x[1] + (x[0] - x[1]) * ss(x[2], x[3], y)) * ss(x[5], x[4], z); w[ia] = np.where(r, q, w[ia]); v[ia, 1] = y + x[6] * ss(0, .05, y) * ss(.64, .57, z)
def price(k, x):
    if k == 'cuff': return 3 * (2 - x[12] - x[13]) + 3 * (1 - x[8]) + 3 * (1 - x[9]) + 6 * (abs(x[10] - .39) + abs(x[11] - .39)) + 8 * (x[6] + x[7])
    return 150 * x[6] + 4 * x[1]
