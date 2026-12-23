"""tuck_far.py <in.glb> <out.glb>: LOD2 and LOD3 get coarse cloth; what lies under other cloth moves inwards so that it does not cut through. Waistband, skirt and apron under the bodice, and skirt and apron under the waistband, 6 mm; the plugs under the arms where a sleeve covers them 4 mm; the skirt
under the apron 6 mm (LOD2) or 10 mm (LOD3); apron, pocket and scissors 2 or 4 mm outwards, the scalp under the hair 12 mm and the eyeball behind the lids 4 mm inwards. Runs after the texture transfer, which finds its texels by position."""
import sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P / 'scripts'), str(P.parents[2] / 'tools')]
import numpy as np
from scipy.spatial import cKDTree
import transfer_far as far
from build_actor_lods import read_glb, write_glb
X, T, base, ao, N, part = far.X, far.T, far.base, far.ao, far.N, far.g['part']; nm = N[part]
def hit(o, d, tri, far_):                                 # is there a triangle of tri along d within far_ metres
    e1, e2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]; p = np.cross(d, e2); det = (e1 * p).sum(1); ok = np.abs(det) > 1e-12; inv = np.where(ok, 1 / np.where(ok, det, 1), 0); s = o - tri[:, 0]; u = (s * p).sum(1) * inv; q = np.cross(s, e1); v = (q @ d) * inv; t = (e2 * q).sum(1) * inv; return bool((ok & (u >= -.01) & (v >= -.01) & (u + v <= 1.01) & (t > -.002) & (t < far_)).any())
bod = X[T[(base == 'Bodice') & (ao >= .12)]]; apr = X[T[(base == 'Apron') & (ao >= .12)]]; under = np.flatnonzero(np.isin(nm, ('Band', 'Skirt', 'Apron')) & (X[:, 1] > .85)); d = (X[under] - bod.reshape(-1, 3).mean(0)) * [1, 0, 1]; d /= np.maximum(np.linalg.norm(d, axis=1), 1e-6)[:, None]; cov = np.array([hit(o, e, bod, .04) for o, e in zip(X[under], d)]); M = np.zeros_like(X); H = np.zeros_like(X); H[under[cov]] = -d[cov]
bnd = X[T[base == 'Band']]; ub = np.flatnonzero(np.isin(nm, ('Skirt', 'Apron')) & (X[:, 1] > .80) & (X[:, 1] < 1.0)); e = (X[ub] - bod.reshape(-1, 3).mean(0)) * [1, 0, 1]; e /= np.maximum(np.linalg.norm(e, axis=1), 1e-6)[:, None]; cb = np.array([hit(o, x, bnd, .03) for o, x in zip(X[ub], e)]); H[ub[cb]] = -e[cb]; print('under the waistband', int(cb.sum()))
G = np.zeros_like(X)
for s in 'LR':
    sl = X[T[(base == 'Sleeve.' + s) & (ao >= .12)]]; gu = np.flatnonzero(nm == 'Gusset.' + s); e = X[gu] - X[T[base == 'Gusset.' + s]].reshape(-1, 3).mean(0); e /= np.maximum(np.linalg.norm(e, axis=1), 1e-6)[:, None]; cg = np.array([hit(o, x, sl, .03) for o, x in zip(X[gu], e)]); G[gu[cg]] = -e[cg]; print('plug under sleeve', s, int(cg.sum()), 'of', len(gu))
har = X[T[np.isin(base, ('Hair', 'Bun'))]]; sc = np.flatnonzero((nm == 'Skin') & (X[:, 1] > 1.45)); e_ = X[sc] - har.reshape(-1, 3).mean(0); e_ /= np.linalg.norm(e_, axis=1)[:, None]; ch = np.array([hit(o, e, har, .04) for o, e in zip(X[sc], e_)]); M[sc[ch]] = -.012 * e_[ch]; print('scalp under the hair', int(ch.sum())); sk = np.flatnonzero((nm == 'Skirt') & (X[:, 2] > 0) & (X[:, 1] < .92)); cv = np.array([hit(o, np.array([0, 0, 1.]), apr, .08) for o in X[sk]]); K = np.zeros_like(X); K[sk[cv]] = [0, 0, -1.]; A = np.zeros_like(X); A[np.isin(nm, ('Apron', 'Pocket', 'Scissors')) & (X[:, 1] < .92) & (X[:, 2] > 0)] = [0, 0, 1.]; print('under the bodice', int(cov.sum()), 'skirt under the apron', int(cv.sum())); near = cKDTree(X)
skn = X[T[base == 'Skin']]; ey = np.flatnonzero(nm == 'Eyes'); ce = np.array([hit(o, np.array([0, 0, 1.]), skn, .02) for o in X[ey]]); H2 = np.zeros_like(X); H2[ey[ce]] = [0, 0, -.004]; print('eyeball behind the lids', int(ce.sum()), 'of', len(ey))      # else a white sliver comes through the coarse lower lid
doc, binary = read_glb(Path(sys.argv[1])); binary = bytearray(binary); done = set()
import os; SET = eval(os.environ.get('TUCK', '((.006, .002, .006, .004), (.010, .004, .006, .004))'))      # skirt under apron, apron outwards, layers at the waist, plugs
for name, (k, o_, h_, g_) in zip(('M312_LOD2', 'M312_LOD3'), SET):
    for p in next(m for m in doc['meshes'] if m.get('name') == name)['primitives']:
        i = p['attributes']['POSITION']; assert i not in done; done.add(i); a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; assert 'byteStride' not in v; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); x = np.frombuffer(bytes(binary[o:o + a['count'] * 12]), 'f4').reshape(-1, 3).astype(float); dd, j = near.query(x); x = (x + (M + H2 + K * k + A * o_ + H * h_ + G * g_)[j] * (dd < 5e-5)[:, None]).astype('f4'); print(name, len(x), 'vertices, off the LOD0 mesh', int((dd >= 5e-5).sum())); binary[o:o + a['count'] * 12] = x.tobytes(); a['min'], a['max'] = x.min(0).tolist(), x.max(0).tolist()
write_glb(Path(sys.argv[2]), doc, bytes(binary))
