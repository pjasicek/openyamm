"""Paint, step 1: the accepted shape -> work/frozen (once): body.npz and Sword.npz (v, f, part per vertex, parts, crease per part, w, names) and the detailed parts s_*.npz. UVs, bakes and paint read only from there;
clips may still change, joints and parts may not. freeze.py go"""
import hashlib, shutil, sys
import rig, cutlass
from rig import *
F = P / 'work/frozen'
if sys.argv[1:] != ['go']: sys.exit('freezes for good: freeze.py go')
if (F / 'body.npz').exists(): sys.exit('already frozen')
F.mkdir(parents=True, exist_ok=True)
for f in rig.FILES: shutil.copy2(P / f'work/s_{f}.npz', F / f's_{f}.npz')
def pack(parts, names, J_):
    V, T, PT, W, n0 = [], [], [], [], 0
    for i, (v, f, _, j, _a) in enumerate(parts): V.append(v); T.append(np.asarray(f) + n0); PT.append(np.full(len(v), i)); w = np.zeros((len(v), J_)); w[:] = np.eye(J_)[j] if np.ndim(j) == 0 else j; W.append(w); n0 += len(v)
    return dict(v=np.concatenate(V), f=np.concatenate(T), part=np.concatenate(PT), w=np.concatenate(W), parts=np.array(names), crease=np.array([p[4] for p in parts], float))
q, n = body(); np.savez(F / 'body.npz', names=np.array(J), jx=JX, **pack(q, n, len(J))); c = [(v, f, m, 0, a) for v, f, m, _, a in cutlass.parts]; np.savez(F / 'Sword.npz', names=np.array(['Sword']), **pack(c, ['blade', 'guard', 'block', 'grip', 'pommel'], 1))
s = ''.join(f'{hashlib.sha256(x.read_bytes()).hexdigest()}  {x.name}\n' for x in sorted(F.glob('*.npz'))); (F / 'sums.txt').write_text(s); print(s, sum(len(p[1]) for p in q), 'triangles', sum(len(p[1]) for p in c), 'cutlass')
