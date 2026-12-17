"""Close an opening left where a part was cut off a creature (a helmet spike, eyestalks, snake hair) with a cap that
follows the surface round it and carries that surface's paint on, instead of a flat fan with one UV.

Geometry: the rim's vertices, interior rings on a sphere fitted to the surface round the opening (the rim radius
blended into the sphere's), and a centre. Rim vertices keep their own attributes; interior ones copy their rim
column's (weights) and blend the normal into the sphere's. Triangles are wound opposite to the kept surface along the
rim (the caller passes the rim in the kept faces' direction: loop[i] -> loop[i+1] is an edge of a kept triangle).

Paint: the cap gets its own UV chart in free atlas space (the surrounding surface's texel density, or the largest
free disk's when no disk that large is free) and every map is painted there by mirroring the surface across the rim:
a cap point at radius rho on the axis plane reads the surface at R(theta) + mirror (R(theta) - rho). Only the outer
surface outside the rim is read (whatever shows through the opening lies further in), and only samples like the rim
band's paint (not more saturated, not darker than its 5th percentile). Normal maps are mirrored at half strength. The
chart's margin is filled from its nearest chart texel. First used by rob_dwarf_claude/scripts/hide_spike_c.py (which
keeps its own copy of this logic); rob_eye_claude/scripts/splice_eye.py calls this module.

    cap = build_cap(P, N, rim, C, R, rings)        # rim: vertex ids in the kept faces' direction
    fit_sphere(points) -> C, R, rms
    chart = place_chart(cov, cap, dens, margin)    # cov: H x W bool texels already used
    paint(maps, chart, cap, P, UV, T_kept, C, R, ...)  # maps: {name: H x W x c uint8 array}, edited in place
"""
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

from gutter_fill import pad


def fit_sphere(points):
    A = np.c_[2 * points, np.ones(len(points))]
    sol = np.linalg.lstsq(A, (points ** 2).sum(1), rcond=None)[0]
    C = sol[:3]
    R = float(np.sqrt(sol[3] + C @ C))
    rms = float(np.sqrt(((np.linalg.norm(points - C, axis=1) - R) ** 2).mean()))
    return C, R, rms


def build_cap(P, N, rim, C, R, rings=3):
    """Cap over the opening whose rim is `rim` (vertex ids, kept faces' direction). Returns a dict: pos, nrm, tris
    (into pos), src (vertex id whose skin/other attributes each cap vertex copies), xy (axis-plane coordinates, m),
    n (rim count), top, ax, e1, e2."""
    L = P[rim].astype(float)
    n = len(L)
    ax = L.mean(0) - C
    ax /= np.linalg.norm(ax)
    top = C + R * ax
    ref = np.array([1.0, 0, 0]) if abs(ax[0]) < 0.9 else np.array([0, 1.0, 0])
    e1 = ref - (ref @ ax) * ax
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(ax, e1)
    rL = np.linalg.norm(L - C, axis=1)
    rs = [L]
    for k in range(1, rings + 1):
        t = k / (rings + 1)
        p = L * (1 - t) + top * t
        rad = rL * (1 - t) + R * t
        rs.append(C + (p - C) / np.linalg.norm(p - C, axis=1)[:, None] * rad[:, None])
    pos = np.vstack(rs + [top[None]])
    sph = (pos - C) / np.linalg.norm(pos - C, axis=1)[:, None]
    tcol = np.r_[np.repeat(np.arange(rings + 1) / (rings + 1), n), 1.0]
    nl = np.vstack([N[rim]] * (rings + 1) + [sph[-1:]])
    nrm = nl * (1 - tcol[:, None]) + sph * tcol[:, None]
    nrm /= np.linalg.norm(nrm, axis=1)[:, None]
    tris = []
    for k in range(rings):
        for i in range(n):
            j = (i + 1) % n
            a, b = k * n + i, k * n + j
            c, d = (k + 1) * n + i, (k + 1) * n + j
            tris += [(b, a, c), (b, c, d)]
    ctr = (rings + 1) * n
    for i in range(n):
        j = (i + 1) % n
        tris.append((rings * n + j, rings * n + i, ctr))
    src = np.asarray(rim)[np.r_[np.tile(np.arange(n), rings + 1), 0]]
    rel = pos - top
    return {'pos': pos, 'nrm': nrm, 'tris': np.array(tris, np.int64), 'src': src,
            'xy': np.c_[rel @ e1, rel @ e2], 'n': n, 'top': top, 'ax': ax, 'e1': e1, 'e2': e2}


