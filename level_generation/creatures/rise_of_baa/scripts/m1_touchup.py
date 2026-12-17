"""Lane M1 (T2R, 2026-12-12): Claude's paint touch-ups on finished masters (review corrections). Alpha is never
changed. The plan (m1_touchups.json beside this script) lists, per master file, the edits in order; every run starts
from the untouched master kept once as <dir>/raw/pretouch/<name>, so re-runs do not stack, and appends the run to
<dir>/touchups_applied.json (file, edits, sha256 before and after).

    m1_touchup.py [--fresh] [<file substring> ...]   apply the plan (only the matching files if given); --fresh
                                             after the masters were rebuilt by their finish step
    m1_touchup.py --restore <file>           put the untouched master back

Colour rules are HSV ranges, hue in degrees (lo > hi wraps through 0), s and v 0-1:
    {"h": [lo, hi], "s": [lo, hi], "v": [lo, hi]}
Edits (boxes are x0, y0, x1, y1 on the master's canvas):
    hue         box, rule, sample (box whose saturated pixels give the target hue and saturation): recolour
    from_base   box, base (master path), base_rule, tier_rule, ref_box, ref_rule: where the base matches base_rule
                and the master matches tier_rule, paint the base's shading through the master's own colours of
                ref_rule (luminance-quantile ramp); tier_rule "any" repaints all of the box
    bronze      box, rule, colour (hex mid tone): the rule's pixels take the colour, keeping their shading
    spill       box, base, keep_rule (on the base: where the part is), spill_rule (on the master): pixels of the
                spill rule outside the dilated keep area are refilled from the surrounding paint
    shift       box (feature box), base, band (x0, x1, y0, y1), taper: measure the dy against the base, warp the
                band's paint up by it
    teeth       box, rule, colour: lift the rule's pixels to the colour, keeping relative shading
"""
import hashlib
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).parent))
from m1_landmarks import edges, match  # noqa: E402

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")
PLAN = Path(__file__).with_name("m1_touchups.json")
FRESH = "--fresh" in sys.argv


def hsv(rgb: np.ndarray):
    r, g, b = (rgb[..., i] / 255 for i in range(3))
    mx, mn = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b)
    d = mx - mn
    h = np.zeros_like(mx)
    nz = d > 1e-6
    rm = nz & (mx == r)
    gm = nz & (mx == g) & ~rm
    bm = nz & ~rm & ~gm
    h[rm] = ((g - b)[rm] / d[rm]) % 6
    h[gm] = (b - r)[gm] / d[gm] + 2
    h[bm] = (r - g)[bm] / d[bm] + 4
    return h * 60, np.where(mx > 0, d / np.maximum(mx, 1e-6), 0), mx


def from_hsv(h, s, v):
    c = v * s
    hp = (h % 360) / 60
    x = c * (1 - np.abs(hp % 2 - 1))
    z = np.zeros_like(h)
    idx = np.floor(hp).astype(int) % 6
    r = np.choose(idx, [c, x, z, z, x, c])
    g = np.choose(idx, [x, c, c, x, z, z])
    b = np.choose(idx, [z, z, x, c, c, x])
    m = v - c
    return np.stack([r + m, g + m, b + m], -1) * 255


def rule_mask(rgb: np.ndarray, rule) -> np.ndarray:
    if rule == "any":
        return np.ones(rgb.shape[:2], bool)
    if isinstance(rule, list):          # a list of rules: any of them
        return np.logical_or.reduce([rule_mask(rgb, r) for r in rule])
    h, s, v = hsv(rgb)
    m = np.ones(rgb.shape[:2], bool)
    if "h" in rule:
        lo, hi = rule["h"]
        m &= ((h >= lo) & (h <= hi)) if lo <= hi else ((h >= lo) | (h <= hi))
    if "s" in rule:
        m &= (s >= rule["s"][0]) & (s <= rule["s"][1])
    if "v" in rule:
        m &= (v >= rule["v"][0]) & (v <= rule["v"][1])
    return m


def boxmask(shape, box) -> np.ndarray:
    m = np.zeros(shape[:2], bool)
    x0, y0, x1, y1 = box
    m[y0:y1, x0:x1] = True
    return m


def lum(rgb):
    return rgb[..., 0] * 0.299 + rgb[..., 1] * 0.587 + rgb[..., 2] * 0.114


