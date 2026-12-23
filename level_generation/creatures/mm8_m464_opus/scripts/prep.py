"""Step 5a: work/final.npz from work/rig.npz: vertices, faces, parts, weights, shading normals (normals.py) and per face the density class of the texel plan. Read by uv.py, bake.py, project_paint.py, export.py."""
from geo import *
import normals
g = np.load(P / 'work/rig.npz'); PN = [str(x) for x in g['parts']]; v, f, pt = g['v'], g['f'], g['part']; nrm = np.zeros_like(v); dens = np.ones(len(f))
W = {'Jacket': 1.6, 'Collar': 1.3, 'Sash': 1.1, 'TabGreen': 1.1, 'TabBlack': 1.1, 'TabLow': 1.1, 'Hand': 1.25, 'Studs': 1.2, 'Boot': 1.0, 'Trousers': .85, 'Sleeve': .9, 'Top': .75, 'Jacket.lining': .4, 'Sole': .5, 'Heel': .6, 'Eye': 1.6, 'Hair': .75, 'Head': 1.2}
stripe = np.zeros(len(f), bool); fp = pt[f[:, 0]]
for i, n in enumerate(PN):
    m = np.flatnonzero(pt == i); assert (np.diff(m) == 1).all(); k = fp == i; nrm[m] = normals.part(n, v[m], f[k] - m[0]); dens[k] = W.get(n, W.get(n.split('.')[0], 1))
    if n == 'Trousers': c = v[f[k]].mean(1); a = np.degrees(np.arctan2(np.abs(c[:, 0]) - .09, -c[:, 1])); s = (np.abs(a - 90) < 30) & (np.abs(c[:, 0]) > .1); stripe[np.flatnonzero(k)[s]] = True
dens[stripe] = 1.6; bad = np.linalg.norm(nrm, axis=1) < .5; print('normals replaced', bad.sum()); nrm[bad] = [0, 0, 1]
z = P / 'work/frozen/final.npz'
if z.exists(): z = np.load(z); assert np.array_equal(z['f'], f) and np.abs(z['v'] - v).max() < 1e-6, 'shape differs from the frozen layout'; dens, stripe = z['dens'], z['stripe']
for i, d in ((1549, .0016), (1533, .0016), (1548, .0008)): v[i] = v[i] + nrm[i] * d / np.linalg.norm(nrm[i])      # inside of the collar came through its outside on the left; topology and UVs unchanged
import fringe
for x_, z_, up_ in ((-.0252, 1.5290, .0006), (-.0280, 1.5287, .0007)): i = np.linalg.norm(v - np.array([x_, -.1192, z_]), axis=1).argmin(); assert abs(v[i, 2] - z_) < 2e-4 and abs(v[i, 0] - x_) < 2e-4; v[i, 2] += up_      # a thin triangle under the right eye was turned over: the hair-thin scratch
v = fringe.move(v, f, pt, g['parts']); hm = np.flatnonzero(pt == PN.index('Hair')); hk = fp == PN.index('Hair'); nh = normals.part('Hair', v[hm], f[hk] - hm[0]); ok = np.linalg.norm(nh, axis=1) > .5; nrm[hm[ok]] = nh[ok]
np.savez(P / 'work/final.npz', v=v, f=f, part=pt, parts=np.array(PN), w=g['w'], names=g['names'], parent=g['parent'], pos=g['pos'], R=g['R'], nrm=nrm, dens=dens, stripe=stripe); print('FINAL', len(f), 'triangles, stripe', stripe.sum(), 'height', v[:, 2].max().round(4))
