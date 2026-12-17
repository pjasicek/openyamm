"""Clone-stamp repaint of texels that lay under a removed part (audit fix lane F4, 2026-12-12).

A part painted onto the surface beneath it (Meshy projects the views, so a strap or lace loop leaves its shadow and
colour on the skin under it) leaves dark marks once the part is dropped or hidden. For every texel of the kept
surface that lies within `reach` of the removed part (in the bind pose: the texel's 3D point by barycentric
interpolation), every map of the material (base colour, metal-rough, normal, region mask) takes the texel a fixed UV
shift away: one shift per connected patch, the shortest of 16 directions whose source texels all lie in the same UV
chart and outside the patch, so the copy keeps the surface's own grain, colours and region labels together. Texels
with no such source keep their value and are counted.

    target_mask(P, UV, T, removed_pts, H, W, reach) -> (mask H x W bool, chart H x W int)
    fill(images, masks, charts) -> report       images: {name: array}; masks/charts at each image's own size
    fill(..., tile=24): wide patches are cloned in 24-texel cells, each with its own shift
    fill(..., tone=('basecolor',)): those images' copies take the mean tone of the clean ring round the patch
"""
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree


def raster(P, UV, T, H, W, want=None):
    """Per texel: triangle id (-1 none) and 3D point, for the triangles in `want` (all when None)."""
    tri_id = np.full((H, W), -1, np.int64)
    pts = np.zeros((H, W, 3), np.float32)
    ids = np.arange(len(T)) if want is None else np.flatnonzero(want)
    for t in ids:
        a, b, c = UV[T[t]] * [W, H]
        lo = np.maximum(np.floor(np.minimum(np.minimum(a, b), c)).astype(int), 0)
        hi = np.minimum(np.ceil(np.maximum(np.maximum(a, b), c)).astype(int) + 1, [W, H])
        if hi[0] <= lo[0] or hi[1] <= lo[1]:
            continue
        gy, gx = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]] + 0.5
        m = np.array([[b[0] - a[0], c[0] - a[0]], [b[1] - a[1], c[1] - a[1]]])
        if abs(np.linalg.det(m)) < 1e-12:
            continue
        inv = np.linalg.inv(m)
        dx, dy = gx - a[0], gy - a[1]
        l1 = inv[0, 0] * dx + inv[0, 1] * dy
        l2 = inv[1, 0] * dx + inv[1, 1] * dy
        ins = (l1 >= -1e-3) & (l2 >= -1e-3) & (l1 + l2 <= 1 + 1e-3)
        if not ins.any():
            continue
        p3 = (P[T[t, 0]][None, None] * (1 - l1 - l2)[..., None] + P[T[t, 1]][None, None] * l1[..., None]
              + P[T[t, 2]][None, None] * l2[..., None])
        sub_id = tri_id[lo[1]:hi[1], lo[0]:hi[0]]
        sub_pt = pts[lo[1]:hi[1], lo[0]:hi[0]]
        sub_id[ins] = t
        sub_pt[ins] = p3[ins]
    return tri_id, pts


def uv_islands(UV, T):
    _, u = np.unique(np.round(UV / 1e-6).astype(np.int64), axis=0, return_inverse=True)
    u = u.reshape(-1)
    parent = np.arange(u.max() + 1)

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a, b, c in u[T]:
        for p_, q_ in ((a, b), (b, c)):
            rp, rq = find(p_), find(q_)
            if rp != rq:
                parent[rp] = rq
    return np.array([find(x) for x in u[T[:, 0]]])


def target_mask(P, UV, T, removed_pts, H, W, reach=0.012):
    """Texels of T within `reach` of the removed part's points; plus the chart id raster of all of T."""
    tree = cKDTree(removed_pts)
    cen = P[T].mean(1)
    size = np.linalg.norm(P[T] - cen[:, None], axis=2).max(1)
    d, _ = tree.query(cen)
    near = d <= reach + size
    isl = uv_islands(UV, T)
    tri_all, _ = raster(P, UV, T, H, W)
    chart = np.where(tri_all >= 0, isl[np.maximum(tri_all, 0)], -1)
    tri_n, pts = raster(P, UV, T, H, W, near)
    mask = np.zeros((H, W), bool)
    sel = tri_n >= 0
    if sel.any():
        dd, _ = tree.query(pts[sel])
        mask[sel] = dd <= reach
    # one texel of margin, inside charts only
    mask = ndimage.binary_dilation(mask) & (chart >= 0)
    return mask, chart