def blend(im, new, m, soft=1.2, edge=0, box=None):
    w = ndimage.gaussian_filter(m.astype(np.float32), soft) * (m | ndimage.binary_dilation(m, iterations=2))
    w = np.clip(w * 1.6, 0, 1)
    if edge and box:    # fade in from the box edges over edge px (no hard seam where the repaint stops)
        h, wd = m.shape
        x0, y0, x1, y1 = box
        yy, xx = np.mgrid[0:h, 0:wd]
        d = np.minimum(np.minimum(xx - x0, x1 - 1 - xx), np.minimum(yy - y0, y1 - 1 - yy))
        w = w * np.clip(d / edge, 0, 1)
    w = w[..., None]
    im[..., :3] = im[..., :3] * (1 - w) + new * w


def ed_hue(im, e):
    rgb = im[..., :3]
    m = boxmask(im.shape, e["box"]) & rule_mask(rgb, e["rule"]) & (im[..., 3] > 0)
    sm = boxmask(im.shape, e["sample"]) & (hsv(rgb)[1] > 0.35) & (im[..., 3] > 200)
    h, s, v = hsv(rgb)
    th = np.median(h[sm]) if sm.sum() else 230.0
    ts = np.median(s[sm])
    new = from_hsv(np.full(h.shape, th), np.full(h.shape, ts), v)
    blend(im, new, m)
    return f"hue: {int(m.sum())} px to hue {th:.0f} sat {ts:.2f}"


def ramp_from(rgb, sel):
    """Luminance-sorted colours of the selected pixels, binned into 64 quantiles."""
    px = rgb[sel]
    order = np.argsort(lum(px))
    px = px[order]
    bins = np.array_split(px, 64)
    return np.array([np.median(b, axis=0) for b in bins if len(b)]), np.sort(lum(rgb[sel]))


def ed_from_base(im, e):
    rgb = im[..., :3]
    base = np.asarray(Image.open(C / e["base"]).convert("RGBA")).astype(np.float32)
    box = boxmask(im.shape, e["box"])
    if "mask_src" in e:
        # the region from another master on the same outline whose colours separate the part cleanly (e.g. tier B's
        # brown thigh feathers against its pale skin and red briefs), closed, holes filled, specks dropped
        src = np.asarray(Image.open(C / e["mask_src"]).convert("RGBA")).astype(np.float32)
        m = box & rule_mask(src[..., :3], e["mask_rule"]) & (src[..., 3] > 0)
        m = ndimage.binary_fill_holes(ndimage.binary_closing(m, iterations=3))
        lab, n = ndimage.label(m)
        sizes = ndimage.sum(m, lab, range(1, n + 1))
        m = np.isin(lab, 1 + np.nonzero(sizes >= e.get("min_px", 400))[0])
        if e.get("mask_exclude"):   # large areas only (a hand, the briefs), not highlight specks on the feathers
            x = ndimage.binary_opening(box & rule_mask(src[..., :3], e["mask_exclude"]), iterations=2)
            lab, n = ndimage.label(x)
            sizes = ndimage.sum(x, lab, range(1, n + 1))
            x = ndimage.binary_fill_holes(np.isin(lab, 1 + np.nonzero(sizes >= 300)[0]))
            m &= ~ndimage.binary_dilation(x, iterations=2)
        m &= (im[..., 3] > 0)
    else:
        m = box & rule_mask(base[..., :3], e["base_rule"]) & (base[..., 3] > 0) & (im[..., 3] > 0)
    m &= rule_mask(rgb, e["tier_rule"])
    m = ndimage.binary_closing(m, iterations=2) & (im[..., 3] > 0) & box
    if e.get("base_dilate"):
        m = ndimage.binary_dilation(m, iterations=e["base_dilate"]) & (im[..., 3] > 0) & box
    ref = boxmask(im.shape, e["ref_box"]) & rule_mask(rgb, e["ref_rule"]) & (im[..., 3] > 200)
    cols, _ = ramp_from(rgb, ref)
    bl = lum(base[..., :3])
    bsel = m if "mask_src" in e else box & rule_mask(base[..., :3], e["base_rule"]) & (base[..., 3] > 0)
    srt = np.sort(bl[bsel])
    q = np.searchsorted(srt, bl[m]) / max(len(srt), 1)
    new = rgb.copy()
    new[m] = cols[np.clip((q * len(cols)).astype(int), 0, len(cols) - 1)]
    blend(im, new, m, 1.0, e.get("edge", 0), e["box"])
    return f"from_base: {int(m.sum())} px repainted from {e['base']} shading with {int(ref.sum())} ref px"


