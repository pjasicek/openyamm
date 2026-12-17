"""Soldier coif rebuilt closed (audit fix F4, 2026-12-12; soldier REVIEW row 1).

The head primitive of every LOD holds the coif (a two-layer shell whose outer layer faces inward, so the engine culls it
and draws the inner layer), an inner skull cap painted as coif under the helmet, the face and neck skin, the helmet and
the nasal. Round the face opening the shell's layers fold into slivers, the skin's jagged lower edge and the cap cross
the coif's visible layer, and at the temples the coif stops short of the helmet over a gap: it reads as a torn coif
(holes and slits under the eyes, flaps and a hook at the temples, cracks across the cheek).

The coif becomes one clean sheet, a new primitive on a (theta, height) grid round the head's vertical axis, with its own
cylindrical texture per tier (u = angle, v = height between the sheet's bottom and top edge):
- bottom: the old coif's lowest edge; top: the old coif's top (the face opening, smoothed and TOP_INSET inside it),
  raised to the helmet's inside (Y_TOP) in the columns where the face skin does not fill the span above it (the
  temples); radius: the old visible surface's (coif, else cap, else skin + SKIN_LIFT), smoothed; LOD0's shape for
  every LOD, each LOD with its own grid;
- paint: each tier's head base colour and metal-rough baked into the sheet's texture from the old coif's visible
  layer straight under each texel (the outermost outward-facing face along the radial ray); texels with no source,
  above the old coif or on the old opening's rim band are cloned from the same height a whole number of quilting
  periods further round the head (towards the back), feathered in; region mask all coif (G), so the tier's coif ramp
  colours it; flat normal map; far LODs take the sheet textures downsampled;
- skin: nearest old coif vertex's joints and weights;
- the old coif's faces leave the head primitive; skin and cap the sheet covers move CLEAR behind it.
Components are told apart by the head region mask (R helmet, G coif; the coif is the G component reaching below 1.62 m).

Usage: f4_coif.py <in glb> <out glb> [report json] [bake png dir]"""
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, median_filter, uniform_filter1d
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

CS = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared')
sys.path.insert(0, str(CS.parent / 'rob_dwarf_claude' / 'scripts'))
from glb import Glb  # noqa: E402

AXIS = (0.001, -0.042)  # the head's vertical axis (x, z), bind pose
Y_TOP = 1.735           # the sheet's top inside the helmet
CLEAR = 0.0025          # skin and cap sit this far behind the sheet
TOP_INSET = 0.0015      # the sheet's top edge stays this far inside the old coverage
SKIN_LIFT = 0.001       # where only skin is under the sheet, the sheet sits this far out
RIM_BAND = 0.004        # texels this close below the old top are re-cloned (the old rim's fold paint)
FINE = (180, 40)        # the shape map (columns, rows), from LOD0
SCAN_DY = 0.002
GRID = {0: (64, 14), 1: (48, 10), 2: (32, 6), 3: (20, 4)}   # sheet grid per LOD
TEX = {0: (1024, 256), 1: (1024, 256), 2: (256, 64), 3: (128, 32)}
SAT_OVER = 60            # texels this much more saturated than the sheet's median are not coif paint
SOFT_CONTRAST = 0.08      # below this local contrast a tier's paint is soft cloth
DARK_FRAC = 0.55         # texels darker than this share of their 15-texel neighbourhood are strokes
CLONE_TURN = np.radians(30)  # about how far round the head fills are taken from (snapped to the quilting period)
FAR = 0.4


def components(P, T):
    _, inv = np.unique(np.round(P, 5), axis=0, return_inverse=True)
    inv = inv.ravel()
    TT = inv[T]
    e = np.r_[TT[:, [0, 1]], TT[:, [1, 2]], TT[:, [2, 0]]]
    m = inv.max() + 1
    _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(m, m)), directed=False)
    return lab[TT[:, 0]], inv