def fill(images, masks, charts, steps=(1.0, 1.4, 1.9, 2.6, 3.5), label=None, tile=None, tone=()):
    """images: {name: H x W x C uint8}, masks/charts: {name: ...} at the same size. Edits images in place.
    label: the name of a region-mask image; a source must then carry the label most texels round the patch carry
    (at least 90 % of the source texels), so skin is cloned from skin, not from the bracer next to it."""
    ref = max(images, key=lambda k: images[k].shape[0])
    H, W = images[ref].shape[:2]
    lab, n = ndimage.label(masks[ref], structure=np.ones((3, 3)))
    if tile:
        # a wide patch (a band round a neck) is cut into tile x tile texel cells, each cloned on its own: a short
        # shift then finds clean texels in the same chart where one shift for the whole band leaves the chart
        cell = (np.arange(H)[:, None] // tile) * (W // tile + 1) + np.arange(W)[None] // tile
        key = np.where(lab > 0, lab.astype(np.int64) * (cell.max() + 1) + cell, 0)
        _, inv = np.unique(key, return_inverse=True)
        lab = inv.reshape(H, W)
        n = int(lab.max())
    rep = {'patches': int(n), 'texels': int(masks[ref].sum()), 'unfilled': 0}
    dirs = [(np.cos(a), np.sin(a)) for a in np.linspace(0, 2 * np.pi, 16, endpoint=False)]
    lab_img = None
    if label is not None:
        li = images[label]
        lh, lw = li.shape[:2]
        flat = li.reshape(lh, lw, -1).astype(np.int64)
        code = np.zeros((lh, lw), np.int64)
        for c in range(flat.shape[2]):
            code = code * 256 + flat[..., c]
        yy, xx = np.mgrid[0:H, 0:W]
        lab_img = code[np.clip(((yy + 0.5) * lh / H).astype(int), 0, lh - 1),
                       np.clip(((xx + 0.5) * lw / W).astype(int), 0, lw - 1)]
    for k in range(1, n + 1):
        ys, xs = np.nonzero(lab == k)
        want = None
        if lab_img is not None:
            pm = lab == k
            ring = ndimage.binary_dilation(pm, iterations=3) & ~masks[ref] & (charts[ref] >= 0)
            if ring.any():
                vals, cnt = np.unique(lab_img[ring], return_counts=True)
                want = vals[cnt.argmax()]
        # patch width: twice the largest distance to its border
        sub = lab[max(ys.min() - 1, 0):ys.max() + 2, max(xs.min() - 1, 0):xs.max() + 2] == k
        width = 2 * ndimage.distance_transform_edt(sub).max()
        ch = charts[ref][ys, xs]
        best = None
        for f in steps:
            for dx, dy in dirs:
                sx = np.rint(xs + dx * width * f + 1).astype(int)
                sy = np.rint(ys + dy * width * f + 1).astype(int)
                ok = (sx >= 0) & (sx < W) & (sy >= 0) & (sy < H)
                if not ok.all():
                    continue
                if want is not None and (lab_img[sy, sx] == want).mean() < 0.9:
                    continue
                if (charts[ref][sy, sx] == ch).all() and not masks[ref][sy, sx].any():
                    best = (dx * (width * f + 1) / W, dy * (width * f + 1) / H)
                    break
            if best:
                break
        if best is None:
            # no clean shift (small far-LOD charts): each texel takes the nearest unmasked texel of its own chart
            rep['nearest'] = rep.get('nearest', 0) + int(len(ys))
            c0 = np.bincount(np.maximum(ch, 0)).argmax() if (ch >= 0).any() else -1
            for name, img in images.items():
                h, w = img.shape[:2]
                cht = charts[name] if name in charts else None
                yy = np.clip((ys + 0.5) * h / H, 0, h - 1).astype(int)
                xx = np.clip((xs + 0.5) * w / W, 0, w - 1).astype(int)
                if cht is None:
                    continue
                cref = cht[yy, xx]
                c_here = np.bincount(np.maximum(cref, 0)).argmax() if (cref >= 0).any() else c0
                valid = (cht == c_here) & ~masks[name]
                if want is not None:
                    lv = lab_img[np.clip(((np.arange(h) + 0.5) * H / h).astype(int), 0, H - 1)][:,
                                 np.clip(((np.arange(w) + 0.5) * W / w).astype(int), 0, W - 1)]
                    if (valid & (lv == want)).any():
                        valid &= lv == want
                if not valid.any():
                    rep['unfilled'] += int(len(ys))
                    continue
                _, (iy, ix) = ndimage.distance_transform_edt(~valid, return_indices=True)
                img[yy, xx] = img[iy[yy, xx], ix[yy, xx]]
            continue
        for name, img in images.items():
            h, w = img.shape[:2]
            m = masks[name]
            # this patch at this image's size
            yy = np.clip((ys + 0.5) * h / H, 0, h - 1).astype(int)
            xx = np.clip((xs + 0.5) * w / W, 0, w - 1).astype(int)
            keep = m[yy, xx]
            yy, xx = yy[keep], xx[keep]
            sy = np.clip(np.rint((yy + 0.5) + best[1] * h - 0.5).astype(int), 0, h - 1)
            sx = np.clip(np.rint((xx + 0.5) + best[0] * w - 0.5).astype(int), 0, w - 1)
            if name in tone and len(yy):
                # the copy takes the surroundings' tone: the clean ring round the patch against the ring round
                # the source, mean per channel
                pm = np.zeros((h, w), bool)
                pm[yy, xx] = True
                # (painted texels only: chart texels on both sides; the shift is capped at 32 levels)
                ring = ndimage.binary_dilation(pm, iterations=3) & ~m
                if name in charts:
                    ring &= charts[name] >= 0
                ry, rx = np.nonzero(ring)
                qy = np.clip(np.rint((ry + 0.5) + best[1] * h - 0.5).astype(int), 0, h - 1)
                qx = np.clip(np.rint((rx + 0.5) + best[0] * w - 0.5).astype(int), 0, w - 1)
                if name in charts:
                    ok = (charts[name][qy, qx] >= 0) & ~m[qy, qx]
                    ry, rx, qy, qx = ry[ok], rx[ok], qy[ok], qx[ok]
                delta = np.clip(img[ry, rx].astype(np.float32).mean(0) - img[qy, qx].astype(np.float32).mean(0),
                                -32, 32) if len(ry) >= 8 else 0.0
                img[yy, xx] = np.clip(img[sy, sx].astype(np.float32) + delta, 0, 255).astype(img.dtype)
                continue
            img[yy, xx] = img[sy, sx]
    return rep
