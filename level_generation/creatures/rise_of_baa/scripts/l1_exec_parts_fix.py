#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (L2's round 2 of the Executioner head masters): put the paint's inner part boundaries on the
mesh's part-ID mask (L2's references_hd/head/input_renders/parts/<view>_parts.npy: 1 hair, 2 face skin, 3 horn near
the skull, 4 ear, 5 eyes/fire, 6 mouth and other, 7 outer horn whose outline is the alpha). Masking only, no
regeneration.

1. Horn: the master's ivory is a layer; a thin-plate warp moves its inner edges onto the mask's horn edges (3 and 7)
   with the outer horn outline held still, and the warped paint is used inside the horn mask only.
2. Then per part, pixels painted as the wrong class are refilled from the master's own texture of the right class
   (reflection across the nearest right-class pixel, so strands and ridges continue; no flat fill): ivory only on
   horn, hair texture only on hair (fire and skin on hair are clipped), red only on face and ear. Black (beard, brows)
   and fire stay allowed on face skin, as in L2's checker. Small isolated highlights inside the hair are kept.
The colour classes are those of L2's checker (rob_executioner_claude/scripts/head_parts_check.py). Alpha unchanged.

    l1_exec_parts_fix.py <view> [--src master.png]       writes references_hd/head/<view>.png
The round 1 master is kept in references_hd/head/raw/round1/<view>.png and is the default source.
"""
import argparse
import shutil
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.interpolate import RBFInterpolator

from l1_exec_head_warp import edge_and_normals, thin

R = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head")
W = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/exec_headfix")
# wrong-class pieces at most THIN px across are left as painted (see the refill loop)
THIN = 5.0


def master_class(rgba):
    """L2's checker classes: 1 hair (dark), 2 red, 3 horn (ivory), 5 fire, 6 other; 0 outside."""
    rgb = rgba[..., :3].astype(float) / 255
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx = rgb.max(-1)
    mn = rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    c = np.zeros(r.shape, np.uint8)
    inside = rgba[..., 3] >= 128
    hair = (mx < 0.27) & (sat < 0.6)
    red = (r > 0.2) & (r > 1.6 * g) & (r > 1.6 * b) & ~hair
    horn = (mx > 0.3) & (sat < 0.5) & (r >= g) & (g >= 0.9 * b) & ~red
    fire = (r > 0.75) & (g > 0.3) & (b < 0.45) & (sat > 0.45)
    c[inside] = 6
    c[inside & hair] = 1
    c[inside & red] = 2
    c[inside & horn] = 3
    c[inside & fire] = 5
    return c


def horn_parts(parts):
    """The horns: id 7 and the id-3 pieces of 2000 px or more (the mesh also labels the teeth and small bits 3)."""
    lab, n = ndimage.label(parts == 3)
    sizes = ndimage.sum(parts == 3, lab, range(1, n + 1)) if n else []
    big = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s >= 2000])
    return big | (parts == 7), big


def band_pixels(raw):
    """The pixels L2's checker counts (opening by 2), grown back to the raw extent within 3 px."""
    core = ndimage.binary_opening(raw, iterations=2)
    return ndimage.binary_dilation(core, iterations=3) & raw


