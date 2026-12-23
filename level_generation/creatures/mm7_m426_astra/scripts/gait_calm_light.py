#!/usr/bin/env python3
"""calm_light.py <in.glb> <out.glb> --clip NAME --set NAME.side=.8 --set NAME.quick=.66 : claude_shared/gait_calm.py with another way to calm a quick bounce, for clips only slightly over.
The shared tool replaces the whole height curve by a smooth one; where the legs are stretched that can only be done by lowering the hips everywhere (42 mm here).
This one keeps the old curve and looks for the smallest change per key (sum of squares, plus a little against jumps from key to key) that brings `quick`, counted as in gait_gate.py, to the goal and asks no leg to be longer than it is.
Nothing else differs; the shared file is imported, not changed."""
import runpy, sys
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
SH = Path(__file__).resolve().parents[3] / 'claude_shared'; sys.path.insert(0, str(SH))
src = (SH / 'gait_calm.py').read_text(); head, main = src.split("if __name__ == '__main__':"); G = {'__name__': 'calm', '__file__': str(SH / 'gait_calm.py'), '__doc__': __doc__}; exec(compile(head, 'gait_calm', 'exec'), G)
def height(rig, R, p, g, goal, v0, lim, reach):
    u, R1, p1 = G['body'](rig, R, p, g); n = len(rig.t) - 1; H = p[rig.head][:, 1].mean() / 100; room = np.full(n, 9.)
    for th, ca, fo in zip(rig.thigh, rig.calf, rig.foot):
        v = (p[fo] - p[th] - u)[:-1]; l = reach * (np.linalg.norm(p[ca] - p[th], axis=1) + np.linalg.norm(p[fo] - p[ca], axis=1))[:-1]; room = np.minimum(room, np.sqrt(np.maximum(l * l - v[:, 0] ** 2 - v[:, 2] ** 2, 0)) + v[:, 1])
    h = p1[rig.head][:-1, 1]; ts = np.linspace(0, rig.t[-1], 49)[:-1]
    def quick(x): y = np.interp(ts, rig.t, np.r_[h + x, h[0] + x[0]]) / H; a = np.abs(np.fft.rfft(y - y.mean())) * 2 / len(y); return np.sqrt((a[3:9] ** 2).sum())
    room = np.minimum(room, .02); k = 1000; up = lambda x: np.ptp(h + x) / H; top = max(up(np.zeros(n)), .6 * lim['up'])
    f = lambda z: (z ** 2).sum() + .3 * ((np.roll(z, -1) - z) ** 2).sum(); x0 = np.minimum(room, 0) * k
    r = min((minimize(f, s, method='SLSQP', bounds=[(-40, b * k) for b in room], constraints=[dict(type='ineq', fun=lambda z: goal['quick'] - quick(z / k)), dict(type='ineq', fun=lambda z: top - up(z / k))], options=dict(maxiter=400, ftol=1e-6)) for s in (x0, x0 - 5)), key=lambda r: r.fun if r.success else 1e9); assert r.success, r.message
    x = r.x / k; print('          light: hips per key (mm)', np.round(r.x).astype(int).tolist(), f'quick {quick(np.zeros(n)):.2f} > {quick(x):.2f}'); return np.r_[x, x[:1]]
G['height'] = height; G['__name__'] = '__main__'; exec(compile("if __name__ == '__main__':" + main, 'gait_calm', 'exec'), G)
