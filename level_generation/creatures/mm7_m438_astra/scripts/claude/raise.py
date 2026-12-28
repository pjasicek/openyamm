"""raise.py <in.glb> <out.glb> <degrees>: he holds the club higher, as on the sprite. The forearm turns up about the elbow (his left-right axis) in the clips that show the stand; blows and falls blend into their own path,
so their accepted middle stays as it is. The motion of the clip itself is untouched, the turn is a constant (or a smooth weight) on top."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from common import *
from blow import patch, rx, ease, names, J
CH = ['L_Forearm', 'L_ForearmTwist', 'L_Hand', 'Sword'] + [n for n in names if n.startswith('L_Finger')]
W8 = dict(Standing=lambda f, n: 1 + 0 * f, Fidget=lambda f, n: 1 + 0 * f, Attack=lambda f, n: 1 - ease(f, 0, 6) * ease(f, n, n - 9), Hit=lambda f, n: 1 - ease(f, 0, 4) * ease(f, n, n - 6), Death=lambda f, n: 1 - ease(f, 0, 6))
src, dst, deg = sys.argv[1], sys.argv[2], float(sys.argv[3])
for i, (c, wf) in enumerate(W8.items()):
    g = G('', src if i == 0 else dst); t, m = g.world(c); M = np.stack([m[g.n[k]['name']] for k in g.j['skins'][0]['joints']], 1); r = C @ M[:, :, :3, :3] @ C.T; p = M[:, :, :3, 3] @ C.T; w = np.array([wf(f, len(t) - 1) for f in range(len(t))], float); el = p[:, J('L_Forearm')].copy()
    r /= np.linalg.norm(r, axis=2, keepdims=True)
    for f in range(len(t)):
        R = rx(-deg * w[f]); a = p[f, J('L_Hand')] - el[f]
        if (R @ a)[2] < a[2]: R = R.T
        for n in CH: k = J(n); r[f, k] = R @ r[f, k]; p[f, k] = el[f] + R @ (p[f, k] - el[f])
    patch(src if i == 0 else dst, dst, c, p, r); print(c, len(t), 'frames; hand up by mm (first, middle)', *(round(1000 * float(p[f, J('L_Hand')][2] - M[f, J('L_Hand'), :3, 3] @ C.T[:, 2]), 0) for f in (0, len(t) // 2)))