def cast(P, T, N, theta, y, want_facing=True):
    """Horizontal rays from outside towards the axis at (theta, y): radius of the first hit on a face that looks back
    along the ray (want_facing) on this side of the axis; NaN where none."""
    theta = np.asarray(theta, float).ravel()
    y = np.asarray(y, float).ravel()
    d = np.c_[np.sin(theta), np.zeros_like(theta), np.cos(theta)]
    o = np.c_[AXIS[0] + d[:, 0] * FAR, y, AXIS[1] + d[:, 2] * FAR]
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    e1, e2 = b - a, c - a
    r_out = np.full(len(o), np.nan)
    for i in range(len(o)):
        dd = -d[i]
        p = np.cross(dd, e2)
        det = (e1 * p).sum(1)
        ok = np.abs(det) > 1e-12
        inv = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
        s = o[i] - a
        u = (s * p).sum(1) * inv
        q = np.cross(s, e1)
        v = (q * dd).sum(1) * inv
        t = (e2 * q).sum(1) * inv
        hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0) & (t < FAR - 0.01)
        if want_facing:
            hit &= (N @ dd) < 0
        if hit.any():
            r_out[i] = FAR - t[hit].min()
    return r_out


def head(g, mi):
    """The head primitive of mesh mi: arrays, per-face kind and normals."""
    d = g.doc
    pr = d['meshes'][mi]['primitives'][1]
    att = {k: g.accessor(v) for k, v in pr['attributes'].items()}
    P = att['POSITION'].astype(float)
    T = g.accessor(pr['indices']).reshape(-1, 3)
    UV = att['TEXCOORD_0'].astype(float)
    maps = pr['extensions']['KHR_materials_variants']['mappings']
    mats = {v: mp['material'] for mp in maps for v in mp['variants']}
    mask = np.asarray(g.image(d['textures'][d['materials'][mats[0]]['extras']['openyamm_region_mask']['index']]
                              ['source']).convert('RGBA'))
    H, W = mask.shape[:2]
    flab, inv = components(P, T)
    px = np.clip((UV[T].mean(1) * [W, H]).astype(int), 0, [W - 1, H - 1])
    mv = mask[px[:, 1], px[:, 0]] / 255.0
    kind = {}
    for k in np.unique(flab):
        s = flab == k
        ymin = P[T[s]][:, :, 1].min()
        kind[k] = ('helmet' if mv[s, 0].mean() > 0.5 else
                   ('coif' if mv[s, 1].mean() > 0.5 and ymin < 1.62 else ('cap' if mv[s, 1].mean() > 0.5 else 'skin')))
    fk = np.array([kind[k] for k in flab])
    N = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    sel = {k: np.flatnonzero(fk == k) for k in ('coif', 'cap', 'skin', 'helmet')}
    return {'pr': pr, 'att': att, 'P': P, 'T': T, 'UV': UV, 'N': N, 'fk': fk, 'sel': sel, 'mats': mats}