def refill(img, target, source):
    """Target pixels take the paint at the reflection of p across its nearest source pixel n (2n - p), or n itself
    when the reflection is not a source pixel."""
    H, Wd = target.shape
    if not target.any() or not source.any():
        return img
    _, (iy, ix) = ndimage.distance_transform_edt(~source, return_indices=True)
    yy, xx = np.mgrid[0:H, 0:Wd]
    ry = np.clip(2 * iy - yy, 0, H - 1)
    rx = np.clip(2 * ix - xx, 0, Wd - 1)
    use_r = source[ry, rx]
    sy = np.where(use_r, ry, iy)
    sx = np.where(use_r, rx, ix)
    # pieces wider than 8 px first try one shift of the whole piece (coherent texture, as a painter's clone brush):
    # the smallest shift on rings of 16 directions whose source is valid for at least 85 % of the piece
    lab, n = ndimage.label(target)
    if n:
        hw = ndimage.maximum(ndimage.distance_transform_edt(target), lab, range(1, n + 1))
        for i in range(1, n + 1):
            if hw[i - 1] <= 4.0:
                continue
            py, px = np.nonzero(lab == i)
            best = None
            for rad in (12, 18, 24, 32, 42, 54, 68, 85, 105):
                if rad < hw[i - 1]:
                    continue
                for k in range(16):
                    ang = 2 * np.pi * k / 16
                    oy, ox = int(round(rad * np.sin(ang))), int(round(rad * np.cos(ang)))
                    qy, qx = py + oy, px + ox
                    ok = (qy >= 0) & (qy < H) & (qx >= 0) & (qx < Wd)
                    ok[ok] = source[qy[ok], qx[ok]]
                    if ok.mean() >= 0.85 and (best is None or ok.mean() > best[0]):
                        best = (ok.mean(), oy, ox)
                if best is not None:
                    break
            if best is not None:
                _, oy, ox = best
                qy, qx = np.clip(py + oy, 0, H - 1), np.clip(px + ox, 0, Wd - 1)
                good = source[qy, qx]
                sy[py[good], px[good]] = qy[good]
                sx[py[good], px[good]] = qx[good]
    out = img.copy()
    # the tone comes from the source pixels around p (a normalised Gaussian of the source, sigma 4 px), the detail
    # from the reflected pixel (its paint minus the same local tone at its own place): no flat blocks, no tone jumps
    f = img[..., :3].astype(np.float32)
    s = source.astype(np.float32)
    den = ndimage.gaussian_filter(s, 4.0)
    tone = np.stack([ndimage.gaussian_filter(f[..., c] * s, 4.0) for c in range(3)], -1) / \
        np.maximum(den, 1e-4)[..., None]
    detail = f[sy[target], sx[target]] - tone[sy[target], sx[target]]
    matched = tone[target] + detail
    # deeper than a few px from any source pixel the local tone is undefined: there the copied paint is used as is
    wgt = np.clip(den[target] / 0.25, 0, 1)[:, None]
    res = wgt * matched + (1 - wgt) * f[sy[target], sx[target]]
    out[target, :3] = np.clip(np.round(res), 0, 255).astype(np.uint8)
    return out


