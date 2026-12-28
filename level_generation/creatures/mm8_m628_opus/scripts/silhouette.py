"""Outline of the native stand in the coordinates of the bind pose: for every height the edges seen in front, side and back view, taken back through the joint's rotation in Standing frame 0. silhouette.py"""
from solve import *
from native_sheets import load as nat
d = np.load(P / 'work/clip_Standing.npz'); R, p = d['R'][0], d['p'][0]
def show(j):
    i = ix[j]; q = p[i] * [1, -1, 1] / PX; e = Ro.from_matrix(R[i] @ BR[i].T).as_euler('xyz', degrees=True); print(f"{j:14s} stand px (l,f,u) {q.round(1)}  bind m {Bp[i].round(3)}  turned xyz {e.round(1)}")
if __name__ == '__main__':
    for j in NM[:NB]: show(j)
    for v, nm in ((0, 'front: x to his left'), (2, 'side: x forwards'), (4, 'back: x to his right')):
        a = nat(f'm628sa{v}')[..., 3] > 0; print(nm)
        for u in range(200, 0, -4):
            x = np.nonzero(a[256 - u])[0] - 128; g_ = np.split(x, np.nonzero(np.diff(x) > 1)[0] + 1) if len(x) else []; print(u, ' '.join(f'{k[0]}..{k[-1] + 1}' for k in g_), end=' | ')
        print()
