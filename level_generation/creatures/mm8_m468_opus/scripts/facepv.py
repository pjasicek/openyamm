"""facepv.py <out.png> [px] [yaw,yaw..] [cx,cz,half m] [light]: quick look at the head with the maps of work/maps, Standing pose, by ray casting (no Blender). light: day (key from high left in front + sky) or flat."""
import sys
from geo import *
import rt
from PIL import Image
from scipy import ndimage
out = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 700; yaws = [float(x) for x in (sys.argv[3] if len(sys.argv) > 3 else '0,-42,-90').split(',')]; cx, cz, hw = (float(x) for x in (sys.argv[4] if len(sys.argv) > 4 else '0,1.52,.16').split(',')); light = sys.argv[5] if len(sys.argv) > 5 else 'day'; M = Path(sys.argv[6]) if len(sys.argv) > 6 else P / 'work/maps'
r = rt.Rig('work/frozen/rig.npz'); C = np.load(P / 'work/frozen/clips.npz'); X = r.skin(C['Standing|R'][:1], C['Standing|p'][:1])[0]; F, UV, S, NO = [], [], [], []
for s, w in enumerate(('Body', 'Head')): q = np.load(P / f'work/frozen/geo_{w}.npz'); F.append(q['f']); UV.append(q['uv'].reshape(-1, 3, 2)); S.append(np.full(len(q['f']), s))
F, UV, S = (np.concatenate(x) for x in (F, UV, S)); T = Tree(X, F); vn = vnorm(X, F); tx = [np.asarray(Image.open(M / f).convert('RGB'), 'f4') / 255 for f in ('m468_basecolor.png', 'm468_head_basecolor.png')]; ims = []
for a in yaws:
    a = np.radians(a); fw = np.array([-np.sin(a), np.cos(a), 0]); rt_ = np.array([np.cos(a), np.sin(a), 0]); up = np.array([0, 0, 1.]); g = (np.arange(N) + .5) / N * 2 - 1; u, v = np.meshgrid(g, -g); c = X[F[S == 1]].reshape(-1, 3).mean(0) * [1, 1, 0] + [cx, 0, cz]; o = c - fw * 1.5 + (u[..., None] * rt_ + v[..., None] * up) * hw; o = o.reshape(-1, 3); t, i, _ = T.ray(o, fw)[:3]; hit = np.isfinite(t) & (t < 5) & (i >= 0); im = np.full((N * N, 3), .52); i = i[hit]; p = o[hit] + fw * t[hit][:, None]
    A, B_, C_ = (X[F[i, k]] for k in range(3)); e1, e2, d = B_ - A, C_ - A, p - A; d00, d01, d11, d20, d21 = ((x * y).sum(1) for x, y in ((e1, e1), (e1, e2), (e2, e2), (d, e1), (d, e2))); den = d00 * d11 - d01 ** 2 + 1e-20; b1 = (d11 * d20 - d01 * d21) / den; b2 = (d00 * d21 - d01 * d20) / den; b = np.c_[1 - b1 - b2, b1, b2]
    uv = (UV[i] * b[..., None]).sum(1); n = un((vn[F[i]] * b[..., None]).sum(1)); col = np.zeros((len(i), 3))
    for s in (0, 1): k = S[i] == s; H = tx[s].shape[0]; q = np.stack([(1 - uv[k, 1]) * H - .5, uv[k, 0] * H - .5]); col[k] = np.stack([ndimage.map_coordinates(tx[s][..., j], q, order=1, mode='nearest') for j in range(3)], -1)
    lin = col ** 2.2; K = un(np.array([.35, -.8, .75])); sh = 1.0 if light == 'flat' else (.42 + .22 * n[:, 2] + .95 * np.clip(n @ K, 0, 1))[:, None]; im[hit] = np.clip(lin * sh, 0, 1) ** (1 / 2.2); ims.append(im.reshape(N, N, 3))
Image.fromarray((np.concatenate(ims, 1) * 255).astype('u1')).save(out); print(out)