def warp_layer(m, parts, name, bmask, mmask, outside_ok, report, ring=34, maxd=46, skip_outline=True, fixed=None):
    """Move the master's paint of one part so that its inner edges lie on the part mask's edges. Pairs: the mask's
    edge points whose outside neighbour (3 px along the outward normal) is one of outside_ok, each to the nearest
    master edge point with the same facing. Anchors (no shift): the alpha outline near the part, a ring of points
    ring px outside the part, and the canvas corners, so the warp stays local and the hair around the part moves
    with it. Returns the warped image and the shift magnitude."""
    from scipy.spatial import cKDTree
    H, Wd = parts.shape
    alpha = m[..., 3] >= 128
    outline = alpha & ~ndimage.binary_erosion(alpha)
    near_out = ndimage.binary_dilation(outline, iterations=4)
    bp, bn = thin(*edge_and_normals(bmask), 7.0)
    mp, mn = edge_and_normals(mmask)
    keep_m = ~near_out[mp[:, 1].astype(int), mp[:, 0].astype(int)] if skip_outline else np.ones(len(mp), bool)
    mp, mn = mp[keep_m], mn[keep_m]
    pairs = []
    if len(mp):
        tree = cKDTree(mp)
        for p, n in zip(bp, bn):
            if skip_outline and near_out[int(p[1]), int(p[0])]:
                continue
            qx = int(np.clip(round(p[0] + 3 * n[0]), 0, Wd - 1))
            qy = int(np.clip(round(p[1] + 3 * n[1]), 0, H - 1))
            if parts[qy, qx] not in outside_ok:
                continue
            d, idx = tree.query(p, k=16, distance_upper_bound=maxd)
            for dist, j in zip(np.atleast_1d(d), np.atleast_1d(idx)):
                if not np.isfinite(dist):
                    break
                if float(np.dot(mn[j], n)) > 0.7:
                    pairs.append((mp[j], p))
                    break
    ys, xs = np.nonzero(outline & ndimage.binary_dilation(bmask, iterations=ring))
    anchors = thin(np.stack([xs, ys], 1).astype(np.float64), np.zeros((len(xs), 2)), 14.0)[0]
    dist_out = ndimage.distance_transform_edt(~bmask)
    ring_px = (np.abs(dist_out - ring) < 0.8) & alpha
    ys, xs = np.nonzero(ring_px)
    ring_pts = thin(np.stack([xs, ys], 1).astype(np.float64), np.zeros((len(xs), 2)), 16.0)[0]
    extra = np.zeros((0, 2))
    if fixed is not None:
        # parts that must not move (eyes, mouth): anchors along their edges inside the ring
        fe = fixed & ~ndimage.binary_erosion(fixed) & (dist_out < ring)
        ys, xs = np.nonzero(fe)
        if len(xs):
            extra = thin(np.stack([xs, ys], 1).astype(np.float64), np.zeros((len(xs), 2)), 12.0)[0].reshape(-1, 2)
    anchors = np.concatenate([anchors.reshape(-1, 2), ring_pts.reshape(-1, 2), extra,
                              [[0, 0], [Wd - 1, 0], [0, H - 1], [Wd - 1, H - 1]]])
    ctrl = np.concatenate([np.array([b for _, b in pairs]), anchors]) if pairs else anchors
    disp = np.concatenate([np.array([m_ - b for m_, b in pairs]), np.zeros_like(anchors)]) if pairs else \
        np.zeros_like(anchors)
    smooth = np.concatenate([np.full(len(pairs), 4.0), np.zeros(len(anchors))])
    rbf = RBFInterpolator(ctrl, disp, kernel="thin_plate_spline", smoothing=smooth)
    step = 4
    gy, gx = np.mgrid[0:H:step, 0:Wd:step]
    d = rbf(np.stack([gx.ravel(), gy.ravel()], 1).astype(np.float64)).reshape(gy.shape + (2,))
    dx = ndimage.zoom(d[..., 0], (H / d.shape[0], Wd / d.shape[1]), order=1)[:H, :Wd]
    dy = ndimage.zoom(d[..., 1], (H / d.shape[0], Wd / d.shape[1]), order=1)[:H, :Wd]
    pm = m.astype(np.float32).copy()
    pm[..., :3] *= pm[..., 3:4] / 255.0
    yy, xx = np.mgrid[0:H, 0:Wd].astype(np.float32)
    w = np.stack([ndimage.map_coordinates(pm[..., c], [yy + dy, xx + dx], order=1, mode="nearest")
                  for c in range(4)], -1)
    a = w[..., 3:4]
    w[..., :3] = np.where(a > 0.5, w[..., :3] * 255.0 / np.maximum(a, 1e-3), 0)
    w[..., 3] = m[..., 3]
    w = np.clip(np.round(w), 0, 255).astype(np.uint8)
    shift = np.hypot(dx, dy)
    mag = shift[bmask]
    report.append(f"{name} warp: {len(pairs)} edge pairs, {len(anchors)} anchors, shift on the part max "
                  f"{mag.max():.1f} px, median {np.median(mag):.1f} px")
    return w, shift


