"""far_view.py: small software picture of a far level (work/reduce/geo_<level>.npz, with its texture if baked) or of LOD0 in any pose, orthographic, with the light of a grey day. Module for far_cmp.py, and by hand:
far_view.py <out.png> px=<height in px> zoom=<n> levels=0,1 spec...   spec = clip:frame:azimuth:elevation; frame may end in .5 (blended as in the game). One row per level."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); O = P / 'work/reduce'; M = P / 'work/maps'; _T = {}
un = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12); lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); enc = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
def tex(f):
    if f not in _T: a = lin(np.asarray(Image.open(f).convert('RGB'), 'f4') / 255); m = [a]; _T[f] = m; [m.append((m[-1][::2, ::2] + m[-1][1::2, ::2] + m[-1][::2, 1::2] + m[-1][1::2, 1::2]) / 4) for _ in range(6)]
    return _T[f]
def level(l, grey=False):
    """-> list of (v, f, n (F,3,3), uv, texture, glow, weights, sword?)"""
    l = str(l); out = []
    if l == '0':
        w = np.load(P / 'work/frozen/body.npz')['w']
        for g, st in (('Body', 'ske'), ('Head', 'ske_head'), ('Sword', 'ske_sword')): z = np.load(P / f'work/frozen/geo_{g}.npz'); out.append([z['v'], z['f'], z['n'], z['uv'], None if grey else M / f'{st}_basecolor.png', M / 'ske_head_glow.png' if g == 'Head' and not grey else None, None if g == 'Sword' else w, z['part']])
    else:
        for k, sw in ((l, 0), ('w' + l[0], 1)):
            z = np.load(O / f'geo_{k}.npz'); u = O / f'uv_{k}.npz'; t = O / f'maps/{k}_basecolor.png'; ok = u.exists() and t.exists() and not grey; out.append([z['v'], z['f'], z['n'], np.load(u)['uv'] if ok else None, t if ok else None, O / f'maps/{k}_glow.png' if ok and not sw else None, None if sw else z['w'], None])
    return out
FLAT = dict(Teeth=(.62, .55, .42), Eye=(1., .05, .03), Dark=(.012, .01, .008), Pad=(.012, .01, .008), Sword=(.25, .12, .06))
def flat(l, only=None):
    """like level(), but one plain colour per material (bone, teeth, eyes, the dark, cutlass): shapes and parts without any paint. only: that material white, the rest black"""
    ms = level(l, True); PN = np.load(P / 'work/frozen/body.npz')['parts'].astype(str)
    for k, m in enumerate(ms):
        lab = np.array(['Sword'] * len(m[1])) if m[6] is None else np.array([x.split('.')[0] for x in (PN[m[7]] if str(l) == '0' else np.load(O / f'geo_{l}.npz')['lab'].astype(str))]); m.append(np.array([FLAT.get(x, (.42, .36, .26)) for x in lab]) if only is None else np.repeat((lab == only)[:, None].astype(float), 3, 1))
    return ms
def pose(m, R, p, JX, SWJ):
    v, f, n, uv, t, g, w, part = m[:8]
    if w is None: return v @ R[SWJ].T + p[SWJ], n @ R[SWJ].T
    A = np.einsum('vj,jab->vab', w, R); x = np.einsum('vab,vb->va', A, v) + w @ (p - np.einsum('jab,jb->ja', R, JX)); return x, un(np.einsum('fkab,fkb->fka', A[f], n))
def axes(az, el): a, e = np.radians(az), np.radians(el); d = np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)]); r = np.array([np.cos(a), np.sin(a), 0]); return d, r, np.cross(d, r)
def picture(meshes, posed, az, el, at, size, px, ss=4, bg=(.32, .36, .42)):
    """size: metres over px pixels -> (px,px,3) linear colour, coverage"""
    N = px * ss; s = N / size; d, r, u = axes(az, el); Zb = np.full((N, N), -1e9); col = np.tile(np.array(bg, 'f4'), (N, N, 1)); sun = un(d * .5 + r * -.45 + u * .75); hit = np.zeros((N, N), bool)
    for m, (x, nn) in zip(meshes, posed):
        q = x - at; X, Y, Z = (q @ r) * s + N / 2, N / 2 - (q @ u) * s, q @ d; f = m[1]; T = np.stack([X[f], Y[f]], 2); area = (T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0]); lo = np.maximum(np.ceil(T.min(1) - .5), 0).astype(int); hi = np.minimum(np.floor(T.max(1) - .5), N - 1).astype(int); tx = None
        if m[4] is not None:
            mip = tex(m[4]); gl = tex(m[5]) if m[5] else None; Suv = mip[0].shape[0]; ta = np.abs((m[3][:, 1, 0] - m[3][:, 0, 0]) * (m[3][:, 2, 1] - m[3][:, 0, 1]) - (m[3][:, 1, 1] - m[3][:, 0, 1]) * (m[3][:, 2, 0] - m[3][:, 0, 0])) * Suv ** 2
        for i in np.flatnonzero((np.abs(area) > 1e-9) & (lo <= hi).all(1)):
            gx, gy = np.meshgrid(np.arange(lo[i, 0], hi[i, 0] + 1) + .5, np.arange(lo[i, 1], hi[i, 1] + 1) + .5); a, b, c = T[i]; w1 = ((gx - a[0]) * (c[1] - a[1]) - (gy - a[1]) * (c[0] - a[0])) / area[i]; w2 = ((b[0] - a[0]) * (gy - a[1]) - (b[1] - a[1]) * (gx - a[0])) / area[i]; w0 = 1 - w1 - w2; ok = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
            if not ok.any(): continue
            yy, xx = gy[ok].astype(int), gx[ok].astype(int); W = np.c_[w0[ok], w1[ok], w2[ok]]; z = W @ Z[f[i]]; k = z > Zb[yy, xx]
            if not k.any(): continue
            yy, xx, W = yy[k], xx[k], W[k]; Zb[yy, xx] = z[k]; hit[yy, xx] = True; n = un(W @ nn[i]); n = np.where((n @ d < 0)[:, None], -n, n); L = .42 + .25 * np.maximum(n @ u, 0) + .85 * np.maximum(n @ sun, 0)
            if m[4] is None: c_ = np.full((len(W), 3), .5) if len(m) < 9 else np.repeat(m[8][i][None], len(W), 0)
            else:
                lv = int(np.clip(np.round(.5 * np.log2(max(ta[i] / (abs(area[i]) / 1), 1e-9))), 0, len(mip) - 1)); S = mip[lv].shape[0]; uv = W @ m[3][i]; ix, iy = np.clip((uv[:, 0] * S).astype(int), 0, S - 1), np.clip(((1 - uv[:, 1]) * S).astype(int), 0, S - 1); c_ = mip[lv][iy, ix]
            c_ = c_ * L[:, None]
            if m[4] is not None and gl is not None: lg = min(lv, len(gl) - 1); S = gl[lg].shape[0]; c_ = c_ + np.array([1., .05, .02]) * 1.5 * gl[lg][np.clip(((1 - uv[:, 1]) * S).astype(int), 0, S - 1), np.clip((uv[:, 0] * S).astype(int), 0, S - 1)]
            col[yy, xx] = c_
    a = col.reshape(px, ss, px, ss, 3).mean((1, 3)); return a, hit.reshape(px, ss, px, ss).mean((1, 3))
def poser(clips_):
    import clips, export, between
    from rig import JX, JI
    C = clips.clips(list(clips_)); F = {k: export.full(k, q) for k, q in C.items()}
    def at(k, fr):
        R, p = F[k]; i = int(fr)
        if fr == i: return R[i], p[i]
        A, a = between.both(R, p); return A[2 * i + 1], a[2 * i + 1]
    return at, {k: len(v[0]) for k, v in F.items()}, JX, JI['Sword']
if __name__ == '__main__':
    o = dict(a.split('=', 1) for a in sys.argv[2:] if '=' in a); S = [a.split(':') for a in sys.argv[2:] if '=' not in a]; px, zoom = int(o.get('px', 220)), int(o.get('zoom', 2)); at, N, JX, SWJ = poser({s[0] for s in S}); rows = []; grey = 'grey' in o; size = float(o.get('size', 2.1)); off = np.array([float(x) for x in o.get('off', '0,0,0').split(',')])
    for l in o.get('levels', '0,1').split(','):
        m = level(l, grey); r = []
        for k, fr, az, el in S:
            R, p = at(k, float(fr)); ps = [pose(x, R, p, JX, SWJ) for x in m]; c = np.array([p[0][0], p[0][1], max(p[0][2] - .05, .35) if size > 1.5 else p[0][2]]) + off; a, _ = picture(m, ps, float(az), float(el), c, size, px, int(o.get('ss', 4))); r.append(np.asarray(Image.fromarray((enc(np.clip(a, 0, 1)) * 255).astype('u1')).resize((px * zoom,) * 2, 0)))
        rows.append(np.hstack(r))
    Image.fromarray(np.vstack(rows)).save(sys.argv[1]); print(sys.argv[1])
