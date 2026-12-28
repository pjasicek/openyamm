"""Quick lit pictures of LOD0 with the maps, without Blender (seconds): fastview.py <out.jpg> <maps dir> <tier a|b|c or 'raw'> <px> spec ... ; spec = clip:frame:azimuth:elevation:x,y,z:size[:light azimuth]. Sun, sky and highlight close to the game's.
shots(specs, maps, px) -> list of pictures for other scripts."""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image
from rast import view, vnorm
from rt import Rig, P
lin = lambda v: np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4); enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055)
def samp(im, uv):
    H, W = im.shape[:2]; x, y = np.clip(uv[:, 0] * W - .5, 0, W - 1.001), np.clip(uv[:, 1] * H - .5, 0, H - 1.001); i, j = x.astype(int), y.astype(int); fx, fy = (x - i)[:, None], (y - j)[:, None]; return (im[j, i] * (1 - fx) + im[j, i + 1] * fx) * (1 - fy) + (im[j + 1, i] * (1 - fx) + im[j + 1, i + 1] * fx) * fy
class Model:
    def __init__(s, maps, tier, rig='work/frozen/rig.npz', clips='work/frozen/clips.npz', geo='work/frozen'):
        s.r = Rig(rig); s.c = np.load(P / clips); s.g = [np.load(P / f'{geo}/geo_{w}.npz') for w in ('Body', 'Head')]; s.f = np.concatenate([g['f'] for g in s.g]); s.n = np.concatenate([g['n'] for g in s.g]); s.uv = np.concatenate([g['uv'] * [1, -1] + [0, 1] for g in s.g]); s.wh = np.repeat([0, 1], [len(g['f']) for g in s.g]); s.t = []; maps = Path(maps)
        for st in ('gog', 'gog_head'): f = maps / (f'tier_{st}_{tier}.png' if tier != 'raw' else f'{st}_basecolor.png'); rd = lambda q: np.asarray(Image.open(q).convert('RGB'), 'f4') / 255; s.t.append((lin(rd(f)), rd(maps / f'{st}_normal.png') * 2 - 1, rd(maps / f'{st}_orm.png'), lin(rd(maps / 'gog_head_emissive.png')) if st == 'gog_head' else None))
    def shot(s, spec, px, ss=2, bg=(.36, .39, .45), flat=False):
        a = spec.split(':'); clip, k, az, el = a[0], int(a[1]), float(a[2]), float(a[3]); at = np.array([float(x) for x in a[4].split(',')]); size = float(a[5]); la = float(a[6]) if len(a) > 6 else az - 40
        r = s.r; R, p = s.c[clip + '|R'], s.c[clip + '|p']; k = min(k, len(R) - 1); v = r.skin(R[k:k + 1], p[k:k + 1])[0]; A = R[k] @ r.BR.transpose(0, 2, 1); top = np.argsort(-r.W, 1)[:, :4]; M = np.einsum('vk,vkab->vab', np.take_along_axis(r.W, top, 1), A[top]); f = s.f; cn = np.einsum('tkab,tkb->tka', M[f], s.n)
        a_, e_ = math.radians(az), math.radians(el); d = np.array([math.sin(a_) * math.cos(e_), -math.cos(a_) * math.cos(e_), math.sin(e_)]); _, idx, bc, zb = view(v, f, az=az, el=el, at=at, size=size, res=px, persp=3., ss=ss, buffers=True, cull=True); sh = idx.shape; i = idx.ravel(); h = i >= 0; i = i[h]; b = bc.reshape(-1, 3)[h]
        n = (cn[i] * b[..., None]).sum(1); n /= np.linalg.norm(n, axis=1)[:, None]; uv = (s.uv[i] * b[..., None]).sum(1); V = v[f]; e1, e2 = V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]; u1, u2 = s.uv[:, 1] - s.uv[:, 0], s.uv[:, 2] - s.uv[:, 0]; de = u1[:, 0] * u2[:, 1] - u2[:, 0] * u1[:, 1]; de = np.where(np.abs(de) < 1e-12, 1e-12, de); T = ((e1 * u2[:, 1:] - e2 * u1[:, 1:]) / de[:, None])[i]; B = -((e2 * u1[:, :1] - e1 * u2[:, :1]) / de[:, None])[i]
        T = T - (T * n).sum(1)[:, None] * n; T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12; B = B - (B * n).sum(1)[:, None] * n; B -= (B * T).sum(1)[:, None] * T; B /= np.linalg.norm(B, axis=1)[:, None] + 1e-12
        C, N, O, E = np.zeros((len(i), 3)), np.zeros((len(i), 3)), np.zeros((len(i), 3)), np.zeros((len(i), 3))
        for w in (0, 1):
            m = s.wh[i] == w
            if m.any(): C[m], N[m], O[m] = (samp(s.t[w][q], uv[m]) for q in range(3))
            if w and m.any(): E[m] = samp(s.t[1][3], uv[m])
        nn = T * N[:, :1] + B * N[:, 1:2] + n * np.maximum(N[:, 2:], .05); nn /= np.linalg.norm(nn, axis=1)[:, None]; q = math.radians(la); L = np.array([math.sin(q) * .8, -math.cos(q) * .8, .75]); L /= np.linalg.norm(L); nl = np.clip(nn @ L, 0, 1); H = L + d; H /= np.linalg.norm(H); ro = np.clip(O[:, 1], .08, 1) ** 2; nh = np.clip(nn @ H, 0, 1); D = ro ** 2 / (np.pi * (nh ** 2 * (ro ** 2 - 1) + 1) ** 2); sp = np.minimum(D * .04 * O[:, 0] / .3 * .25, 3) * nl
        c = C if flat else C * ((nl * 1.55)[:, None] * [1, .97, .92] + (.42 + .22 * nn[:, 2:]) * [.92, .96, 1.05]) + sp[:, None] * 1.5 + E
        im = np.empty((sh[0] * sh[1], 3)); im[:] = lin(np.array(bg)); im[h] = c; return enc(np.clip(im.reshape(px, ss, px, ss, 3).mean((1, 3)), 0, 1))
if __name__ == '__main__':
    out, maps, tiers, px = sys.argv[1:5]; rows = []
    for t in (tiers.split(',') if ',' in tiers else [tiers]): m = Model(maps, t); rows.append(np.concatenate([m.shot(x, int(px)) for x in sys.argv[5:]], 1))
    Image.fromarray((np.concatenate(rows, 0) * 255 + .5).astype('u1')).save(out, quality=93)
