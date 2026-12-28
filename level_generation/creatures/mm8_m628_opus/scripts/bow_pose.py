"""Skins the bow for the pictures: work/bow_pose.npz with the vertices at rest, half and full draw (the arrow on the string when drawn). full_side.png beside the sprite's m628af2."""
import numpy as np
from bow import *
d = np.load(P / 'work/bow.npz'); v, w = d['v'], d['w']; A = JX['Arrow']; out = {}
def skin(R, p, s):
    q = np.einsum('vj,jab,vb->va', w, R, v, optimize=True) + w @ (p - np.einsum('jab,jb->ja', R, JP)); a = w[:, A] == 1; q[a] = p[A] + s * (v[a] - JP[A]) @ R[A].T; return q
for k, y in (('rest', None), ('half', .38), ('full', DRAW)):
    R, p, t = pose(None if y is None else [0, y, NOCKZ]); s = float(d['clip'])
    if y is not None: s = 1.; z = np.array([-ARX * 0 + .022, -.030, .0835]) - np.array([0, y, NOCKZ]); z /= np.linalg.norm(z); x = np.array([1., 0, 0]); x -= (x @ z) * z; x /= np.linalg.norm(x); R[A] = np.stack([x, np.cross(z, x), z], 1); p[A] = [0, y, NOCKZ]
    out[k] = skin(R, p, s); print(k, t)
np.savez(P / 'work/bow_pose.npz', f=d['f'], m=d['m'], mats=d['mats'], **out)