def surface_density(P, UV, T, cap, C, reach=3.0):
    """UV units per metre of the kept triangles round the opening (median)."""
    ring_r = np.linalg.norm(cap['xy'][:cap['n']], axis=1).max()
    cen = P[T].mean(1)
    rel = cen - cap['top']
    pl = np.c_[rel @ cap['e1'], rel @ cap['e2']]
    up = (cen - C) @ cap['ax'] / np.maximum(np.linalg.norm(cen - C, axis=1), 1e-9)
    near = (np.linalg.norm(pl, axis=1) < reach * ring_r) & (up > 0.5)
    t3, tu = P[T[near]], UV[T[near]]
    a3 = 0.5 * np.linalg.norm(np.cross(t3[:, 1] - t3[:, 0], t3[:, 2] - t3[:, 0]), axis=1)
    d1, d2 = tu[:, 1] - tu[:, 0], tu[:, 2] - tu[:, 0]
    au = 0.5 * np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0])
    ok = a3 > 1e-12
    return float(np.median(np.sqrt(au[ok] / a3[ok])))


def place_chart(cov, cap, dens, margin, taken=None):
    """Centre of a free disk for the cap chart; returns dict uv (cap vertices' UVs), dens (used), scale, centre px,
    half (px). `taken` (H x W bool) marks texels earlier caps took in this call sequence."""
    H, W = cov.shape
    busy = cov if taken is None else (cov | taken)
    ring_r = np.linalg.norm(cap['xy'][:cap['n']], axis=1).max()
    free = ndimage.distance_transform_edt(np.pad(~busy, 1, constant_values=False))[1:-1, 1:-1]
    scale = min(1.0, (free.max() - margin) / (ring_r * dens * W * 1.1))
    d = dens * scale
    half = ring_r * d * W
    cand = np.argwhere(free >= half * 1.1 + margin)
    if not len(cand):
        raise SystemExit(f'no free disk for a cap chart of {half:.1f} px')
    cy, cx = cand[np.argmin(free[cand[:, 0], cand[:, 1]])]
    uv_c = np.array([(cx + 0.5) / W, (cy + 0.5) / H])
    return {'uv': (uv_c + cap['xy'] * d).astype(np.float32), 'dens': d, 'scale': float(scale),
            'centre': [int(cx), int(cy)], 'half': float(half), 'ring_r': float(ring_r), 'uv_c': uv_c}


def bilinear(img, uv):
    H, W = img.shape[:2]
    x = np.clip(uv[:, 0] * W - 0.5, 0, W - 1.001)
    y = np.clip(uv[:, 1] * H - 0.5, 0, H - 1.001)
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - x0)[:, None], (y - y0)[:, None]
    i = img.astype(np.float32)
    if i.ndim == 2:
        i = i[..., None]
    return (i[y0, x0] * (1 - fx) * (1 - fy) + i[y0, x0 + 1] * fx * (1 - fy) + i[y0 + 1, x0] * (1 - fx) * fy
            + i[y0 + 1, x0 + 1] * fx * fy)


