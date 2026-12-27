"""lod0.py <targets> <mm,degrees,uv mm>: tries LOD0 with fewer faces: only what stays within the limits in every pose; head, eyes, ears, hair, helmet, comb, hands, armholes and everything that bends stay exact; hidden faces are free. -> $LODW/LOD0.npz"""
import sys, subprocess
from collapse import *
hidden = sky < .06; dom = np.sort(WT, 1)[:, ::-1]; bends = (dom[:, 0] < .97)[F].any(1); part = is_('head', 'hair', 'comb', 'helmet', 'glove', 'buckle', 'studs'); lock = part | (bends & ~hidden)
d0 = skeleton_glb(); d0.d['meshes'][0]['primitives'] = [d0.prim(V, F[m], N[m], UV[m], 0, WT) for m in (~HEADF, HEADF)]; d0.write(W / 'near.glb'); print('faces', len(F), 'hidden', int(hidden.sum()), 'bending', int(bends.sum()), 'locked', int(lock.sum())); w = np.ones(len(F)); w[hidden] = .1; o = np.r_[np.flatnonzero(~HEADF), np.flatnonzero(HEADF)]
np.savez(W / 'LOD0_w.npz', w=w[o], lock=lock[o], drop=np.zeros(len(F), bool), free=hidden[o])
subprocess.run([VPY, '-W', 'ignore', '-B', P / 'scripts/qem.py', W / 'near.glb', 'Soldier', W / 'LOD0.npz', sys.argv[1], '--weights', W / 'LOD0_w.npz', '--guard', sys.argv[2]], check=True)
c = table(W, ['LOD0'])
for n, i in zip(PN, range(len(PN))): print('%-10s' % n, int((PT == i).sum()), *[int(v[i]) for v in c.values()], 'hidden', int((hidden & (PT == i)).sum()), 'locked', int((lock & (PT == i)).sum()))
