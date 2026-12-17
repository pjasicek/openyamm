"""Body paint views for Meshy (reviewer notes, 2026-12-10): remove the back part (crescents) from the tier masters
and zero the RGB of fully transparent pixels.

Crescent pixels: low-saturation pixels above the belt, outside the head ellipse (given per view), not robe-coloured,
grown by 2 px. Where the base master (L1's refit aligns the tier masters to it) has garment there, the hole is filled
with the base's pixel recoloured to the tier's robe (robe median colour x base luminance / base garment median); where
the base has hair or nothing, the pixel becomes transparent (the variant's head is bald).
Usage: python3 prep_views.py <tier dir> <base masters dir> <out dir> <head ellipses json>
  ellipses json: {"01_front.png": [cx, cy, ax, ay], ...} (image pixels)."""
import sys, os, json
import numpy as np
from PIL import Image
from scipy import ndimage


def hsv(rgb):
    mx = rgb.max(-1); mn = rgb.min(-1); d = mx - mn
    s = np.where(mx > 0, d / np.maximum(mx, 1e-6), 0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    h = np.zeros_like(mx)
    m = d > 1e-6
    rc = np.where(m, (mx - r) / np.maximum(d, 1e-6), 0)
    gc = np.where(m, (mx - g) / np.maximum(d, 1e-6), 0)
    bc = np.where(m, (mx - b) / np.maximum(d, 1e-6), 0)
    h = np.where(r == mx, bc - gc, np.where(g == mx, 2 + rc - bc, 4 + gc - rc))
    h = (h / 6) % 1.0
    return h, s, mx


tier, base_dir, out, ell_path = sys.argv[1:5]
ellipses = json.load(open(ell_path))
os.makedirs(out, exist_ok=True)
log = {}
for name in ('01_front.png', '02_back.png', '03_left.png', '04_right.png'):
    t = np.array(Image.open(os.path.join(tier, name)).convert('RGBA')).astype(np.float64) / 255
    b = np.array(Image.open(os.path.join(base_dir, name)).convert('RGBA')).astype(np.float64) / 255
    assert t.shape == b.shape, (name, t.shape, b.shape)
    H, W = t.shape[:2]
    h, s, v = hsv(t[..., :3])
    yy, xx = np.mgrid[0:H, 0:W]
    shapes = ellipses[name] if isinstance(ellipses[name][0], list) else [ellipses[name]]
    head = np.zeros((H, W), bool)
    for cx, cy, ax, ay in shapes:
        head |= ((xx - cx) / ax) ** 2 + ((yy - cy) / ay) ** 2 <= 1.0
    cx, cy, ax, ay = shapes[0]
    robe = (h > 0.58) & (h < 0.78) & (s > 0.18)
    opaque = t[..., 3] > 0.02
    # rows the back part reaches (below them: belt, hands, sandals stay untouched)
    row_limit = {'01_front.png': 0.30, '02_back.png': 0.31}.get(name, 0.36) * H
    # the head (skull with ears, neck): protected ellipses measured on the master (head_ellipses json); in the
    # outer rim of the skull ellipse the crescent's warm-grey metal and dark engraving are still removed
    r0 = np.sqrt(((xx - cx) / ax) ** 2 + ((yy - cy) / ay) ** 2)
    rim = (r0 > 0.82) & (r0 <= 1.0)
    metal_in_head = rim & (((h > 0.055) & (h < 0.13) & (s < 0.11)) | (v < 0.35)) & (name in ("01_front.png", "02_back.png"))
    cres = opaque & (yy < row_limit) & ((~head & ~robe & (s < 0.30)) | metal_in_head)
    # keep only big components (the crescents), drop specks
    lab, nl = ndimage.label(cres)
    sizes = ndimage.sum(cres, lab, range(1, nl + 1))
    keep = np.isin(lab, 1 + np.where(sizes > 400)[0])
    cres = ndimage.binary_dilation(keep, iterations=2) & opaque & (yy < row_limit) & (~head | metal_in_head)
    # fill
    bh, bs, bv = hsv(b[..., :3])
    base_op = b[..., 3] > 0.5
    base_hair = base_op & (bh > 0.03) & (bh < 0.14) & (bs > 0.28)
    base_garment = base_op & ~base_hair
    lum_t = t[..., :3] @ np.array([0.2126, 0.7152, 0.0722])
    lum_b = b[..., :3] @ np.array([0.2126, 0.7152, 0.0722])
    rows = (yy > 0.25 * H) & (yy < 0.45 * H)
    robe_ref = t[robe & rows & opaque][:, :3]
    robe_med = np.median(robe_ref, 0) if len(robe_ref) else np.array([0.46, 0.46, 0.7])
    robe_lum = float(np.median(lum_t[robe & rows & opaque])) if len(robe_ref) else 0.47
    garment_lum = float(np.median(lum_b[base_garment & rows])) if (base_garment & rows).any() else 0.6
    # only the back view hides garment behind the crescents; in the other views they stand behind the body
    fill = cres & base_garment & ~head if name == "02_back.png" else np.zeros_like(cres)
    clear = cres & ~fill
    o = t.copy()
    if fill.any():
        # broad shading from the tier's own robe around the hole (nearest robe pixel of a blurred luminance),
        # fold detail from the base (high-pass, clamped), colour the tier's robe
        src = robe & opaque & ~cres
        wsum = ndimage.gaussian_filter(src.astype(float), 12)
        lsum = ndimage.gaussian_filter(np.where(src, lum_t, 0.0), 12)
        lf_map = np.where(wsum > 1e-3, lsum / np.maximum(wsum, 1e-3), robe_lum)
        _, (iy, ix) = ndimage.distance_transform_edt(~src, return_indices=True)
        lf = lf_map[iy, ix]
        hf = np.clip(lum_b - ndimage.gaussian_filter(lum_b, 6), -0.06, 0.06)
        lum_robe = max(float(robe_med @ np.array([0.2126, 0.7152, 0.0722])), 1e-3)
        # feather 4 px into the tier's robe around the hole
        dist = ndimage.distance_transform_edt(~fill)
        band = (dist > 0) & (dist <= 4) & robe & opaque & ~cres
        region = fill | band
        wgt = np.where(fill, 1.0, 1.0 - dist / 5.0)[region][:, None]
        rec = robe_med[None, :] / lum_robe * (lf[region] + hf[region])[:, None]
        o[region, :3] = np.clip(wgt * rec + (1 - wgt) * t[region, :3], 0, 1)
        o[fill, 3] = 1.0
    o[clear, 3] = 0.0
    # thin crescent fringe left on the head outline: opening of the alpha inside the head zone
    alpha = o[..., 3] > 0.02
    zone = ndimage.binary_dilation(((xx - cx) / ax) ** 2 + ((yy - cy) / ay) ** 2 <= 1.0, iterations=12)
    opened = ndimage.binary_opening(alpha, structure=np.ones((7, 7)))
    o[zone & alpha & ~opened, 3] = 0.0
    # floating specks (crescent remnants): keep the largest opaque component only
    lab, nl = ndimage.label(o[..., 3] > 0.02)
    if nl > 1:
        sizes = ndimage.sum(np.ones_like(lab), lab, range(1, nl + 1))
        o[(lab > 0) & (lab != 1 + int(np.argmax(sizes))), 3] = 0.0
    o[o[..., 3] <= 0.0, :3] = 0.0
    Image.fromarray((o * 255 + 0.5).astype(np.uint8), 'RGBA').save(os.path.join(out, name))
    log[name] = {'crescent_px': int(cres.sum()), 'filled_from_base': int(fill.sum()), 'cleared': int(clear.sum()),
                 'robe_median_rgb': (robe_med * 255).round(1).tolist(), 'head_ellipse': ellipses[name]}
    print(name, log[name])
json.dump(log, open(os.path.join(out, 'prep_views.json'), 'w'), indent=1)