class Shape:
    """The sheet's edges and radius as functions of angle and height fraction, from LOD0."""

    def __init__(self, h):
        P, T, N, sel = h['P'], h['T'], h['N'], h['sel']
        nc, nr = FINE
        self.th = np.linspace(-np.pi, np.pi, nc, endpoint=False) + np.pi / nc
        ys = np.arange(1.560, Y_TOP + 1e-6, SCAN_DY)
        TH, YS = np.meshgrid(self.th, ys, indexing='ij')
        hit = np.isfinite(cast(P, T[sel['coif']], N[sel['coif']], TH, YS).reshape(TH.shape))
        vis = np.r_[sel['coif'], sel['cap']]
        hit_vis = hit | np.isfinite(cast(P, T[sel['cap']], N[sel['cap']], TH, YS).reshape(TH.shape))
        yv = np.array([ys[np.flatnonzero(r)[-1]] if r.any() else np.nan for r in hit_vis])
        yv = np.where(np.isfinite(yv), yv, np.nanmedian(yv))
        self.ytop_vis = uniform_filter1d(median_filter(yv, size=9, mode='wrap'), 5, mode='wrap')
        ybot = np.array([ys[np.flatnonzero(r)[0]] if r.any() else np.nan for r in hit])
        ybot = np.where(np.isfinite(ybot), ybot, np.nanmedian(ybot))
        yhi = np.full(nc, np.nan)
        for i, r in enumerate(hit):
            idx = np.flatnonzero(r)
            if not len(idx):
                continue
            k = idx[0]
            while k + 1 < len(r) and (r[k + 1] or r[min(k + 2, len(r) - 1)] or r[min(k + 3, len(r) - 1)]):
                k += 1
            yhi[i] = ys[k]
        yhi = np.where(np.isfinite(yhi), yhi, np.nanmedian(yhi))
        self.ybot = uniform_filter1d(median_filter(ybot, size=9, mode='wrap'), 5, mode='wrap')
        self.ytop_old = np.minimum(uniform_filter1d(median_filter(yhi, size=9, mode='wrap'), 5, mode='wrap')
                                   - TOP_INSET, Y_TOP)
        span = np.linspace(0, 1, 9)[1:-1]
        SY = self.ytop_old[:, None] + (Y_TOP - self.ytop_old)[:, None] * span[None, :]
        rs = cast(P, T[sel['skin']], N[sel['skin']], np.repeat(self.th[:, None], len(span), 1), SY)
        cover = np.isfinite(rs.reshape(SY.shape)).mean(1)
        self.raised = (self.ytop_old < Y_TOP - 0.004) & (cover < 0.8)
        # the face opening keeps the old top; a raised run of columns goes to the helmet; the step between them is
        # smoothed over a few columns so the opening's sides are short slopes, not one-column cliffs
        ytop = np.where(self.raised, Y_TOP, self.ytop_old)
        self.ytop = uniform_filter1d(ytop, 3, mode='wrap')
        fr = np.linspace(0, 1, nr + 1)
        GY = self.ybot[:, None] + (self.ytop - self.ybot)[:, None] * fr[None, :]
        GT = np.repeat(self.th[:, None], nr + 1, 1)
        r1 = cast(P, T[sel['coif']], N[sel['coif']], GT, GY)
        r2 = cast(P, T[sel['cap']], N[sel['cap']], GT, GY)
        r3 = cast(P, T[sel['skin']], N[sel['skin']], GT, GY, want_facing=False)
        R = np.where(np.isfinite(r1), r1, np.where(np.isfinite(r2), r2, r3 + SKIN_LIFT)).reshape(GT.shape)
        R = np.where(np.isfinite(R), R, np.nanmedian(R))
        R = median_filter(np.pad(R, ((0, 0), (2, 2)), mode='edge'), size=(5, 5), mode='wrap')[:, 2:-2]
        R = uniform_filter1d(uniform_filter1d(R, 5, axis=0, mode='wrap'), 3, axis=1, mode='nearest')
        self.R = R

    def col(self, arr, theta):
        """Periodic linear interpolation of a per-column array at angles theta."""
        nc = len(self.th)
        x = (np.asarray(theta, float) + np.pi - np.pi / nc) / (2 * np.pi) * nc
        i0 = np.floor(x).astype(int)
        t = x - i0
        return arr[i0 % nc] * (1 - t) + arr[(i0 + 1) % nc] * t

    def radius(self, theta, frac):
        nc, nr = FINE
        x = (np.asarray(theta, float) + np.pi - np.pi / nc) / (2 * np.pi) * nc
        i0 = np.floor(x).astype(int)
        t = x - i0
        y = np.clip(np.asarray(frac, float), 0, 1) * nr
        j0 = np.clip(np.floor(y).astype(int), 0, nr - 1)
        s = y - j0
        R = self.R
        a = R[i0 % nc, j0] * (1 - s) + R[i0 % nc, j0 + 1] * s
        b = R[(i0 + 1) % nc, j0] * (1 - s) + R[(i0 + 1) % nc, j0 + 1] * s
        return a * (1 - t) + b * t

    def point(self, theta, frac):
        theta = np.asarray(theta, float)
        frac = np.asarray(frac, float)
        yb, yt = self.col(self.ybot, theta), self.col(self.ytop, theta)
        r = self.radius(theta, frac)
        return np.stack([AXIS[0] + r * np.sin(theta), yb + (yt - yb) * frac, AXIS[1] + r * np.cos(theta)], -1)

    def frac_of(self, theta, y):
        yb, yt = self.col(self.ybot, theta), self.col(self.ytop, theta)
        return (np.asarray(y, float) - yb) / np.maximum(yt - yb, 1e-6)


