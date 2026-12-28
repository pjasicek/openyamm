"""After slim.py: the forms of the trunk for the normal bake, in the detailed skin only (work/frozen/skinlid.npz; the slim one is kept as work/skinlid_slim.npz and always read): breast muscles with their lower edge, breast bone, belly muscles, and all ribs, shoulder blades and sinews drawn stronger. The game mesh does not change.
Afterwards bake.py Body 0/2, 1/2, bake_join.py, clean_normal.py (delete work/Body_normal_raw.png first)."""
import shutil
from geo import *
a, b = P / 'work/skinlid_slim.npz', P / 'work/frozen/skinlid.npz'
if not a.exists(): shutil.copy2(b, a)
g = dict(np.load(a)); v0 = g['Skin|v'].astype(float); f = tri(g['Skin|f']); e = edges(f); n = vnorm(v0, f); q = np.load(P / 'work/frozen/geo_Body.npz'); lab = q['lab'].astype(str); T = Tree(q['v'], q['f'].reshape(-1, 3)); base = np.array([x.split('.')[0] for x in lab]); d_, i_ = T.near(v0)[:2]; at = base[i_]; low = v0[:, 2] < 1.64
w = {k: smooth(((at == k) & low)[:, None] * 1., e, 40, .5)[:, 0] for k in ('Torso', 'Arm', 'Leg', 'Hand', 'Foot')}; x, y, z = v0.T; ax = np.abs(x); fr = ss(.05, -.35, n[:, 1]) * w['Torso']
zl = np.interp(ax, [0, .015, .040, .080, .120, .150, .175], [1.362, 1.352, 1.340, 1.336, 1.350, 1.378, 1.415]); br = ss(-.004, .014, z - zl) * (1 - ss(1.50, 1.545, z)) * (1 - ss(.150, .185, ax)) * fr      # the field of the breast muscle: no ribs drawn through it
v = smooth(v0, e, 160, .5, br * .9); step = lambda it, k, wt: (np.sum((v - smooth(v, e, it, .6)) * n, 1) * k * wt).clip(-.007, .007)
big = w['Torso'] * (1 - .8 * br); d = step(14, .9, big) + step(110, .85, big) + step(14, .8, w['Arm'] + w['Leg']) + step(90, .5, w['Arm'] + w['Leg']) + step(8, .5, w['Hand'] + w['Foot'])
d += .0080 * ss(-.003, .024, z - zl) * (1 - ss(1.385, 1.525, z)) * ss(.003, .034, ax) * (1 - ss(.135, .180, ax)) * fr      # breast muscle, edge below, running out to the collar bone
d -= .0030 * np.exp(-((z - zl + .008) / .009) ** 2) * ss(.006, .02, ax) * (1 - ss(.12, .165, ax)) * fr; d -= .0030 * np.exp(-(x / .0075) ** 2) * ss(1.33, 1.36, z) * (1 - ss(1.49, 1.53, z)) * fr      # fold under it; breast bone
bel = ss(1.055, 1.09, z) * (1 - ss(1.245, 1.285, z)) * fr; d -= .0034 * np.exp(-(x / .0075) ** 2) * bel * ss(1.128, 1.145, z); d -= .0032 * np.exp(-((ax - .060) / .011) ** 2) * bel      # middle line and outer borders of the belly muscle
for zz, h in ((1.258, .0030), (1.212, .0030), (1.166, .0026)): d -= h * np.exp(-((z - zz - .10 * ax) / .0065) ** 2) * ss(.004, .014, ax) * (1 - ss(.046, .062, ax)) * fr
for sg in (1, -1): r = np.hypot((x * sg - .100) / .0085, (z - 1.372) / .0085); d += .0022 * np.exp(-r ** 4) * fr      # nipples
bk = ss(-.05, .35, n[:, 1]) * w['Torso']      # shoulder blade: a flat plate with an edge toward the spine and a point below
sx = np.interp(z, [1.325, 1.36, 1.44, 1.49], [.092, .072, .058, .062]); d += .0060 * ss(-.006, .012, ax - sx) * (1 - ss(.125, .165, ax)) * ss(1.318, 1.348, z) * (1 - ss(1.46, 1.505, z)) * bk; d -= .0030 * np.exp(-((ax - sx + .010) / .009) ** 2) * ss(1.33, 1.36, z) * (1 - ss(1.46, 1.50, z)) * bk
d = smooth(d[:, None], e, 2, .5)[:, 0]; out = v + n * d[:, None]; m = np.sum((out - v0) * n, 1) * 1e3; g['Skin|v'] = out.astype(g['Skin|v'].dtype); np.savez_compressed(b, **g); print('FORM trunk mm', np.percentile(m[w['Torso'] > .5], [1, 50, 99]).round(1), 'limbs', np.percentile(m[(w['Arm'] + w['Leg']) > .5], [1, 50, 99]).round(1), 'vertices moved', int((np.abs(m) > .1).sum()))
