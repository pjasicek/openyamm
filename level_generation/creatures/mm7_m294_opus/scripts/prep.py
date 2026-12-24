"""Step 5a: work/final.npz from work/rig.npz: vertices, faces, parts, weights, shading normals (normals.py) and per face the density class of the texel plan. Read by uv.py, bake.py, project_paint.py, compose.py, export.py."""
from geo import *
import normals
g = np.load(P / 'work/rig.npz'); PN = [str(x) for x in g['parts']]; v, f, pt = g['v'], g['f'], g['part']; nrm = np.zeros_like(v); dens = np.ones(len(f)); nc = np.zeros((len(f), 3, 3)); fp = pt[f[:, 0]]
W = {'Head': 1.25, 'Hand': 1.35, 'Nails': 1.2, 'Eye': 1.6, 'Tunic': 1.1, 'Tunic.skirtlining': .4, 'Tunic.collarlining': .5, 'Tunic.cufflining': .4, 'Leggings': .7, 'Boot': 1.05, 'Band': 1.15, 'Heel': .8, 'Capelet': .8, 'Cape': .55, 'Hair': .95, 'Locks': .95, 'Strap': .8, 'Jewel': 2.2}
for i, n in enumerate(PN):
    m = np.flatnonzero(pt == i); assert (np.diff(m) == 1).all(); k = fp == i; nrm[m] = normals.part(n, v[m], f[k] - m[0]); nc[k] = normals.corners(n, v[m], f[k] - m[0], nrm[m]); q = n[:-2] if n[-2:] in ('.L', '.R') else n; dens[k] = W.get(q, W.get(q.split('.')[0], 1))
bad = np.linalg.norm(nrm, axis=1) < .5; print('normals replaced', bad.sum()); nrm[bad] = [0, 0, 1]; nc[np.linalg.norm(nc, axis=2) < .5] = [0, 0, 1]; z = P / 'work/frozen/final.npz'
if z.exists(): z = np.load(z); assert np.array_equal(z['f'], f) and np.abs(z['v'] - v).max() < 1e-6, 'shape differs from the frozen layout'; dens = z['dens']
np.savez(P / 'work/final.npz', v=v, f=f, part=pt, parts=np.array(PN), w=g['w'], names=g['names'], parent=g['parent'], pos=g['pos'], R=g['R'], nrm=nrm, nrmc=nc, dens=dens); print('FINAL', len(f), 'triangles, height', v[:, 2].max().round(4))