def fit_teeth(out, parts, teeth0, bh, report, K=10, F=12):
    """Stretch the master's painted teeth row onto the mask's teeth, the lips above and below following. Backward
    map: first across (the mask's teeth columns onto the painted teeth's columns), then per column down (the mask's
    teeth span [a, b] onto the painted span [c, d], the K rows above and below eased back to no shift). The shift
    fades to none over F columns past either end of the teeth."""
    H, Wd = parts.shape
    mc = master_class(out)
    near = ndimage.binary_dilation(teeth0, iterations=16) & ~ndimage.binary_dilation(bh, iterations=8)
    P = (mc == 3) & near
    lab, n = ndimage.label(P)
    if n:
        sizes = ndimage.sum(P, lab, range(1, n + 1))
        # pieces of 15 px or more whose rows reach the mask's teeth rows (not a highlight on the nose)
        ty0, ty1 = np.nonzero(teeth0)[0].min(), np.nonzero(teeth0)[0].max()
        keep = []
        for i in range(n):
            ys_i = np.nonzero(lab == i + 1)[0]
            if sizes[i] >= 15 and ys_i.max() >= ty0 - 2 and ys_i.min() <= ty1 + 6:
                keep.append(i + 1)
        P = np.isin(lab, keep)
    if P.sum() < 40:
        report.append("teeth fit: no painted teeth near the mask's")
        return out
    mys, mxs = np.nonzero(teeth0)
    pys, pxs = np.nonzero(P)
    mx0, mx1, px0, px1 = mxs.min(), mxs.max(), pxs.min(), pxs.max()
    # across: x (destination) -> x (source)
    xs = np.arange(Wd, dtype=np.float64)
    xsrc = np.interp(xs, [-1e4, mx0 - F, mx0, mx1, mx1 + F, 1e4], [-1e4, mx0 - F, px0, px1, mx1 + F, 1e4])
    # per column spans, smoothed along x
    cols = np.arange(mx0, mx1 + 1)
    a = np.array([np.nonzero(teeth0[:, x])[0].min() if teeth0[:, x].any() else np.nan for x in cols])
    b = np.array([np.nonzero(teeth0[:, x])[0].max() if teeth0[:, x].any() else np.nan for x in cols])
    pc = np.arange(px0, px1 + 1)
    c0 = np.array([np.nonzero(P[:, x])[0].min() if P[:, x].any() else np.nan for x in pc])
    d0 = np.array([np.nonzero(P[:, x])[0].max() if P[:, x].any() else np.nan for x in pc])

    def fill(v):
        ok = np.isfinite(v)
        idx = np.arange(len(v))
        return np.interp(idx, idx[ok], v[ok])

    def smooth(v):
        return ndimage.uniform_filter1d(ndimage.median_filter(v, 5, mode="nearest"), 5, mode="nearest")

    a, b, c0, d0 = smooth(fill(a)), smooth(fill(b)), smooth(fill(c0)), smooth(fill(d0))
    c = np.interp(xsrc[cols], pc, c0)
    d = np.interp(xsrc[cols], pc, d0)
    # keep the column map monotonic (no mirrored copies): a - K < c < d < b + K
    c = np.clip(c, a - K + 3, b + K - 5)
    d = np.clip(d, c + 2, b + K - 3)
    # rows: dest y -> source y per column; outside the teeth columns the vertical shift fades over F columns
    y0, y1 = int(max(np.nanmin(a) - K - 2, 0)), int(min(np.nanmax(b) + K + 2, H - 1))
    yy = np.arange(y0, y1 + 1, dtype=np.float64)
    src_y = np.repeat(yy[:, None], Wd, 1)
    src_x = np.repeat(xsrc[None, :], len(yy), 0)
    for i, x in enumerate(cols):
        src_y[:, x] = np.interp(yy, [-1e4, a[i] - K, a[i], b[i], b[i] + K, 1e4],
                                [-1e4, a[i] - K, c[i], d[i], b[i] + K, 1e4])
    for x in range(mx0 - F, mx0):
        t = (x - (mx0 - F)) / F
        src_y[:, x] = yy + t * (src_y[:, mx0] - yy)
    for x in range(mx1 + 1, mx1 + F + 1):
        t = ((mx1 + F) - x) / F
        src_y[:, x] = yy + t * (src_y[:, mx1] - yy)
    xs0, xs1 = mx0 - F, mx1 + F + 1
    block = out[y0:y1 + 1].copy()
    sy = src_y[:, xs0:xs1]
    sx = src_x[:, xs0:xs1]
    for ch in range(3):
        block[:, xs0:xs1, ch] = np.clip(np.round(ndimage.map_coordinates(
            out[..., ch].astype(np.float32), [sy, sx], order=1, mode="nearest")), 0, 255).astype(np.uint8)
    region = np.zeros(parts.shape, bool)
    region[y0:y1 + 1, xs0:xs1] = True
    region &= out[..., 3] >= 128
    res = out.copy()
    res[region, :3] = block[region[y0:y1 + 1], :3]
    report.append(f"teeth fit: columns {mx0}-{mx1} from {px0}-{px1}, rows {np.median(a):.0f}-{np.median(b):.0f} "
                  f"from {np.median(c):.0f}-{np.median(d):.0f} (medians)")
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("view")
    ap.add_argument("--src", default="")
    ap.add_argument("--no-horn-warp", action="store_true")
    ap.add_argument("--no-ear-warp", action="store_true")
    ap.add_argument("--teeth", choices=("keep", "shift", "refill", "both"), default="both")
    args = ap.parse_args()
    v = args.view
    W.mkdir(parents=True, exist_ok=True)
    keep = R / "raw/round1"
    keep.mkdir(parents=True, exist_ok=True)
    if not (keep / f"{v}.png").exists():
        shutil.copy2(R / f"{v}.png", keep / f"{v}.png")
    src = Path(args.src) if args.src else keep / f"{v}.png"
    m = np.asarray(Image.open(src).convert("RGBA")).copy()
    parts = np.load(R / f"input_renders/parts/{v}_parts.npy")
    alpha = m[..., 3] >= 128
    report = []

    out = m.copy()
    bh, horn3 = horn_parts(parts)
    small3 = (parts == 3) & ~horn3
    # the teeth are the small id-3 pieces in the mouth rows (y 740-775 in all five cameras); the old earring at the
    # ear lobe is also a small id-3 piece and is not one of them
    lab3, _ = ndimage.label(small3)
    rows = np.zeros(parts.shape, bool)
    rows[740:776] = True
    at_mouth = small3 & rows
    teeth0 = np.isin(lab3, np.unique(lab3[at_mouth])) if at_mouth.any() else at_mouth
    if not args.no_horn_warp:
        mc0 = master_class(m)
        # horns: ivory onto the horn mask; the warped paint is used on the horn and on the hair within the ring
        mh = ndimage.binary_fill_holes(ndimage.binary_closing(mc0 == 3, iterations=2)) | ((parts == 7) & alpha)
        mh &= ~ndimage.binary_dilation(small3, iterations=4)
        # the whole ring moves (horn, hair and skin together, the shift easing to none at the ring), so the skin
        # just outside the painted horn edge lands just outside the mask's horn edge: no seams, no ivory left on skin
        fixed = np.isin(parts, (5, 6)) | teeth0
        w, shift = warp_layer(m, parts, "horn", bh, mh, (1, 2), report, fixed=fixed)
        use = ndimage.binary_dilation(bh, iterations=34) & alpha & ~ndimage.binary_dilation(fixed, iterations=2)
        out[use, :3] = w[use, :3]
        # ears: their red onto the ear mask where it meets the hair, the hair around moving with it
        ear = parts == 4
        if ear.sum() > 200 and not args.no_ear_warp:
            near_ear = ndimage.binary_dilation(ear, iterations=50)
            mc1 = master_class(out)
            me = ndimage.binary_fill_holes(ndimage.binary_closing((mc1 == 2) & near_ear, iterations=2)) & near_ear
            fixed2 = fixed | bh
            w2, shift2 = warp_layer(out, parts, "ear", ear, me, (1,), report, fixed=fixed2)
            use2 = ndimage.binary_dilation(ear, iterations=34) & alpha & ~ndimage.binary_dilation(fixed2, iterations=2)
            out[use2, :3] = w2[use2, :3]
        # teeth: the master's ivory at the mouth onto the mask's teeth, the lips around moving with them
        if teeth0.sum() > 50 and args.teeth in ("shift", "both"):
            out = fit_teeth(out, parts, teeth0, bh, report)

    # per part: wrong class -> the master's own texture of the right class
    rim = ndimage.binary_dilation(np.isin(parts, (0, 5, 6)) | small3, iterations=2)
    changed = np.zeros(parts.shape, bool)
    for rnd in range(2):
        mc = master_class(out)
        for name, part_ok, cls_ok, src_cls in (
                ("horn", horn3, (3,), 3),
                ("hair", parts == 1, (1,), 1),
                ("red", np.isin(parts, (2, 4)), (1, 2, 5), 2)):
            wrong = band_pixels(part_ok & alpha & ~np.isin(mc, cls_ok) & ~rim)
            # one solid region instead of fragments: close the gaps between wrong pieces within the part
            if name != "hair":
                wrong = ndimage.binary_closing(wrong, iterations=3) & part_ok & alpha & ~rim
                # thin rims (at most THIN px across: the painted shading along a horn root or a lip) stay as
                # painted; a flat refill of them reads as blocky, and the checker's 8 px limit allows them
                lab, n = ndimage.label(wrong)
                if n and THIN > 0:
                    hw = ndimage.maximum(ndimage.distance_transform_edt(wrong), lab, range(1, n + 1))
                    wrong = np.isin(lab, [i + 1 for i in range(n) if hw[i] > THIN / 2.0])
            if name == "hair":
                # small isolated highlights inside the hair stay; refill pieces that are wide or touch another part
                lab, n = ndimage.label(wrong)
                if n:
                    other = ndimage.binary_dilation(~(parts == 1), iterations=3)
                    dist = ndimage.distance_transform_edt(wrong)
                    wide = ndimage.maximum(dist, lab, range(1, n + 1)) > 2.0
                    touch = ndimage.maximum(other, lab, range(1, n + 1)) > 0
                    keep_ids = [i + 1 for i in range(n) if wide[i] or touch[i]]
                    wrong = np.isin(lab, keep_ids)
                # tiny hair pieces of the mask (the dots in the nostrils) keep the skin paint
                labh, nh = ndimage.label(parts == 1)
                if nh:
                    hsz = ndimage.sum(parts == 1, labh, range(1, nh + 1))
                    wrong &= np.isin(labh, [i + 1 for i in range(nh) if hsz[i] >= 150])
            source = part_ok & alpha & (mc == src_cls) & ~wrong
            # sample from the clean inside of the right class, not from its fringe of mixed pixels
            clean = ndimage.binary_erosion(ndimage.binary_opening(source, iterations=2), iterations=2)
            if clean.sum() > 0.5 * source.sum():
                source = clean
            if name == "red":
                # refill only the bands along hair and horn; the glossy skin's own highlights inside the face and
                # ears keep their shape and are tinted red instead (green and blue down to r / 1.7)
                # (and around the teeth: painted teeth that lie on the lips become lip, not pink teeth)
                zone = ndimage.binary_dilation(np.isin(parts, (1, 3, 7)) & ~small3, iterations=16) | \
                    (ndimage.binary_dilation(teeth0, iterations=16) & (mc == 3))
                tint = wrong & ~zone
                if tint.any():
                    px = out[tint, :3].astype(np.float32)
                    cap = px[:, 0:1] / 1.7
                    px[:, 1:3] = np.minimum(px[:, 1:3], cap)
                    # the deepest crevices (too dark to count as red) count as the black allowed on skin
                    dark = px[:, 0] < 56
                    px[dark, 1:3] = np.maximum(px[dark, 1:3], 0.45 * px[dark, 0:1])
                    out[tint, :3] = np.round(px).astype(np.uint8)
                    changed |= tint
                    if rnd == 0:
                        report.append(f"skin highlights tinted: {int(tint.sum())} px")
                wrong &= zone
                # skin from its own part: ear red for the ear, face red for the face
                for pid in (2, 4):
                    t = wrong & (parts == pid)
                    s = source & (parts == pid)
                    out = refill(out, t, s if s.sum() > 200 else source)
            else:
                out = refill(out, wrong, source)
            changed |= wrong
            if rnd == 0:
                report.append(f"{name}: refilled {int(wrong.sum())} px")
        # the teeth (small id-3 pieces at the mouth): ivory from the master's own teeth nearby. Small id-3 pieces
        # elsewhere (the old earring at the ear lobe) keep their skin or hair paint: the brief has no earring.
        mc = master_class(out)
        teeth = teeth0
        t = teeth & alpha & (mc != 3) & (args.teeth in ("refill", "both"))
        t = band_pixels(t)
        s = (mc == 3) & alpha & ndimage.binary_dilation(teeth, iterations=30) & ~bh & ~t
        out = refill(out, t, s)
        changed |= t
        if rnd == 0:
            report.append(f"teeth: refilled {int(t.sum())} px")
    # the alpha is the round 1 master's (= the input render's, conformed); with another source (03 from the mirrored
    # 04) the few pixels that differ take the nearest paint
    ref_a = np.asarray(Image.open(keep / f"{v}.png").convert("RGBA"))[..., 3]
    new_px = (ref_a >= 128) & ~alpha
    if new_px.any():
        _, (iy, ix) = ndimage.distance_transform_edt(~alpha, return_indices=True)
        out[new_px, :3] = out[iy[new_px], ix[new_px], :3]
        report.append(f"alpha from round 1: {int(new_px.sum())} px newly opaque filled")
    out[..., 3] = ref_a
    out[ref_a == 0, :3] = 0
    Image.fromarray(out).save(R / f"{v}.png")
    vis = out[..., :3].astype(np.float32) * 0.5
    vis[changed] = (255, 0, 255)
    if not args.no_horn_warp:
        moved = np.any(out[..., :3] != m[..., :3], -1) & bh & ~changed
        vis[moved] = vis[moved] * 0.4 + np.array([0, 255, 255]) * 0.6
    Image.fromarray(vis.astype(np.uint8)).save(W / f"{v}_changed.png")
    print(f"{v}: " + "; ".join(report))


if __name__ == "__main__":
    main()