def sample(img, uv):
    """Bilinear sample of an H x W x C image at glTF UVs (N x 2)."""
    H, W = img.shape[:2]
    x = uv[:, 0] * W - 0.5
    y = uv[:, 1] * H - 0.5
    x0 = np.floor(x).astype(int)
    y0 = np.floor(y).astype(int)
    tx, ty = (x - x0)[:, None], (y - y0)[:, None]
    f = img.astype(float)

    def at(xx, yy):
        return f[np.clip(yy, 0, H - 1), np.clip(xx, 0, W - 1)]
    return (at(x0, y0) * (1 - tx) * (1 - ty) + at(x0 + 1, y0) * tx * (1 - ty) + at(x0, y0 + 1) * (1 - tx) * ty
            + at(x0 + 1, y0 + 1) * tx * ty)


def source_map(h, shape, W, Hh):
    """Per sheet texel: the old UV of the outermost outward-facing old coif or cap face along the radial ray (what
    the engine drew there; NaN where none)."""
    P, T, UV, N = h['P'], h['T'], h['UV'], h['N']
    ct = np.r_[h['sel']['coif'], h['sel']['cap']]     # the cap shows above the coif at the back
    cen = P[T[ct]].mean(1)
    rad = cen - np.c_[np.full(len(ct), AXIS[0]), cen[:, 1], np.full(len(ct), AXIS[1])]
    out = (N[ct] * rad).sum(1) > 0
    tris = T[ct[out]]
    best_r = np.full((Hh, W), -np.inf)
    src = np.full((Hh, W, 2), np.nan)
    for tri in tris:
        p = P[tri]
        th = np.arctan2(p[:, 0] - AXIS[0], p[:, 2] - AXIS[1])
        if th.max() - th.min() > np.pi:
            th = np.where(th < 0, th + 2 * np.pi, th)
        r = np.hypot(p[:, 0] - AXIS[0], p[:, 2] - AXIS[1])
        for shift in (0.0, -2 * np.pi):
            tt = th + shift
            u = (tt + np.pi) / (2 * np.pi) * W
            fr = shape.frac_of(np.where(tt < -np.pi, tt + 2 * np.pi, tt), p[:, 1])
            v = (1 - fr) * Hh
            lo = np.maximum(np.floor([u.min(), v.min()]).astype(int), 0)
            hi = np.minimum(np.ceil([u.max(), v.max()]).astype(int) + 1, [W, Hh])
            if hi[0] <= lo[0] or hi[1] <= lo[1]:
                continue
            gy, gx = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]] + 0.5
            m = np.array([[u[1] - u[0], u[2] - u[0]], [v[1] - v[0], v[2] - v[0]]])
            if abs(np.linalg.det(m)) < 1e-12:
                continue
            mi = np.linalg.inv(m)
            dx, dy = gx - u[0], gy - v[0]
            l1 = mi[0, 0] * dx + mi[0, 1] * dy
            l2 = mi[1, 0] * dx + mi[1, 1] * dy
            ins = (l1 >= -1e-3) & (l2 >= -1e-3) & (l1 + l2 <= 1 + 1e-3)
            if not ins.any():
                continue
            l0 = 1 - l1 - l2
            rr = l0 * r[0] + l1 * r[1] + l2 * r[2]
            sub = best_r[lo[1]:hi[1], lo[0]:hi[0]]
            win = ins & (rr > sub)
            sub[win] = rr[win]
            uvo = UV[tri]
            s2 = src[lo[1]:hi[1], lo[0]:hi[0]]
            s2[win] = (l0[win, None] * uvo[0] + l1[win, None] * uvo[1] + l2[win, None] * uvo[2])
    return src