def paint(maps, chart, cap, P, UV, T, C, R, base='basecolor', normal='normal', mirror=0.35, shell=0.02,
          outer_tol=0.006, sat_margin=0.08, reach=3.0, margin=4, seed=7, interior='mirror', blend=(0.45, 0.85)):
    """Paints the cap's chart in every map (same size as each other or not: each at its own size). T: the kept
    triangles that may be read (the surface round the opening). interior='copy': inside blend[0] of the rim radius
    the cap shows a translated copy of the surface beside the opening (faded into the mirror up to blend[1]), so a
    large opening does not converge to a radial pinch. Returns a small report."""
    xy, tris, n = cap['xy'], cap['tris'], cap['n']
    ring_r = chart['ring_r']
    top, ax, e1, e2 = cap['top'], cap['ax'], cap['e1'], cap['e2']
    th_r = np.arctan2(xy[:n, 1], xy[:n, 0])
    rr = np.linalg.norm(xy[:n], axis=1)
    o = np.argsort(th_r)
    th_s = np.r_[th_r[o][-1] - 2 * np.pi, th_r[o], th_r[o][0] + 2 * np.pi]
    rr_s = np.r_[rr[o][-1], rr[o], rr[o][0]]
    # dense samples of the surface round the opening
    rng = np.random.default_rng(seed)
    cen = P[T].mean(1)
    rel = cen - top
    pl = np.c_[rel @ e1, rel @ e2]
    up = (cen - C) @ ax / np.maximum(np.linalg.norm(cen - C, axis=1), 1e-9)
    near = (np.linalg.norm(pl, axis=1) < reach * ring_r) & (up > 0.3)
    Hb, Wb = maps[base].shape[:2]
    dens_px = chart['dens'] / max(chart['scale'], 1e-9) * Wb
    sxy, suv, sh, sr = [], [], [], []
    for t3, tu in zip(P[T[near]], UV[T[near]]):
        ar = 0.5 * np.linalg.norm(np.cross(t3[1] - t3[0], t3[2] - t3[0]))
        k = max(3, int(ar * dens_px ** 2 * 2))
        u = rng.random((k, 2))
        f = u.sum(1) > 1
        u[f] = 1 - u[f]
        bw = np.c_[1 - u.sum(1), u]
        p3 = bw @ t3
        r3 = p3 - top
        sxy.append(np.c_[r3 @ e1, r3 @ e2])
        suv.append(bw @ tu)
        sh.append(r3 @ ax)
        sr.append(np.linalg.norm(p3 - C, axis=1))
    sxy, suv, sh, sr = np.vstack(sxy), np.vstack(suv), np.concatenate(sh), np.concatenate(sr)
    srho = np.linalg.norm(sxy, axis=1)
    Rs = np.interp(np.arctan2(sxy[:, 1], sxy[:, 0]), th_s, rr_s)
    outer = (sr >= R - shell) & (srho >= Rs)
    cell = 0.003
    gk = np.floor(sxy / cell).astype(np.int64)
    gk -= gk.min(0)
    grid = np.full(gk.max(0) + 1, -np.inf)
    np.maximum.at(grid, (gk[outer, 0], gk[outer, 1]), sh[outer])
    grid = ndimage.maximum_filter(grid, size=3)
    outer &= sh >= grid[gk[:, 0], gk[:, 1]] - outer_tol
    col = bilinear(maps[base], suv)[:, :3]
    band = outer & (srho <= 1.2 * Rs)
    sat = (col.max(1) - col.min(1)) / np.maximum(col.max(1), 1)
    lim = float(np.percentile(sat[band], 75)) + sat_margin
    lum = col.mean(1)
    dark = float(np.percentile(lum[band], 5))
    keep = outer & (sat <= lim) & (lum >= dark)
    tree = cKDTree(sxy[keep])
    kuv = suv[keep]
    report = {'samples': int(len(sxy)), 'outer': int(outer.sum()), 'kept': int(keep.sum()),
              'band colour': np.median(col[band], 0).round(0).tolist(), 'saturation limit': round(lim, 3)}
    shift = None
    if interior == 'copy':
        # the interior is a translated copy of the surface beside the opening (no radial pinch at the centre); the
        # direction is the one whose copy lands on kept surface for most of the cap
        probe = xy[:]
        best = (-1, None)
        for f in (2.2, 1.9, 1.6, 1.3, 1.0):
            for a in np.linspace(0, 2 * np.pi, 24, endpoint=False):
                s = f * ring_r * np.array([np.cos(a), np.sin(a)])
                d, _ = tree.query(probe + s)
                score = float((d < 0.05 * ring_r + 0.003).mean())
                if score > best[0] + 0.02:
                    best = (score, s)
        shift = best[1]
        report['copy shift m'] = np.round(shift, 4).tolist()
        report['copy coverage'] = round(best[0], 3)
    for name, arr in maps.items():
        H, W = arr.shape[:2]
        cuv = chart['uv']
        lo = np.floor(cuv.min(0) * [W, H]).astype(int) - margin - 2
        hi = np.ceil(cuv.max(0) * [W, H]).astype(int) + margin + 2
        lo = np.maximum(lo, 0)
        hi = np.minimum(hi, [W, H])
        yy, xx = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]]
        tuv = np.c_[(xx.reshape(-1) + 0.5) / W, (yy.reshape(-1) + 0.5) / H]
        inside = np.zeros(len(tuv), bool)
        pxy = np.zeros((len(tuv), 2))
        for tri in tris:
            A, B, Cc = cuv[tri]
            m = np.c_[B - A, Cc - A]
            if abs(np.linalg.det(m)) < 1e-14:
                continue
            bc = np.linalg.solve(m, (tuv - A).T).T
            l1, l2 = bc[:, 0], bc[:, 1]
            s = (l1 >= -1e-6) & (l2 >= -1e-6) & (l1 + l2 <= 1 + 1e-6) & ~inside
            pxy[s] = (xy[tri[0]] * (1 - l1 - l2)[:, None] + xy[tri[1]] * l1[:, None] + xy[tri[2]] * l2[:, None])[s]
            inside |= s
        rho = np.linalg.norm(pxy, axis=1)
        th = np.arctan2(pxy[:, 1], pxy[:, 0])
        Rb = np.interp(th, th_s, rr_s)
        tgt = (Rb + mirror * (Rb - np.minimum(rho, Rb)))[:, None] * np.c_[np.cos(th), np.sin(th)]
        _, nn = tree.query(tgt[inside])
        val = bilinear(arr, kuv[nn])
        if shift is not None:
            # mirror at the rim (the paint meets the surface's), the translated copy inside, a soft band between
            u = np.clip((rho[inside] / np.maximum(Rb[inside], 1e-9) - blend[0]) / (blend[1] - blend[0]), 0, 1)
            wm = (u * u * (3 - 2 * u))[:, None]
            _, nc = tree.query(pxy[inside] + shift)
            val = val * wm + bilinear(arr, kuv[nc]) * (1 - wm)
        ch = 1 if arr.ndim == 2 else arr.shape[2]
        if name == normal:
            val = val * 0.5 + np.array([128, 128, 255, 255], np.float32)[:ch] * 0.5
        win = arr[lo[1]:hi[1], lo[0]:hi[0]].copy()
        if win.ndim == 2:
            win = win[..., None]
        flat = win.reshape(-1, win.shape[2])
        flat[inside] = np.clip(np.rint(val), 0, 255).astype(arr.dtype)
        filled = pad(flat.reshape(win.shape), inside.reshape(win.shape[:2]))
        # only the chart and its margin: texels within margin of the chart, never another island's
        near_chart = ndimage.binary_dilation(inside.reshape(win.shape[:2]), iterations=margin)
        out = np.where(near_chart[..., None], filled, win)
        arr[lo[1]:hi[1], lo[0]:hi[0]] = out[..., 0] if arr.ndim == 2 else out
    return report