def ed_bronze(im, e):
    rgb = im[..., :3]
    m = boxmask(im.shape, e["box"]) & rule_mask(rgb, e["rule"]) & (im[..., 3] > 0)
    m = ndimage.binary_closing(m, iterations=1) & (im[..., 3] > 0) & boxmask(im.shape, e["box"])
    tgt = np.array([int(e["colour"][i:i + 2], 16) for i in (0, 2, 4)], np.float32)
    lm = lum(rgb)
    mid = np.median(lm[m]) if m.sum() else 128
    shade = (lm / max(mid, 1))[..., None]
    new = np.clip(tgt * np.clip(shade, 0.15, e.get("max_shade", 1.5)) ** e.get("gamma", 0.85), 0, 255)
    blend(im, new, m, 0.8)
    return f"bronze: {int(m.sum())} px to #{e['colour']}"


def ed_spill(im, e):
    rgb = im[..., :3]
    base = np.asarray(Image.open(C / e["base"]).convert("RGBA")).astype(np.float32)
    box = boxmask(im.shape, e["box"])
    keep = ndimage.binary_fill_holes(ndimage.binary_closing(box & rule_mask(base[..., :3], e["keep_rule"]), iterations=e.get("close", 4)))
    if e.get("dilate", 3):
        keep = ndimage.binary_dilation(keep, iterations=e.get("dilate", 3))
    sp = box & ~keep & rule_mask(rgb, e["spill_rule"]) & (im[..., 3] > 0)
    sp = ndimage.binary_dilation(sp, iterations=e.get("grow", 2)) & box & ~keep & (im[..., 3] > 0)
    good = (im[..., 3] > 200) & ~sp & ~keep
    if e.get("source_rule"):      # refill only from this paint (e.g. the skin around a spill)
        good &= rule_mask(rgb, e["source_rule"])
    _, idx = ndimage.distance_transform_edt(~good, return_indices=True)
    new = rgb[idx[0], idx[1]]
    for _ in range(30):     # smooth the copied fill so it reads as skin, not as streaks
        sm = ndimage.uniform_filter(new, size=(5, 5, 1))
        new = np.where(sp[..., None], sm, rgb[idx[0], idx[1]])    # only fill paint, never the part kept
    blend(im, new, sp, 1.0)
    return f"spill: {int(sp.sum())} px refilled"


def ed_shift(im, e):
    if "fixed" in e:     # a measured offset (dx, dy) of the view's feature, for bases edges cannot be matched on
        (dx, dy), c = e["fixed"], 1.0
    else:
        base = Image.open(C / e["base"])
        c, dx, dy = match(edges(base), edges(Image.fromarray(im.round().astype(np.uint8))), e["box"], r=24)
    x0, x1, y0, y1 = e["band"]
    t = e.get("taper", 30)
    h, w = im.shape[:2]

    def ramp(n, lo, hi):
        i = np.arange(n, dtype=np.float32)
        r = np.clip(np.minimum(i - (lo - t), (hi + t) - i) / t, 0, 1)
        return r * r * (3 - 2 * r)

    disp = dy * ramp(h, y0, y1)[:, None] * ramp(w, x0, x1)[None, :]
    dispx = dx * ramp(h, y0, y1)[:, None] * ramp(w, x0, x1)[None, :]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    good = im[..., 3] > 128
    _, idx = ndimage.distance_transform_edt(~good, return_indices=True)
    src = im[..., :3][idx[0], idx[1]]
    new = np.stack([ndimage.map_coordinates(src[..., k], [yy + disp, xx + dispx], order=1, mode="nearest")
                    for k in range(3)], -1)
    m = (np.abs(disp) + np.abs(dispx) > 0.05) & (im[..., 3] > 0)
    im[m, :3] = new[m]
    return f"shift: feature offset dx {dx} dy {dy} (corr {c:.2f}) moved back inside band {e['band']}"


