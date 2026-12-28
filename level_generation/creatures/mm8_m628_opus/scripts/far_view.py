"""far_view.py: small software picture of a far level (work/reduce/geo_<level>.npz, with its texture if baked) or of LOD0 in any pose, orthographic, with the light of a grey day. Module for far_cmp.py, and by hand:
far_view.py <out.png> px=<height in px> zoom=<n> levels=0,1 spec...   spec = clip:frame:azimuth:elevation. One row per level."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); O = P / 'work/reduce'; M = P / 'work/maps'; _T = {}
un = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12); lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); enc = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
def tex(f):
    if f not in _T: a = lin(np.asarray(Image.open(f).convert('RGB'), 'f4') / 255); m = [a]; _T[f] = m; [m.append((m[-1][::2, ::2] + m[-1][1::2, ::2] + m[-1][::2, 1::2] + m[-1][1::2, 1::2]) / 4) for _ in range(6)]
    return _T[f]
TIER = __import__('os').environ.get('TIER', 'a'); SC = 1.
def level(l, grey=False):
    """-> list of (v, f, n (F,3,3), uv, texture, None, weights, part names per face)"""
    l = str(l); out = []; R_ = np.load(P / 'work/frozen/rig.npz', allow_pickle=True)
    if l == '0':
        for g, st in (('Body', 'm628'), ('Head', 'm628_head'), ('Bow', 'm628_bow')): z = np.load(P / f'work/frozen/geo_{g}.npz'); out.append([z['v'], z['f'], z['n'], z['uv'], None if grey else M / (f'tier_m628_m628_{TIER}.png' if g == 'Body' else f'{st}_basecolor.png'), True, R_['w'].astype(float), R_['parts'].astype(str)[z['part']]])
    else: z = np.load(O / f'geo_{l}.npz'); u = O / f'uv_{l}.npz'; t = O / f'maps/tier_{l}_m628_{TIER}.png'; ok = u.exists() and t.exists() and not grey; out.append([z['v'], z['f'], z['n'], np.load(u)['uv'] if ok else None, t if ok else None, False, z['w'], np.array([x.split('|')[0] for x in z['lab'].astype(str)])])
    return out
def pose(m, R, p, JX, S):
    """R, p joints of the frame; JX = (place, turn at rest, number of the arrow's joint, single sided?); S = the arrow's size"""
    v, f, n, uv, t, g, w, part = m; B, BR, ar = JX; T = np.einsum('jab,jcb->jac', R, BR); A = np.einsum('vj,jab->vab', w, T); x = np.einsum('vab,vb->va', A, v) + w @ (p - np.einsum('jab,jb->ja', T, B)); a = w[:, ar] > .99; x[a] = p[ar] + SC * (x[a] - p[ar]); return x, un(np.einsum('fkab,fkb->fka', A[f], n))
def axes(az, el): a, e = np.radians(az), np.radians(el); d = np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)]); r = np.array([np.cos(a), np.sin(a), 0]); return d, r, np.cross(d, r)
def picture(meshes, posed, az, el, at, size, px, ss=4, bg=(.32, .36, .42)):
    """size: metres over px pixels -> (px,px,3) linear colour, coverage"""
    N = px * ss; s = N / size; d, r, u = axes(az, el); Zb = np.full((N, N), -1e9); col = np.tile(np.array(bg, 'f4'), (N, N, 1)); sun = un(d * .5 + r * -.45 + u * .75); hit = np.zeros((N, N), bool)
    for m, (x, nn) in zip(meshes, posed):
        q = x - at; X, Y, Z = (q @ r) * s + N / 2, N / 2 - (q @ u) * s, q @ d; f = m[1]; T = np.stack([X[f], Y[f]], 2); area = (T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0]); lo = np.maximum(np.ceil(T.min(1) - .5), 0).astype(int); hi = np.minimum(np.floor(T.max(1) - .5), N - 1).astype(int); tx = None
        if m[4] is not None:
            mip = tex(m[4]); gl = None; Suv = mip[0].shape[0]; ta = np.abs((m[3][:, 1, 0] - m[3][:, 0, 0]) * (m[3][:, 2, 1] - m[3][:, 0, 1]) - (m[3][:, 1, 1] - m[3][:, 0, 1]) * (m[3][:, 2, 0] - m[3][:, 0, 0])) * Suv ** 2
        for i in np.flatnonzero((area < -1e-9 if m[5] else np.abs(area) > 1e-9) & (lo <= hi).all(1)):
            gx, gy = np.meshgrid(np.arange(lo[i, 0], hi[i, 0] + 1) + .5, np.arange(lo[i, 1], hi[i, 1] + 1) + .5); a, b, c = T[i]; w1 = ((gx - a[0]) * (c[1] - a[1]) - (gy - a[1]) * (c[0] - a[0])) / area[i]; w2 = ((b[0] - a[0]) * (gy - a[1]) - (b[1] - a[1]) * (gx - a[0])) / area[i]; w0 = 1 - w1 - w2; ok = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
            if not ok.any(): continue
            yy, xx = gy[ok].astype(int), gx[ok].astype(int); W = np.c_[w0[ok], w1[ok], w2[ok]]; z = W @ Z[f[i]]; k = z > Zb[yy, xx]
            if not k.any(): continue
            yy, xx, W = yy[k], xx[k], W[k]; Zb[yy, xx] = z[k]; hit[yy, xx] = True; n = un(W @ nn[i]); n = np.where((n @ d < 0)[:, None], -n, n); L = .42 + .25 * np.maximum(n @ u, 0) + .85 * np.maximum(n @ sun, 0)
            if m[4] is None: c_ = np.full((len(W), 3), .5) if m[7] is None or True else 0
            else:
                lv = int(np.clip(np.round(.5 * np.log2(max(ta[i] / (abs(area[i]) / 1), 1e-9))), 0, len(mip) - 1)); S = mip[lv].shape[0]; uv = W @ m[3][i]; ix, iy = np.clip((uv[:, 0] * S).astype(int), 0, S - 1), np.clip(((1 - uv[:, 1]) * S).astype(int), 0, S - 1); c_ = mip[lv][iy, ix]
            c_ = c_ * L[:, None]
            if m[4] is not None and gl is not None: lg = min(lv, len(gl) - 1); S = gl[lg].shape[0]; c_ = c_ + np.array([1., .05, .02]) * 1.5 * gl[lg][np.clip(((1 - uv[:, 1]) * S).astype(int), 0, S - 1), np.clip((uv[:, 0] * S).astype(int), 0, S - 1)]
            col[yy, xx] = c_
    a = col.reshape(px, ss, px, ss, 3).mean((1, 3)); return a, hit.reshape(px, ss, px, ss).mean((1, 3))
def poser(clips_):
    from glbpose import Fin
    m = Fin(); C = {k: m.clip(k) for k in clips_}
    def at(k, fr):
        c, i = C[k], int(fr); global SC; SC = float(c['s'][i]) if 's' in c else 1.; assert fr == i; return c['R'][i], c['p'][i]
    return at, {k: len(c['R']) for k, c in C.items()}, (m.B, m.BR, m.nm.index('Arrow')), None
if __name__ == '__main__':
    o = dict(a.split('=', 1) for a in sys.argv[2:] if '=' in a); S = [a.split(':') for a in sys.argv[2:] if '=' not in a]; px, zoom = int(o.get('px', 220)), int(o.get('zoom', 2)); at, N, JX, SWJ = poser({s[0] for s in S}); rows = []; grey = 'grey' in o; size = float(o.get('size', 2.1)); off = np.array([float(x) for x in o.get('off', '0,0,0').split(',')])
    for l in o.get('levels', '0,1').split(','):
        m = level(l, grey); r = []
        for k, fr, az, el in S:
            R, p = at(k, int(fr)); ps = [pose(x, R, p, JX, SWJ) for x in m]; c = np.array([p[0][0], p[0][1], max(p[0][2] - .05, .35) if size > 1.5 else p[0][2]]) + off; a, _ = picture(m, ps, float(az), float(el), c, size, px, int(o.get('ss', 4))); r.append(np.asarray(Image.fromarray((enc(np.clip(a, 0, 1)) * 255).astype('u1')).resize((px * zoom,) * 2, 0)))
        rows.append(np.hstack(r))
    Image.fromarray(np.vstack(rows)).save(sys.argv[1]); print(sys.argv[1])
