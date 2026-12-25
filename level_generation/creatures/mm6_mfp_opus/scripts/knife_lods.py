"""knife_lods.py <knife.glb with LOD0> <out>: adds LOD1 to LOD3 of the knife, built from the same outline (knife.py) with fewer sections; same texture and planar UVs as knife_export.py; LOD0 and pictures stay byte for byte."""
import sys; from pathlib import Path; import numpy as np; A = sys.argv[1:]; sys.argv[1:] = []
import knife as KN; from knife import *; from glblib import Glb
K = 1.648 / float(np.load(P / 'work/frozen/rig.npz')['v'][:, 2].max()); X0, Y0, W, WX = 184., 20., 720., 150.
def blade(s):
    s = np.asarray(s, float); a, r, e = (loc2(spline(q, 0, s)) for q in (SP, RI, ED)); t = .0021 * np.clip(s / .10, .12, 1) ** .7; z = lambda q, h: np.c_[q, h]; G = np.array([z(a, 0 * t), z(r, t), z(e, 0 * t), z(r, -t)]).transpose(1, 0, 2); v, f = grid(G, cap0=False, cap1=True); return v, outward(v, f)
def hand(xs, S, prof, c0=False, c1=False):
    xs = np.asarray(xs, float); c = loc2(np.stack([np.interp(xs, CEN[:, 1], CEN[:, 0]), xs], 1)); hw = np.interp(xs, CEN[:, 1], HWD) * MM * np.asarray(prof) / math.cos(math.pi / S) ** .5; a = np.linspace(0, TW, S, endpoint=False) + math.pi / S; v, f = grid(np.array([np.c_[np.full(S, p[0]), p[1] + np.cos(a) * h, np.sin(a) * h * .80] for p, h in zip(c, hw)]), cap0=c0, cap1=c1); return v, outward(v, f)
LV = {1: dict(Blade=blade([0, .10, .24, .42, .58, .78, 1]), Ferrule=hand([458, 500], 5, [1.05, 1.08], True), Grip=hand([496, 560, 625, 688], 5, [.98, 1.04, 1.04, .98]), Pommel=hand([682, 693, 703, 713], 5, [1.02, 1.36, 1.36, .4], True, True)),
      2: dict(Blade=blade([0, .18, .46, 1]), Ferrule=hand([458, 500], 4, [1.05, 1.08]), Grip=hand([496, 600, 688], 4, [.98, 1.04, 1.]), Pommel=hand([682, 697, 713], 4, [1.02, 1.38, .5], False, True)),
      3: dict(Blade=blade([0, .42, 1]), Grip=hand([458, 688, 713], 3, [1.04, 1.12, .95], False, True))}
g = Glb(A[0]); m0 = g.d['meshes'][0]; base = m0['name'].replace('_LOD0', ''); ids = []
for l, parts_ in LV.items():
    VV, NN, UV = [], [], []
    for name, (v, fa) in parts_.items():
        F = np.array([(p[0], p[i], p[i + 1]) for p in fa for i in range(1, len(p) - 1)]); T = v[F]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); k = np.linalg.norm(fn, axis=1) > 1e-12; F, T, fn = F[k], T[k], fn[k]; un_ = fn / np.linalg.norm(fn, axis=1)[:, None]; N = np.empty_like(T)
        for t in range(len(F)):
            for k in range(3): r = (F == F[t, k]).any(1); r &= un_ @ un_[t] > (.80 if name == 'Blade' else .2); s = fn[r].sum(0); N[t, k] = s / np.linalg.norm(s)
        p = T.reshape(-1, 3)[:, :2] @ np.stack([KN._ax, KN._ay]) / MM + O
        if name == 'Blade': p[:, 1] = 466 - (466 - p[:, 1]) / 1.10
        VV.append(T.reshape(-1, 3) * K); NN.append(N.reshape(-1, 3)); UV.append(np.c_[(p[:, 0] - X0) / WX, (p[:, 1] - Y0) / W])
    key, inv = np.unique(np.c_[np.vstack(VV), np.vstack(NN), np.vstack(UV)].round(6), axis=0, return_inverse=True); n = key[:, 3:6] / np.linalg.norm(key[:, 3:6], axis=1)[:, None]; ids.append(len(g.d['meshes']))
    g.d['meshes'].append(dict(name=f'{base}_LOD{l}', primitives=[dict(attributes=dict(POSITION=g.add(key[:, :3], 'VEC3', mm=True), NORMAL=g.add(n, 'VEC3'), TEXCOORD_0=g.add(key[:, 6:], 'VEC2')), indices=g.add(inv.reshape(-1, 1), 'SCALAR', 5123), material=0)]))
    w = np.concatenate(VV); print(f'LOD{l}', len(w) // 3, 'triangles', {k: len(v) // 3 for k, v in zip(parts_, VV)}, 'box mm', (w.min(0) * 1000).round(1), (w.max(0) * 1000).round(1))
m0.setdefault('extras', {})['openyamm_lods'] = ids; v0 = g.acc(m0['primitives'][0]['attributes']['POSITION']); print('LOD0', g.d['accessors'][m0['primitives'][0]['indices']]['count'] // 3, 'box mm', (v0.min(0) * 1000).round(1), (v0.max(0) * 1000).round(1)); g.write(A[1]); print('WROTE', A[1])