def ed_teeth(im, e):
    rgb = im[..., :3]
    m = boxmask(im.shape, e["box"]) & rule_mask(rgb, e["rule"]) & (im[..., 3] > 0)
    m = ndimage.binary_opening(m, iterations=1)
    if e.get("mask_src"):    # only where another tier of the same head (same view, same features) has its teeth
        src = np.asarray(Image.open(C / e["mask_src"]).convert("RGB")).astype(np.float32)
        t = boxmask(im.shape, e["box"]) & rule_mask(src, e["mask_rule"])
        t = ndimage.binary_opening(t, iterations=1)
        m &= ndimage.binary_dilation(ndimage.binary_fill_holes(ndimage.binary_closing(t, iterations=2)), iterations=e.get("grow", 2))
    tgt = np.array([int(e["colour"][i:i + 2], 16) for i in (0, 2, 4)], np.float32)
    lm = lum(rgb)
    ref = np.percentile(lm[m], 85) if m.sum() else 1
    shade = np.clip(lm / max(ref, 1), 0.45, 1.1)[..., None]
    blend(im, np.clip(tgt * shade, 0, 255), m, 0.8)
    return f"teeth: {int(m.sum())} px to #{e['colour']}"


def ed_copy_tier(im, e):
    """Another tier's paint of the same part (same outline, same mesh), carried over in this tier's colours: where
    the other tier matches src_rule and this one matches tier_rule (inside box), copy the other's pixels with their
    colour statistics moved from the other tier's ref pixels to this tier's ref pixels."""
    rgb = im[..., :3]
    src = np.asarray(Image.open(C / e["src"]).convert("RGBA")).astype(np.float32)
    box = boxmask(im.shape, e["box"])
    m = box & rule_mask(src[..., :3], e["src_rule"]) & rule_mask(rgb, e["tier_rule"]) & (im[..., 3] > 0)
    if e.get("cond"):    # also where a third master matches (e.g. tier A shows skin there)
        cs = np.asarray(Image.open(C / e["cond"]).convert("RGB")).astype(np.float32)
        m &= rule_mask(cs, e["cond_rule"])
    if e.get("close", 3):
        m = ndimage.binary_opening(m, iterations=1)
        m = ndimage.binary_fill_holes(ndimage.binary_closing(m, iterations=e.get("close", 3))) & box & (im[..., 3] > 0)
    if not e.get("transfer", True):     # the other master's pixels as they are (e.g. this tier's own pretouch)
        blend(im, src[..., :3].copy(), m, 0.7)
        return f"copy_tier: {int(m.sum())} px restored from {e['src']}"
    rs = boxmask(im.shape, e["ref_box"]) & rule_mask(src[..., :3], e["ref_src_rule"]) & (src[..., 3] > 200)
    rt = boxmask(im.shape, e["ref_box"]) & rule_mask(rgb, e["ref_tier_rule"]) & (im[..., 3] > 200)
    mu_s, sd_s = src[..., :3][rs].mean(0), src[..., :3][rs].std(0) + 1
    mu_t, sd_t = rgb[rt].mean(0), rgb[rt].std(0) + 1
    new = np.clip((src[..., :3] - mu_s) / sd_s * sd_t + mu_t, 0, 255)
    grey = hsv(src[..., :3])[1] < 0.2      # metal (rivets, buckles) keeps its own colour
    new[grey] = src[..., :3][grey]
    blend(im, new, m, 1.0)
    return (f"copy_tier: {int(m.sum())} px from {e['src']} ({int(rs.sum())} / {int(rt.sum())} ref px; "
            f"mean {mu_s.round()} -> {mu_t.round()})")


def ed_fill_base(im, e):
    """Repaint a base part as the surrounding paint: the part's pixels are found on the base (base_rule in box,
    e.g. the base's black goatee) and refilled from the nearest pixels of source_rule (e.g. the skin), smoothed."""
    rgb = im[..., :3]
    base = np.asarray(Image.open(C / e["base"]).convert("RGBA")).astype(np.float32)
    box = boxmask(im.shape, e["box"])
    sp = box & rule_mask(base[..., :3], e["base_rule"]) & (base[..., 3] > 0)
    sp = ndimage.binary_fill_holes(ndimage.binary_closing(ndimage.binary_opening(sp, iterations=1), iterations=3))
    sp = ndimage.binary_dilation(sp, iterations=e.get("grow", 3)) & box & (im[..., 3] > 0)
    good = (im[..., 3] > 200) & ~sp & rule_mask(rgb, e["source_rule"])
    _, idx = ndimage.distance_transform_edt(~good, return_indices=True)
    field = rgb[idx[0], idx[1]]
    for _ in range(e.get("smooth", 40)):
        field = np.where(sp[..., None], ndimage.uniform_filter(field, size=(7, 7, 1)), rgb[idx[0], idx[1]])
    blend(im, field, sp, 1.5)
    return f"fill_base: {int(sp.sum())} px of the base part refilled"