def clone_period(img, rows, lo, hi, W_turn):
    """The paint's period (texels) along an image's rows, from the base colour's autocorrelation over the given rows:
    lags lo..hi (degrees round the head when W_turn is the width, else texels)."""
    a = img[rows].astype(float).mean(-1)
    a = a - a.mean(1, keepdims=True)
    n = a.shape[1]
    spec = np.fft.rfft(a, axis=1)
    ac = np.fft.irfft(spec * np.conj(spec), n=n, axis=1).mean(0)
    if W_turn:
        lo, hi = int(W_turn * np.radians(lo) / (2 * np.pi)), int(W_turn * np.radians(hi) / (2 * np.pi))
    return lo + int(np.argmax(ac[lo:hi]))


def bake(h0, shape, W, Hh, tier_images, src):
    """Sheet maps for one tier: base colour and metal-rough from the old coif, the fill zones cloned."""
    have = np.isfinite(src[..., 0])
    uvs = np.nan_to_num(src.reshape(-1, 2))
    out = {k: sample(img, uvs).reshape(Hh, W, -1) for k, img in tier_images.items()}
    u = (np.arange(W) + 0.5) / W
    v = (np.arange(Hh) + 0.5) / Hh
    TH = (u * 2 * np.pi - np.pi)[None, :].repeat(Hh, 0)
    FR = (1 - v)[:, None].repeat(W, 1)
    yb, yt = shape.col(shape.ybot, TH), shape.col(shape.ytop, TH)
    Y = yb + (yt - yb) * FR
    # above the old coif in the raised temple columns the cap's paint is the old flaps' smudge: cloned instead;
    # elsewhere the cap's paint above the coif (the back, under the brim) is what the engine drew and stays
    yt_old = shape.col(shape.ytop_old, TH)
    yt_vis = np.maximum(yt_old, shape.col(shape.ytop_vis, TH))
    raised = shape.col(shape.raised.astype(float), TH) > 0.5
    fill = ~have | (Y > yt_vis - RIM_BAND) | (raised & (Y > yt_old - RIM_BAND))
    # paint that is not coif: skin-coloured texels (far more saturated than the sheet), and on soft cloth (low local
    # contrast: tier A's quilting) dark strokes (the ghost of the eye opening the projection left on the sides); each
    # grown by two texels
    base = out['base']
    sat = base.max(-1) - base.min(-1)
    lum = base.mean(-1)
    local = median_filter(lum, size=15, mode='wrap')
    contrast = float(np.median(np.abs(lum - local)[have]) / max(np.median(lum[have]), 1))
    odd = sat > np.median(sat[have]) + SAT_OVER
    if contrast < SOFT_CONTRAST:
        odd |= lum < DARK_FRAC * local
    odd = distance_transform_edt(~odd) <= 2
    rep_odd = int((odd & ~fill).sum())
    fill |= odd
    clean_cols = np.flatnonzero(fill.mean(0) < 0.05)
    clean_rows = np.flatnonzero(fill.mean(1) < 0.05)
    period = clone_period(base, clean_rows if len(clean_rows) else np.arange(Hh // 4, Hh // 2), 8, 40, W)
    vp = clone_period(np.swapaxes(base, 0, 1), clean_cols if len(clean_cols) else np.arange(W), 16, Hh // 3, None)
    k = max(1, int(round(CLONE_TURN / (2 * np.pi) * W / period)))
    step = k * period
    filled = {k_: a.copy() for k_, a in out.items()}
    resolved = ~fill
    # first from the same column a whole number of vertical periods lower (the quilting's own rows), bottom row first
    # so a filled texel can feed the ones above it
    for y0 in range(Hh - 1, -1, -1):
        xs = np.flatnonzero(fill[y0] & ~resolved[y0])
        for x0 in xs:
            s_ = y0 + vp
            while s_ < Hh and not resolved[s_, x0]:
                s_ += vp
            if s_ < Hh:
                for k_ in filled:
                    filled[k_][y0, x0] = filled[k_][s_, x0]
                resolved[y0, x0] = True
    # then round the head at the same height (towards the back), a whole number of horizontal periods
    yy, xx = np.nonzero(fill & ~resolved)
    side = np.where(np.sin(TH[yy, xx]) >= 0, 1, -1)
    sx = xx.copy()
    ok = np.zeros(len(xx), bool)
    for _ in range(int(np.ceil(W / 2 / step)) + 1):
        sx = (sx + side * step) % W
        good = ~ok & resolved[yy, sx]
        for k_ in filled:
            filled[k_][yy[good], xx[good]] = filled[k_][yy[good], sx[good]]
        ok |= good
        if ok.all():
            break
    resolved[yy[ok], xx[ok]] = True
    dist = distance_transform_edt(fill)
    wgt = np.clip(dist / 4.0, 0, 1)[..., None]
    for k_ in out:
        out[k_] = out[k_] * (1 - wgt) + filled[k_] * wgt
    return out, {'texels': int(W * Hh), 'with_source': int(have.sum()), 'filled': int(fill.sum()),
                 'odd_paint': rep_odd, 'local_contrast': round(contrast, 3),
                 'fill_unresolved': int((fill & ~resolved).sum()), 'period_texels': int(period),
                 'clone_step_texels': int(step), 'vertical_period_texels': int(vp)}


def png(arr, mode):
    b = io.BytesIO()
    Image.fromarray(np.clip(np.round(arr), 0, 255).astype(np.uint8), mode).save(b, 'PNG')
    return b.getvalue()


def add_texture(g, png_bytes, name, sampler):
    d = g.doc
    d['images'].append({'name': name})
    g.set_image(len(d['images']) - 1, png_bytes, name)
    d['textures'].append({'sampler': sampler, 'source': len(d['images']) - 1})
    return len(d['textures']) - 1


def sheet_geometry(shape, ncol, nrow, h):
    """Grid vertices (the seam column doubled for u = 1), normals, UVs, triangles, and for every vertex the nearest
    old coif vertex of this LOD (its joints and weights)."""
    th = np.linspace(-np.pi, np.pi, ncol + 1)
    fr = np.linspace(0, 1, nrow + 1)
    TH, FR = np.meshgrid(th, fr, indexing='ij')
    G = shape.point(TH, FR)
    dth = np.empty_like(G)
    dth[1:-1] = G[2:] - G[:-2]
    dth[0] = G[1] - G[-2]
    dth[-1] = dth[0]
    dfr = np.gradient(G, axis=1)
    Nn = np.cross(dfr, dth)
    Nn /= np.linalg.norm(Nn, axis=-1, keepdims=True) + 1e-12
    radial = np.stack([np.sin(TH), np.zeros_like(TH), np.cos(TH)], -1)
    Nn[(Nn * radial).sum(-1) < 0] *= -1
    UVg = np.stack([(TH + np.pi) / (2 * np.pi), 1 - FR], -1)
    idx = np.arange((ncol + 1) * (nrow + 1)).reshape(ncol + 1, nrow + 1)
    V = G.reshape(-1, 3)
    NV = Nn.reshape(-1, 3)
    tris = []
    for i in range(ncol):
        for j in range(nrow):
            a, b, c, dd = idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]
            for t in ((a, b, c), (a, c, dd)):
                p0, p1, p2 = V[list(t)]
                tris.append(t if np.cross(p1 - p0, p2 - p0) @ NV[t[0]] >= 0 else (t[0], t[2], t[1]))
    cv = np.unique(h['T'][h['sel']['coif']])
    _, near = cKDTree(h['P'][cv]).query(V)
    return V, NV, UVg.reshape(-1, 2), np.array(tris), cv[near]


def new_primitive(g, mesh, base_pr, att, V, Nn, UVs, T, srcv, mat_for_variant):
    d = g.doc
    prim = {'attributes': {}, 'mode': 4}
    data = {'POSITION': V.astype(np.float32), 'NORMAL': Nn.astype(np.float32), 'TEXCOORD_0': UVs.astype(np.float32)}
    for name, arr in att.items():
        if name not in data:
            data[name] = arr[srcv]
    for name, arr in data.items():
        a = dict(d['accessors'][base_pr['attributes'][name]])
        a.pop('sparse', None)
        d['accessors'].append(a)
        prim['attributes'][name] = len(d['accessors']) - 1
        g.set_accessor(prim['attributes'][name], arr)
    ia = dict(d['accessors'][base_pr['indices']])
    ia.pop('sparse', None)
    ia['componentType'] = 5125
    d['accessors'].append(ia)
    prim['indices'] = len(d['accessors']) - 1
    g.set_accessor(prim['indices'], T.astype(np.uint32).reshape(-1))
    prim['extensions'] = {'KHR_materials_variants': {'mappings': [{'material': m, 'variants': [v]}
                                                                   for v, m in sorted(mat_for_variant.items())]}}
    prim['material'] = mat_for_variant[0]
    mesh['primitives'].append(prim)


def main():
    g = Glb(sys.argv[1])
    d = g.doc
    bake_dir = Path(sys.argv[4]) if len(sys.argv) > 4 else None
    variants = [v['name'] for v in d['extensions']['KHR_materials_variants']['variants']]
    heads = {mi: head(g, mi) for mi in range(4)}
    shape = Shape(heads[0])
    rep = {'axis_xz': AXIS, 'y_top': Y_TOP, 'clear_m': CLEAR, 'raised_columns': int(shape.raised.sum()),
           'top_y_range': [round(float(shape.ytop.min()), 3), round(float(shape.ytop.max()), 3)],
           'bottom_y_range': [round(float(shape.ybot.min()), 3), round(float(shape.ybot.max()), 3)],
           'bake': {}, 'lods': {}}
    # 1. per tier: the sheet's maps (LOD0 size) baked from the tier's LOD0 head maps
    W, Hh = TEX[0]
    src = source_map(heads[0], shape, W, Hh)
    sheet_maps = {}
    for vi, vname in enumerate(variants):
        pbr = d['materials'][heads[0]['mats'][vi]]['pbrMetallicRoughness']
        imgs = {'base': np.asarray(g.image(d['textures'][pbr['baseColorTexture']['index']]['source']).convert('RGB')),
                'mr': np.asarray(g.image(d['textures'][pbr['metallicRoughnessTexture']['index']]['source'])
                                 .convert('RGB'))}
        maps, info = bake(heads[0], shape, W, Hh, imgs, src)
        sheet_maps[vi] = maps
        rep['bake'][vname] = info
        if bake_dir:
            bake_dir.mkdir(parents=True, exist_ok=True)
            Image.fromarray(np.clip(maps['base'], 0, 255).astype(np.uint8)).save(bake_dir / f'coif_{vname}_base.png')
    # 2. textures and materials per tier and level (LOD0/1 share; LOD2, LOD3 downsampled)
    t0 = d['textures'][d['materials'][heads[0]['mats'][0]]['pbrMetallicRoughness']['baseColorTexture']['index']]
    sampler = t0.get('sampler', 0)
    flat = add_texture(g, png(np.full((8, 8, 3), [128, 128, 255]), 'RGB'), 'coif_sheet_flat_normal', sampler)
    level_of = {0: 0, 1: 0, 2: 2, 3: 3}
    mat_new = {}
    for lvl in (0, 2, 3):
        w, hh = TEX[lvl]
        mask_t = add_texture(g, png(np.tile(np.array([0, 255, 0, 0], np.uint8), (hh, w, 1)), 'RGBA'),
                             f'coif_sheet_region_mask_{w}', sampler)
        for vi, vname in enumerate(variants):
            maps = {k: np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((w, hh), Image.LANCZOS))
                    for k, a in sheet_maps[vi].items()}
            tb = add_texture(g, png(maps['base'], 'RGB'), f'coif_sheet_{vname}_basecolor_{w}', sampler)
            tm = add_texture(g, png(maps['mr'], 'RGB'), f'coif_sheet_{vname}_metal_rough_{w}', sampler)
            m = json.loads(json.dumps(d['materials'][heads[lvl]['mats'][vi]]))
            m['name'] = m['name'] + '_CoifSheet'
            m['pbrMetallicRoughness']['baseColorTexture'] = {'index': tb, 'texCoord': 0}
            m['pbrMetallicRoughness']['metallicRoughnessTexture'] = {'index': tm, 'texCoord': 0}
            m['normalTexture'] = {'index': flat, 'scale': 1.0}
            m['extras']['openyamm_region_mask'] = {'index': mask_t}
            d['materials'].append(m)
            mat_new[(lvl, vi)] = len(d['materials']) - 1
    # 3. per LOD: sheet primitive, old coif out, skin and cap behind the sheet
    for mi in range(4):
        h = heads[mi]
        ncol, nrow = GRID[mi]
        V, Nn, UVs, ST, srcv = sheet_geometry(shape, ncol, nrow, h)
        P, T, sel = h['P'], h['T'], h['sel']
        movers = np.unique(T[np.r_[sel['skin'], sel['cap']]])
        Vm = P[movers]
        dx, dz = Vm[:, 0] - AXIS[0], Vm[:, 2] - AXIS[1]
        rv = np.hypot(dx, dz)
        thv = np.arctan2(dx, dz)
        fr = shape.frac_of(thv, Vm[:, 1])
        inside = (fr >= -0.02) & (fr <= 1.0)
        target = shape.radius(thv, np.clip(fr, 0, 1)) - CLEAR
        mv = inside & (rv > target)
        newr = np.where(mv, target, rv)
        P2 = P.copy()
        P2[movers, 0] = AXIS[0] + np.sin(thv) * newr
        P2[movers, 2] = AXIS[1] + np.cos(thv) * newr
        pr = h['pr']
        g.set_accessor(pr['attributes']['POSITION'], P2.astype(np.float32))
        keep = T[h['fk'] != 'coif']
        ia = dict(d['accessors'][pr['indices']])
        ia.pop('sparse', None)
        ia['componentType'] = 5125
        d['accessors'].append(ia)
        pr['indices'] = len(d['accessors']) - 1
        g.set_accessor(pr['indices'], keep.astype(np.uint32).reshape(-1))
        lvl = level_of[mi]
        new_primitive(g, d['meshes'][mi], pr, h['att'], V, Nn, UVs, ST, srcv,
                      {vi: mat_new[(lvl, vi)] for vi in range(len(variants))})
        rep['lods'][d['meshes'][mi]['name']] = {
            'grid': [ncol, nrow], 'old_coif_tris': int(len(sel['coif'])), 'sheet_tris': int(len(ST)),
            'head_tris_after': int(len(keep)), 'moved_vertices': int(mv.sum()),
            'max_move_mm': round(float((rv - newr).max() * 1000), 1)}
    g.save(sys.argv[2])
    print('COIF', json.dumps(rep))
    if len(sys.argv) > 3:
        json.dump(rep, open(sys.argv[3], 'w'), indent=1)


if __name__ == '__main__':
    main()
