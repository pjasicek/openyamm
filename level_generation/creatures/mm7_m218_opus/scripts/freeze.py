"""Once, on the lead's word: the accepted mesh, rig, clips and unwrap -> work/frozen/ (rig.npz, clips.npz, geo_Head.npz, geo_Body.npz, sums.txt) and work/uv/ with the mark FROZEN. Bake, paint, far levels and export read only from there.
geo_<set>: v, f (rows of rig V), uv (F,3,2; v up), n (F,3,3 corner normals: soft on skin, hair, twigs and gem; hard edges over 50 degrees on the other parts), part (index into parts), tri (row of rig F). freeze.py normals: writes only the normals again."""
import hashlib, shutil, sys
import headgear
from shapes import *
nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-20)
D = P / 'work/frozen'; U = P / 'work/uv'; again = sys.argv[1:] == ['normals']; assert again or not (D / 'sums.txt').exists(), 'already frozen'
if not again:
    D.mkdir(exist_ok=True); shutil.copytree(P / 'work/uv_new', U); (U / 'FROZEN').write_text('Never run uv.py or uv_sew.py on this folder.\n')
    for f in ('rig.npz', 'clips.npz', 'low.npz'): shutil.copy2(P / 'work' / f, D / f)
r = np.load(D / 'rig.npz'); V, F, names = r['V'], r['F'], [str(x) for x in r['parts']]; part = r['part'][F[:, 0]]; pn = np.array(names)[part]; fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); fu = nrm(fn); n = np.zeros_like(V); [np.add.at(n, F[:, k], fn) for k in range(3)]; n = nrm(np.where(np.linalg.norm(n, axis=1)[:, None] > 1e-14, n, [0, 0, 1.])); lip = np.load(D / 'low.npz')['lip']; from scipy.ndimage import gaussian_filter1d; n[lip] = nrm(gaussian_filter1d(n[lip], 2., axis=0, mode='nearest')); C = n[F].copy()
soft = np.isin(pn, ('skin', 'hair', 'twigs', 'gem', 'stalks')); at = {}; [at.setdefault(int(v), []).append((i, j)) for i in np.nonzero(~soft)[0] for j, v in enumerate(F[i])]
for q in at.values():
    i = np.array([a for a, _ in q]); near = fu[i] @ fu[i].T > np.cos(np.radians(50)); w = nrm(near @ fn[i])
    for (a, b), x in zip(q, w): C[a, b] = x
m = pn == 'twigs'; q = np.unique(F[m]); bn = np.zeros_like(V); bn[q] = headgear.bush_normals(Skin(), V[q]); C[m] = bn[F[m]]; assert np.linalg.norm(C, axis=2).min() > .9
got = np.zeros(len(F), int)
for s in ('Head', 'Body'): g = np.load(U / f'geo_{s}.npz'); t = g['tri']; got[t] += 1; assert np.abs(g['v'][g['f']] - V[F[t]]).max() < 1e-6 and (g['part'] == pn[t]).all(), s; np.savez(D / f'geo_{s}.npz', v=V, f=F[t], uv=g['uv'], n=C[t], part=part[t], tri=t); print(s, len(t), 'triangles', {str(k): int(c) for k, c in zip(*np.unique(pn[t], return_counts=True))})
assert (got == 1).all(); L = ''.join(f'{hashlib.sha256((D / f).read_bytes()).hexdigest()}  {f}\n' for f in ('rig.npz', 'clips.npz', 'geo_Head.npz', 'geo_Body.npz')); (D / 'sums.txt').write_text(L); print(L)