def ed_fill_rule(im, e):
    """Refill the view's own stray pixels (rule in boxes, e.g. near-black slivers) from the nearest pixels outside
    the rule, smoothed."""
    rgb = im[..., :3]
    box = np.logical_or.reduce([boxmask(im.shape, b) for b in e["boxes"]])
    sp = ndimage.binary_dilation(box & rule_mask(rgb, e["rule"]) & (im[..., 3] > 0), iterations=e.get("grow", 2))
    sp &= box & (im[..., 3] > 0)
    good = (im[..., 3] > 200) & ~sp
    _, idx = ndimage.distance_transform_edt(~good, return_indices=True)
    field = rgb[idx[0], idx[1]]
    for _ in range(e.get("smooth", 20)):
        field = np.where(sp[..., None], ndimage.uniform_filter(field, size=(5, 5, 1)), rgb[idx[0], idx[1]])
    blend(im, field, sp, 1.0)
    return f"fill_rule: {int(sp.sum())} px refilled"


def ed_despeckle(im, e):
    """Replace isolated specks (pixels whose luminance differs from the 7x7 median by more than `diff`, in boxes,
    in clusters of at most `max_px`) with the median."""
    rgb = im[..., :3]
    med = np.stack([ndimage.median_filter(rgb[..., c], size=7) for c in range(3)], -1)
    box = np.logical_or.reduce([boxmask(im.shape, b) for b in e["boxes"]])
    sp = box & (np.abs(lum(rgb) - lum(med)) > e.get("diff", 30)) & (im[..., 3] > 200)
    lab, n = ndimage.label(sp)
    if n:
        sizes = ndimage.sum(sp, lab, index=np.arange(1, n + 1))
        sp = np.isin(lab, np.nonzero(sizes <= e.get("max_px", 12))[0] + 1)
    sp = ndimage.binary_dilation(sp, iterations=1) & box & (im[..., 3] > 200)
    im[sp, :3] = med[sp]
    return f"despeckle: {int(sp.sum())} px"


