"""freeze.py now: once, on the lead's word: the accepted mesh, rig, clips and unwrap (work/uv_trial) -> work/frozen/ (rig.npz, clips.npz, geo_<set>.npz, sums.txt) and work/uv/ with the mark FROZEN. Bake, paint, far levels and export read only from there.
freeze.py trial: the same files into work/tmp/trial_frozen, to try the later steps (M222_FROZEN=<that folder>); freezes nothing.
geo_<set>: v, f (rows of rig V), uv (F,3,2; v up), n (F,3,3 corner normals: soft on skin, hair and cloth, hard edges over 50 degrees on steel and leather), part (index into parts), tri (row of rig F)."""
import hashlib, shutil, sys
from shapes import *
nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-20); mode = sys.argv[1] if len(sys.argv) > 1 else ''; assert mode in ('now', 'trial'), 'freeze.py now|trial'
D = P / ('work/frozen' if mode == 'now' else 'work/tmp/trial_frozen'); U = P / 'work/uv_trial'; assert mode == 'trial' or not (D / 'sums.txt').exists(), 'already frozen'; D.mkdir(parents=True, exist_ok=True)
SOFT = ('head', 'hair', 'collar', 'mail', 'sash', 'rag', 'belly', 'arm_L', 'arm_R', 'trunks', 'thigh', 'wrap', 'glove')
for f in ('rig.npz', 'clips.npz'): shutil.copy2(P / 'work' / f, D / f)
r = np.load(D / 'rig.npz'); V, F, names = r['V'], r['F'], [str(x) for x in r['parts']]; part = r['part'][F[:, 0]]; pn = np.array(names)[part]; fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); fu = nrm(fn); n = np.zeros_like(V); [np.add.at(n, F[:, k], fn) for k in range(3)]; n = nrm(np.where(np.linalg.norm(n, axis=1)[:, None] > 1e-14, n, [0, 0, 1.])); C = n[F].copy(); at = {}
for i in np.nonzero(~np.isin(pn, SOFT))[0]:
    for j, v in enumerate(F[i]): at.setdefault(int(v), []).append((i, j))
for q in at.values():
    i = np.array([a for a, _ in q]); near = fu[i] @ fu[i].T > np.cos(np.radians(50)); w = nrm(near @ fn[i])
    for (a, b), x in zip(q, w): C[a, b] = x
C = np.where(np.linalg.norm(C, axis=2, keepdims=True) > .5, C, fu[:, None]); got = np.zeros(len(F), int)
for s in ('Head', 'Body'): g = np.load(U / f'geo_{s}.npz'); t = g['tri']; assert t.max() < len(F) and np.abs(g['v'][g['f']] - V[F[t]]).max() < 1e-6 and (g['part'] == pn[t]).all(), f'{s}: unwrap and mesh differ, run uv.sh again'; got[t] += 1; np.savez(D / f'geo_{s}.npz', v=V, f=F[t], uv=g['uv'], n=C[t], part=part[t], tri=t); print(s, len(t), 'triangles')
assert (got == 1).all(); L = ''.join(f'{hashlib.sha256((D / f).read_bytes()).hexdigest()}  {f}\n' for f in ('rig.npz', 'clips.npz', 'geo_Head.npz', 'geo_Body.npz')); (D / 'sums.txt').write_text(L); print(L)
if mode == 'now': shutil.copytree(U, P / 'work/uv'); (P / 'work/uv/FROZEN').write_text('Never run uv.py on this folder.\n')
