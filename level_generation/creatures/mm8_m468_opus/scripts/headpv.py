"""headpv.py <out.png> hi|lo|tx [px] [views az:el:cx:cz:half,...] [name=path ...]: the head at rest, quick look by ray casting (no Blender). hi: the detailed skin in grey (skin=<npz>); lo: the game mesh in grey; tx: the game mesh with colour and normal map (geo=<geo_Head.npz> maps=<folder>).
az: 0 front, -42 three-quarter from his right, -90 his right side."""
import sys
from geo import *
from PIL import Image
from scipy import ndimage
def camera(az, el, cx, cz, hw, N, c0=(0, -.10)):
    a, e = np.radians(az), np.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = un(np.cross([0, 0, 1.], d)); u = np.cross(d, r); g = (np.arange(N) + .5) / N * 2 - 1; x, y = np.meshgrid(g, -g); c = np.array([c0[0], c0[1], cz]) + r * cx; return (c + d * .8 + (x[..., None] * r + y[..., None] * u) * hw).reshape(-1, 3), -d
def light(n, p, T, back):
    K, F = un(np.array([.35, -.8, .75])), un(np.array([-.8, -.5, .2])); o = p + back * 4e-4; sh = np.isnan(T.ray(o, K, .25)[0]).astype(float); rng = np.random.default_rng(1); ao = np.zeros(len(p))
    for q in un(rng.normal(size=(20, 3))): q = q * np.where((back @ q) < 0, -1, 1)[:, None]; ao += np.isnan(T.ray(o, q, .03)[0])
    ao = (ao / 20)[:, None] ** .7; return ao * (.40 + .22 * n[:, 2:3]) + (.85 * np.clip(n @ K, 0, 1) * sh + .18 * np.clip(n @ F, 0, 1))[:, None]
def shot(X, F, T, vn, view, N, tex=None):
    o, d = camera(*view, N); t, i, _ = T.ray(o, d); t2, i2, _ = T.ray(o + [2.3e-5, 1.7e-5, 3.1e-5], d); w_ = np.isnan(t) | (t2 < t - 1e-4); t, i = np.where(w_, t2, t), np.where(w_, i2, i); hit = i >= 0; im = np.full((N * N, 3), .36); i = i[hit]; p = o[hit] + d * t[hit][:, None]; A, B, C = (X[F[i, k]] for k in range(3)); e1, e2, q = B - A, C - A, p - A; a, b, c, g, h = ((x * y).sum(1) for x, y in ((e1, e1), (e1, e2), (e2, e2), (q, e1), (q, e2))); D_ = a * c - b * b + 1e-24; v = (c * g - b * h) / D_; w = (a * h - b * g) / D_; bc = np.c_[1 - v - w, v, w]; fn = T.fn[i]; back = np.where((fn @ d > 0)[:, None], -fn, fn); n = un((vn[i] * bc[..., None]).sum(1)); col = np.full((len(i), 3), .55)
    if tex: col, n = tex(i, bc, n, col)
    im[hit] = np.clip(col ** 2.2 * light(n, p, T, back), 0, 1) ** (1 / 2.2); return im.reshape(N, N, 3)
if __name__ == '__main__':
    out, mode = sys.argv[1:3]; kw = dict(a.split('=', 1) for a in sys.argv[3:] if '=' in a); ar = [a for a in sys.argv[3:] if '=' not in a]; N = int(ar[0]) if ar else 700; views = [tuple(float(x) for x in s.split(':')) for s in (ar[1] if len(ar) > 1 else '0:0:0:1.76:.15,-42:0:0:1.76:.15,-90:0:0:1.76:.15').split(',')]
    if mode == 'hi':
        z = np.load(P / kw.get('skin', 'work/frozen/skinlid.npz')); X, F = z['Skin|v'], z['Skin|f']; k = X[F].mean(1)[:, 2] > 1.5; F = F[k]; X, F = X.astype(float), tri(F); T = Tree(X, F); vn = T.vn[F]; tex = None
    else:
        q = np.load(P / kw.get('geo', 'work/frozen/geo_Head.npz')); X, F, vn, UV = q['v'], q['f'], q['n'].reshape(-1, 3, 3), q['uv'].reshape(-1, 3, 2); b = np.load(P / 'work/frozen/geo_Body.npz'); kb = X[b['f']].mean(1)[:, 2] > 1.45; nh = len(F); F = np.vstack([F, b['f'][kb]]); vn = np.concatenate([vn, b['n'].reshape(-1, 3, 3)[kb]]); T = Tree(X, F); tex = None
        if mode == 'tx':
            M = P / kw.get('maps', 'work/maps'); C_, N_ = (np.asarray(Image.open(M / f'm468_head_{s}.png').convert('RGB'), 'f4') / 255 for s in ('basecolor', 'normal')); H = C_.shape[0]
            def tex(i, bc, n, col):
                k = i < nh; uv = (UV[i[k]] * bc[k][..., None]).sum(1); H2 = N_.shape[0]; s = lambda a, h: np.stack([ndimage.map_coordinates(a[..., j], np.stack([(1 - uv[:, 1]) * h - .5, uv[:, 0] * h - .5]), order=1, mode='nearest') for j in range(3)], -1); col[k] = s(C_, H); m = s(N_, H2) * 2 - 1; col[~k] = (.62, .70, .76)
                E1, E2 = X[F[i[k], 1]] - X[F[i[k], 0]], X[F[i[k], 2]] - X[F[i[k], 0]]; U1, U2 = UV[i[k], 1] - UV[i[k], 0], UV[i[k], 2] - UV[i[k], 0]; dt = U1[:, 0] * U2[:, 1] - U2[:, 0] * U1[:, 1]; dt = np.where(np.abs(dt) < 1e-14, 1e-14, dt)[:, None]; t = (E1 * U2[:, 1:] - E2 * U1[:, 1:]) / dt; g = n[k]; t = un(t - g * (t * g).sum(1)[:, None]); bt = np.cross(g, t) * np.sign(dt); n = n.copy(); n[k] = un(t * m[:, :1] + bt * m[:, 1:2] + g * m[:, 2:]); return col, n
    ims = [shot(X, F, T, vn, v, N, tex) for v in views]; Image.fromarray((np.concatenate(ims, 1) * 255).astype('u1')).save(out); print(out)
