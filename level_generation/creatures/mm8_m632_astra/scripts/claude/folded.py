"""Share of hanging cloth, mail and hair that in a frame looks against its own skinned normals, that is folded over itself (the game draws it dark): folded.py -> worst frame and frames over 10 % per clip, after the idea of the ogre's turned.py"""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from pose import *
from rast import vnorm
nm = N[F[:, 0]]; n0 = vnorm(V, F)
def skin_dir(m, n): t = a([m[k] for k in bind]); return np.einsum('vk,vkab,vb->va', W, t[J, :3, :3], n)
K = {k: np.isin(nm, k.split('+')) for k in ('Sleeve', 'LiningL+LiningR', 'Mantle', 'Apron', 'Scales', 'Beard', 'Bark', 'Plait', 'HairCap', 'MailCuff')}
for c, L in lengths.items():
    Z = round(L * 30) + 1; out = {k: [] for k in K}
    for i in range(Z):
        m = pose(c, L * i / max(Z - 1, 1)); v = skin_pose(m); w = v + skin_dir(m, n0); a_ = np.cross(v[F[:, 1]] - v[F[:, 0]], v[F[:, 2]] - v[F[:, 0]]); A = np.linalg.norm(a_, axis=1); q = ((w - v)[F].mean(1) * a_).sum(1) < 0
        for k, s in K.items(): out[k].append(100 * A[s & q].sum() / A[s].sum())
    print(c, ' | '.join(f'{k.split("+")[0]} {max(r):.0f}% at {np.argmax(r) / 30:.2f}s, >10: {sum(x > 10 for x in r)}' for k, r in out.items() if max(r) > 3), flush=True)