def ed_ramp_match(im, e):
    """Repaint a part with the body master's colours row by row: each head row y (rule pixels) is matched in mean
    colour (per-channel gain), to the body master's row ref_top + (y - top) / scale (ref_rule pixels in ref_box). The
    master's top row of the part is ref_top; the head's is its first alpha row. spread k < 1 softens the pattern."""
    rgb = im[..., :3]
    ref = np.asarray(Image.open(C / e["ref"]).convert("RGBA")).astype(np.float32)
    m = rule_mask(rgb, e["rule"]) & (im[..., 3] > 200)
    if "exclude_rule" in e:
        xm = rule_mask(rgb, e["exclude_rule"])
        if "exclude_rule_boxes" in e:   # the rule only where the part it means can be (the piping, not the crown)
            xm &= np.logical_or.reduce([boxmask(im.shape, b) for b in e["exclude_rule_boxes"]])
        if "exclude_rule_edge" in e:    # ... or only near the silhouette (the side views' piping runs along it)
            xm &= ndimage.distance_transform_edt(im[..., 3] > 0) <= e["exclude_rule_edge"]
        m &= ~ndimage.binary_dilation(xm, iterations=e.get("exclude_grow", 2))
    for b in e.get("exclude_boxes", []):
        m &= ~boxmask(im.shape, b)
    if "exclude_between" in e:        # inside an arch (the hood opening's piping): per row, between its outer matches
        y0, y1, lo, hi = e["exclude_between_rows"]
        pm = ndimage.binary_opening(rule_mask(rgb, e["exclude_between"]), iterations=1)
        for y in range(y0, y1):
            xs = np.nonzero(pm[y])[0]
            if len(xs) and lo <= xs[-1] - xs[0] <= hi:
                m[y, xs[0]:xs[-1] + 1] = False
    rm = rule_mask(ref[..., :3], e.get("ref_rule", e["rule"])) & (ref[..., 3] > 200) & boxmask(ref.shape, e["ref_box"])

    def rows(img, mask, sig):
        n = ndimage.gaussian_filter1d(mask.sum(1).astype(np.float64), sig)
        s1 = np.stack([ndimage.gaussian_filter1d((img[..., c] * mask).sum(1), sig) for c in range(3)], 1)
        return s1 / np.maximum(n, 1e-6)[:, None], n

    hmu, _ = rows(rgb.astype(np.float64), m, e.get("sig", 12))
    rmu, rn = rows(ref[..., :3].astype(np.float64), rm, e.get("ref_sig", 4))
    top = np.nonzero((im[..., 3] > 200).any(1))[0][0]
    rtop = np.nonzero(rm.any(1))[0][0]
    rlast = np.nonzero(rn > 20)[0][-1]
    ry = np.clip(np.round(rtop + (np.arange(im.shape[0]) - top) / e["scale"]).astype(int), rtop, rlast)
    k = e.get("spread", 1.0)
    # the master's row colour, modulated by the pixel's luminance against its row's (the pattern and folds stay as
    # light and dark; no hue flips on dark outliers), the modulation softened by k
    ratio = lum(rgb) / np.maximum(lum(hmu), 1.0)[:, None]
    if "flatten" in e:   # keep only the folds (blurred within the part): a painted pattern goes
        w = ndimage.gaussian_filter(m.astype(np.float64), e["flatten"])
        ratio = np.where(m, ndimage.gaussian_filter(ratio * m, e["flatten"]) / np.maximum(w, 1e-3), ratio)
    if "weave" in e:     # the master's own cloth grain: a flat patch's fine detail, scaled up and mirror-tiled
        x0, y0, x1, y1 = e["weave"]
        pl = lum(ref[y0:y1, x0:x1, :3].astype(np.float64))
        hp = pl / np.maximum(ndimage.gaussian_filter(pl, 2), 1.0) - 1
        hp = np.asarray(Image.fromarray(hp.astype(np.float32), "F").resize(
            (round(hp.shape[1] * e["scale"]), round(hp.shape[0] * e["scale"])), Image.BICUBIC))
        tile = np.block([[hp, hp[:, ::-1]], [hp[::-1], hp[::-1, ::-1]]])
        reps = (im.shape[0] // tile.shape[0] + 1, im.shape[1] // tile.shape[1] + 1)
        ratio = np.where(m, ratio * (1 + e.get("weave_gain", 1.0) * np.tile(tile, reps)[:im.shape[0], :im.shape[1]]),
                         ratio)
    new = rmu[ry][:, None, :] * (1 + (ratio - 1) * k)[..., None]
    blend(im, np.clip(new, 0, 255), m, 1.2)
    return f"ramp_match: {int(m.sum())} px, head rows {top}+ on master rows {rtop}-{rlast}"


EDITS = {"fill_rule": ed_fill_rule, "despeckle": ed_despeckle, "ramp_match": ed_ramp_match, "fill_base": ed_fill_base, "hue": ed_hue, "from_base": ed_from_base, "bronze": ed_bronze, "spill": ed_spill, "shift": ed_shift,
         "teeth": ed_teeth, "copy_tier": ed_copy_tier}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run(rel: str, edits: list) -> None:
    f = C / rel
    keep = f.parent / "raw/pretouch" / f.name
    keep.parent.mkdir(parents=True, exist_ok=True)
    if not keep.exists() or FRESH:     # --fresh: the master was rebuilt (e.g. a head finish re-run): keep it anew
        shutil.copy2(f, keep)
    im = np.asarray(Image.open(keep).convert("RGBA")).astype(np.float32)
    a0 = im[..., 3].copy()
    notes = [EDITS[e["op"]](im, e) for e in edits]
    im[..., 3] = a0
    im[a0 == 0, :3] = 0
    Image.fromarray(np.clip(im, 0, 255).round().astype(np.uint8)).save(f)
    log = f.parent / "touchups_applied.json"
    rec = json.loads(log.read_text()) if log.exists() else []
    rec.append({"file": f.name, "before": sha(keep), "after": sha(f), "edits": edits, "notes": notes})
    log.write_text(json.dumps(rec, indent=1))
    print(rel, "|", "; ".join(notes))


def main() -> None:
    if sys.argv[1:2] == ["--restore"]:
        f = C / sys.argv[2]
        shutil.copy2(f.parent / "raw/pretouch" / f.name, f)
        return
    plan = json.loads(PLAN.read_text())
    for rel, edits in plan.items():
        if rel.startswith("_"):
            continue
        sel = [s for s in sys.argv[1:] if s != "--fresh"]
        if sel and not any(s in rel for s in sel):
            continue
        run(rel, edits)


if __name__ == "__main__":
    main()
