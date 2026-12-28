"""Lays the cutlass slanting across the right palm and closes the hand round the real hilt: every finger bone's surface touches the facets (.3 mm off), nothing goes in, the thumb comes round the other side against the
fingers. gripfit.py [seat in degrees] -> scripts/seat.json, scripts/grip.json. Uses work/fields.npz (the hilt's distance field and the bones' surface points)."""
import json, sys
import numpy as np
from scipy.optimize import least_squares
from scipy.ndimage import map_coordinates
import rig, proxy as X
from rig import *
SEAT = float(sys.argv[1]) if len(sys.argv) > 1 else 25.
z = np.load(P / 'work/fields.npz'); H = float(z['h']); lo, dd = z['Cutlass|lo'], z['Cutlass|d']; W = POS[IX['RightHand']]; h, t = X.FA0(-1), X.BLADE0(-1); pa = -np.cross(h, t); ax, _, _ = axes('Right')
pt = {j: z[j + '|p'][::1] for j in map(str, z['groups']) if j.startswith('RightHand')}
a_ = np.radians(SEAT); sb = t * np.cos(a_) + h * np.sin(a_); se = h * np.cos(a_) - t * np.sin(a_); SW = np.stack([np.cross(sb, -se), sb, -se], 1)
def sdf(x, hold): y = (x - (W + h * hold[0] + pa * hold[1] + t * hold[2])) @ SW; q = (y - lo) / H; return map_coordinates(dd, q.T, order=1, mode='constant', cval=.016)
soft = lambda d: -np.log(np.exp(-d * 2500).mean()) / 2500                          # a smooth smallest distance
def finger(f, a, hold, base=None):
    R = np.eye(3) if base is None else Ro.from_rotvec(base).as_matrix(); at = FJ[f][0] * MIR; o = []; q = [at]
    for k in range(3): R = R @ Ro.from_rotvec(np.radians(a[k]) * ax[f]).as_matrix(); x = (pt[f'RightHand{f}{k + 1}'] - FJ[f][k] * MIR) @ R.T + at; at = at + R @ ((FJ[f][k + 1] - FJ[f][k]) * MIR); o.append(sdf(x, hold).min()); q.append(at)
    return np.array(o) * 1000, np.array(q)
want = lambda g, k=1.: np.where(g < .3, (g - .3) * 4, (g - .3) * k)
NAT = dict(Index=(48, 72, 38), Middle=(58, 78, 42), Ring=(62, 80, 42), Pinky=(62, 74, 38)); FF = ('Index', 'Middle', 'Ring', 'Pinky')
def four(v):
    hold = v[:3] / 100; r = [want(sdf(pt['RightHand'], hold).min() * 1000, .6) * 1.5]
    for i, f in enumerate(FF): a = v[3 + 3 * i:6 + 3 * i]; g, _ = finger(f, a, hold); r += [*(want(g) * (.35, 1, 1)), *((a - NAT[f]) * .015)]; r += [max(0, a[2] - a[1]) * .1]
    r.append((hold[2] + .006) * 150); return np.hstack(r)
best = None
for h0, a0 in ((.074, 8), (.070, 0), (.078, 14), (.074, -8)):
    x0 = np.r_[h0 * 100, 1.95, -.6, np.ravel([np.array(NAT[f]) - a0 for f in FF])]; r = least_squares(four, x0, bounds=(np.r_[5.5, 1.0, -2.0, [0, 10, 5] * 4], np.r_[9.5, 3.2, 1.5, [95, 115, 85] * 4]), diff_step=1e-3, x_scale=np.r_[.3, .2, .3, [12.] * 12], max_nfev=200); best = r if best is None or r.cost < best.cost else best
v = best.x; hold = v[:3] / 100; ang = {f: [float(q) for q in v[3 + 3 * i:6 + 3 * i]] for i, f in enumerate(FF)}; print('hold mm', (hold * 1000).round(1), 'palm gap', round(sdf(pt['RightHand'], hold).min() * 1000, 2), 'cost', round(best.cost, 2)); Q = {}
for f in FF: g, Q[f] = finger(f, ang[f], hold); print(f'{f:7s}', np.round(ang[f]), 'gap mm', g.round(2))
bones = np.vstack([Q[f][i] * (1 - s) + Q[f][i + 1] * s for f in FF for i in range(3) for s in np.linspace(0, 1, 8)])
def thumb(v):
    g, q = finger('Thumb', v[3:6], hold, v[:3]); s = np.linspace(0, 1, 6)[:, None]; tb = np.vstack([q[i] * (1 - s) + q[i + 1] * s for i in (1, 2)]); d = np.linalg.norm(tb[:, None] - bones[None], axis=2).min(); tip = ((q[3] - (W + h * hold[0] + pa * hold[1] + t * hold[2])) @ SW)
    return np.r_[want(g[0], 0.), want(g[1], .5), want(g[2]) * 1.5, np.minimum(d - .0098, 0) * 2500, v[:3] * 1.2, (v[3:] - [15, 25, 25]) * .03, min(0, tip[1] + .004) * 200]
bt = min((least_squares(thumb, np.r_[np.array(x0), 15, 25, 25], bounds=(np.r_[[-1.3] * 3, -10, 0, 0], np.r_[[1.3] * 3, 50, 70, 75]), diff_step=1e-3) for x0 in ((0, 0, 0), (.4, 0, 0), (-.4, 0, 0), (0, .5, 0), (0, -.5, 0), (0, 0, .5), (0, 0, -.5), (.4, .4, -.4), (-.4, -.4, .4))), key=lambda r: r.cost); v = bt.x; ang['Thumb'] = [float(q) for q in v[3:6]]; g, q = finger('Thumb', v[3:6], hold, v[:3])
print('thumb cost', round(bt.cost, 2), 'root', np.degrees(v[:3]).round(), 'bends', v[3:].round(), 'gap mm', g.round(2)); (P / 'scripts/grip.json').write_text(json.dumps(dict(ang=ang, base=[float(q) for q in v[:3]]), indent=1)); (P / 'scripts/seat.json').write_text(json.dumps(dict(seat=[SEAT, *map(float, hold)])))
