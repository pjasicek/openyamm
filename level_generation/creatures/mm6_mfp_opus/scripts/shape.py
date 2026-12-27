"""Step 1a2, after body.py / dump_body: narrower shoulders (the arms move in as they are, 15 mm a side) and a fuller, rounder bust, like the sprite. Keeps the untouched body in work/body_src.npz and work/body_rig_src.npz and always starts from it. Writes work/body.npz, work/body_rig.npz."""
import shutil
import numpy as np
from geo import *
SH, BU = .015, .004
for n in ('body', 'body_rig'):
    if not (P / f'work/{n}_src.npz').exists(): shutil.copyfile(P / f'work/{n}.npz', P / f'work/{n}_src.npz')
B = Mesh.load(P / 'work/body_src.npz'); g = dict(np.load(P / 'work/body_rig_src.npz')); bn = [str(x) for x in g['bn']]; W = g['W']
share = lambda *k: W[:, [i for i, n in enumerate(bn) if any(q in n for q in k)]].sum(1)
ARM = ('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'); arm = share(*ARM)
LEG = ('upperleg', 'lowerleg', 'foot', 'toe')
def hips(p, arm):
    """hips 5 % narrower, feet 18 mm further in on each side"""
    q = p.copy(); z = p[:, 2]; k = 1 - arm; q[:, 0] *= 1 - .05 * ss(.62, .78, z) * ss(1.02, .92, z) * k; q[:, 0] -= np.sign(p[:, 0]) * .018 * ss(.80, .40, z) * k * ss(.0, .03, np.abs(p[:, 0])); return q
def move(p, arm):
    x, z = np.abs(p[:, 0]), p[:, 2]; w = ss(.055, .150, x) * (arm + (1 - arm) * ss(1.10, 1.22, z)) * np.maximum(ss(1.40, 1.33, z), arm); q = p.copy(); q[:, 0] -= np.sign(p[:, 0]) * SH * w; return hips(q, arm)
v, f, c = B.p['Body']; v = move(v, arm)
for sg in (1, -1):
    u = v[:, 0] * sg - .076; h = v[:, 2] - 1.160; b = BU * np.exp(-(u / .043) ** 2 - (h / np.where(h > 0, .055, .038)) ** 2) * ss(-.02, -.055, v[:, 1]) * (1 - ss(.1, .5, arm)); v += b[:, None] * un(np.array([sg * .22, -1., -.04]))
J0, JT0 = ({n: x for n, x in zip(bn, move(q, np.where([n.startswith('shoulder') for n in bn], z_, np.array([float(any(k in n for k in ARM)) for n in bn]))))} for q, z_ in ((g['J'], 0.), (g['JT'], 1.)))
for k, sg in (('L', 1), ('R', -1)):                          # slimmer upper arms, a round cap on the shoulder instead of a slope
    a, b, w_ = (J0[n + '.' + k] for n in ('upperarm01', 'lowerarm01', 'wrist')); own = share(*(q + '.' + k for q in ('upperarm01', 'upperarm02', 'lowerarm01', 'lowerarm02'))) * (v[:, 0] * sg > 0); t1 = (v - a) @ (b - a) / ((b - a) @ (b - a)); t2 = (v - b) @ (w_ - b) / ((w_ - b) @ (w_ - b)); t = np.where(t1 < 1, t1, 1 + np.clip(t2, 0, 1)); c0 = np.where((t1 < 1)[:, None], a + np.outer(t1, b - a), b + np.outer(np.clip(t2, 0, 1), w_ - b)); s = np.interp(t, [.08, .3, .55, .85, 1.05, 1.5, 1.95], [1, .92, .86, .86, .90, .93, 1.]); v = v + (v - c0) * ((s - 1) * own)[:, None]
    n = vnorm(v, tri(np.asarray(f)))
    for c1, rr, h in ((a + [.020 * sg, 0, .020], (.036, .050, .034), .0095), (np.array([.112 * sg, -.004, 1.284]), (.036, .042, .030), .0085)): v = v + n * (h * np.exp(-(((v - c1) / rr) ** 2).sum(1)))[:, None]
B.p['Body'] = (v, f, c); B.save(P / 'work/body.npz'); ja = np.array([float(any(q in n for q in ARM)) for n in bn])
g['J'], g['JT'] = move(g['J'], ja), move(g['JT'], np.where([n.startswith('shoulder') for n in bn], 1., ja)); np.savez(P / 'work/body_rig.npz', **g)
print('shoulders', round(float(np.abs(v[(v[:, 2] > 1.15) & (v[:, 2] < 1.3), 0]).max() * 2), 3), 'm wide; bust front', round(float(v[(np.abs(v[:, 2] - 1.16) < .05), 1].min()), 3))
