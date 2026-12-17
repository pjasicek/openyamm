#!/usr/bin/env python3
"""Lane L1, 2026-12-10: winged priests tiers B and C, 02_back, review round 3 (last fix pass; edits only, no new
generations). The base Cleric's 02 decides where every part is (colour classes of the base master); each part is
repainted from the tier's own texture, shaded by the base's folds:

- sleeves and the base's gold cuffs: the tier's starred sleeve, tiled from a patch inside the 03 sleeve (B white stars
  on black, C gold stars on indigo), so the sleeves run unbroken to the wrist (no flap, no false hem);
- fists: the base's fists, colour-matched to the tier's 03 fist;
- cape (the base's grey cloth below the mantle rim): the tier's plain cape colour (median of a flat patch of the
  tier's 02 cape centre (no banner strips, no flap edges, no stitched hem);
- mantle (the base's grey cloth between the collar line and the rim) and the rim: B black like the cape; C GOLD, tiled
  from a patch of C 03's mantle, so the gold reaches the mantle edge (as 03/04 show it);
- head, collar above the collar line, legs and feet: the tier's 02 as it is.

Shading: every patch is flattened (divided by its own blurred luminance), then multiplied by the base's luminance over
the class mean (clipped 0.45-1.6), so the base mesh's folds carry over. The tier's 02 before this is kept in
raw/pre_r4/02_back.png; re-runs start from it.

    l1_winged_r4_02.py <b|c>
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")
W = C / "rob_winged_priest_claude/references_hd"
COLLAR_Y = 335
# patches (x0, y0, x1, y1) inside the tier's own views
SLEEVE = {"b": ("03_left.png", (470, 420, 502, 680)), "c": ("03_left.png", (485, 430, 525, 590))}
CAPE = {"b": ("02_back.png", (430, 480, 600, 680)), "c": ("02_back.png", (430, 520, 600, 700))}
GOLD = ("03_left.png", (475, 355, 545, 382))
FIST03 = (400, 720, 470, 800)   # the near fist in 03 (tier and base)


def hsv(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx, mn = rgb.max(-1), rgb.min(-1)
    d = mx - mn
    h = np.zeros_like(mx)
    m = d > 1e-6
    rr = m & (mx == r)
    gg = m & (mx == g) & ~rr
    bb = m & ~rr & ~gg
    h[rr] = ((g - b)[rr] / d[rr]) % 6
    h[gg] = (b - r)[gg] / d[gg] + 2
    h[bb] = (r - g)[bb] / d[bb] + 4
    return h * 60, np.where(mx > 0, d / np.maximum(mx, 1e-6), 0), mx


def lum(rgb):
    return rgb @ np.array([0.299, 0.587, 0.114])


def flat_patch(img, box, sigma=12):
    x0, y0, x1, y1 = box
    p = img[y0:y1, x0:x1, :3].astype(np.float64) / 255
    L = lum(p)
    blur = ndimage.gaussian_filter(L, sigma, mode="reflect")
    return p * (L.mean() / np.maximum(blur, 1e-3))[..., None]


def tile(patch, mask, origin_x=None):
    """Tile the patch over the mask; per row the tiling starts at the mask's left edge in that row (origin_x)."""
    h, w = mask.shape
    ph, pw = patch.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w]
    ox = origin_x if origin_x is not None else np.zeros(h)
    ty = ys % (2 * ph)
    ty = np.where(ty >= ph, 2 * ph - 1 - ty, ty)  # mirrored tiling: no seams
    tx = (xs - ox[:, None].astype(int)) % (2 * pw)
    tx = np.where(tx >= pw, 2 * pw - 1 - tx, tx)
    return patch[ty, tx]


def shade(base_rgb, mask, lo=0.45, hi=1.6):
    L = lum(base_rgb)
    m = L[mask].mean() if mask.any() else 1.0
    return np.clip(L / m, lo, hi)


def main() -> int:
    t = sys.argv[1]
    vname = sys.argv[2] if len(sys.argv) > 2 else "02_back.png"
    box = [int(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
    skin_from = 700 if vname == "02_back.png" else 685
    base_path = C / "mm6_cle_claude/references_hd" / vname
    tier = W / f"tier_{t}"
    view = tier / vname
    keep = tier / "raw/pre_r4" / vname
    if not keep.exists():
        keep.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(view, keep)
    cur = np.array(Image.open(keep).convert("RGBA")).astype(np.float64)
    base = np.array(Image.open(base_path).convert("RGBA")).astype(np.float64)
    b_rgb = base[..., :3] / 255
    alpha = base[..., 3] >= 128
    H, S, V = hsv(b_rgb)
    h, w = alpha.shape
    rows = np.arange(h)[:, None] * np.ones((1, w), int)
    blue = alpha & (H > 195) & (H < 245) & (S > 0.3)
    sleeve = blue & (V > 0.38) & (rows > 380) & (rows < 770)
    rim = blue & (V <= 0.38) & (rows > 360) & (rows < 480)
    cuff = alpha & (H > 28) & (H < 62) & (S > 0.4) & (V > 0.3) & (rows > 640) & (rows < 780)
    skin = alpha & (H > 3) & (H < 38) & (S > 0.15) & (S < 0.75) & (V > 0.25) & (rows > skin_from) & (rows < 860) & ~cuff
    grey = alpha & (S < 0.16) & (V > 0.35)
    # the rim row per column (mean rim row), for the mantle / cape split
    rim_y = np.full(w, -1.0)
    for x in range(w):
        ys = np.nonzero(rim[:, x])[0]
        if len(ys):
            rim_y[x] = ys.mean()
    xs_r = np.nonzero(rim_y >= 0)[0]
    rim_y = np.interp(np.arange(w), xs_r, rim_y[xs_r]) if len(xs_r) else rim_y
    rim_cols = np.zeros(w, bool)
    if len(xs_r):
        rim_cols[xs_r.min():xs_r.max() + 1] = True
    above_rim = rows < rim_y[None, :]
    mantle = grey & above_rim & (rows > COLLAR_Y) & rim_cols[None, :]
    cape = grey & ~mantle & (rows > COLLAR_Y) & ~(above_rim & rim_cols[None, :])
    # clean the class masks (close small gaps, the sleeve includes the cuff)
    sleeve_all = ndimage.binary_closing(sleeve | cuff, iterations=2) & alpha
    skin = ndimage.binary_opening(skin, iterations=1)
    skin = ndimage.binary_closing(skin, iterations=2) & alpha & (rows > skin_from)
    sleeve_all &= ~skin
    rim = ndimage.binary_dilation(rim, iterations=1) & alpha & ~sleeve_all & ~skin & (rows > 360) & (rows < 480)
    mantle &= ~rim
    cape = ndimage.binary_closing(cape, iterations=4) & alpha & (rows > COLLAR_Y)
    cape |= alpha & ~above_rim & rim_cols[None, :] & (rows > COLLAR_Y) & (rows < 700)  # the shadow under the rim
    cape &= ~rim & ~sleeve_all & ~skin & ~mantle

    out = cur[..., :3] / 255
    weights = {}

    # sleeves
    simg = np.array(Image.open(tier / SLEEVE[t][0]).convert("RGBA"))
    sp = flat_patch(simg, SLEEVE[t][1], sigma=20)
    lab, n = ndimage.label(sleeve_all)
    sleeve_rgb = np.zeros_like(out)
    for k in range(1, n + 1):
        m = lab == k
        if m.sum() < 500:
            continue
        left = np.array([np.nonzero(m[y])[0].min() if m[y].any() else 0 for y in range(h)])
        sleeve_rgb[m] = (tile(sp, m, left) * shade(b_rgb, m, 0.5, 1.5)[..., None])[m]
    weights["sleeve"] = (sleeve_all, sleeve_rgb)

    # fists: base colour matched to the tier's 03 fist
    t03 = np.array(Image.open(tier / "03_left.png").convert("RGBA")).astype(np.float64)[..., :3] / 255
    b03 = np.array(Image.open(C / "mm6_cle_claude/references_hd/03_left.png").convert("RGBA")).astype(np.float64)
    b03 = b03[..., :3] / 255
    x0, y0, x1, y1 = FIST03

    def skin_mean(rgb):
        hh, ss, vv = hsv(rgb[y0:y1, x0:x1])
        m = (hh > 3) & (hh < 38) & (ss > 0.15) & (ss < 0.75) & (vv > 0.3)
        return rgb[y0:y1, x0:x1][m].mean(0)
    gain = skin_mean(t03) / np.maximum(skin_mean(b03), 1e-3)
    weights["fist"] = (skin, np.clip(b_rgb * gain[None, None, :], 0, 1))

    # cape
    cimg = np.array(Image.open(tier / "raw/pre_r4" / CAPE[t][0]).convert("RGBA"))
    cp = flat_patch(cimg, CAPE[t][1], sigma=25)
    cloth = np.median(cp.reshape(-1, 3), axis=0)  # plain cloth: the tier colour on the base folds and weave
    cape_rgb = cloth[None, None, :] * shade(b_rgb, cape)[..., None]
    weights["cape"] = (cape, cape_rgb)

    # mantle and rim
    if t == "b":
        mantle_rgb = cloth[None, None, :] * shade(b_rgb, mantle)[..., None]
        rim_rgb = cloth[None, None, :] * 0.6 * np.ones((h, w, 1))
    else:
        gimg = np.array(Image.open(tier / GOLD[0]).convert("RGBA"))
        gp = flat_patch(gimg, GOLD[1], sigma=15)
        gold = np.median(gp.reshape(-1, 3), axis=0)
        gl = lum(gp)  # embossed grain only (high-pass at 3 px): the patch's larger shapes would repeat
        grain = np.clip(gl / np.maximum(ndimage.gaussian_filter(gl, 3, mode="reflect"), 1e-3), 0.4, 1.8) ** 0.9
        g = tile(grain[..., None], mantle)[..., 0]
        mantle_rgb = gold[None, None, :] * (shade(b_rgb, mantle, 0.55, 1.4) * g)[..., None]
        rim_rgb = gold[None, None, :] * (0.6 * g)[..., None]
    if vname == "02_back.png":
        weights["mantle"] = (mantle, mantle_rgb)
        weights["rim"] = (rim, rim_rgb)

    report = {}
    boxm = np.ones((h, w), bool)
    if box:
        boxm = np.zeros((h, w), bool)
        boxm[box[1]:box[3], box[0]:box[2]] = True
    weights = {k: (m & boxm, rgb) for k, (m, rgb) in weights.items()}
    for name, (m, rgb) in weights.items():
        soft = ndimage.gaussian_filter(m.astype(np.float64), 0.8)
        soft = np.where(m, np.maximum(soft, 0.5), soft) * alpha
        out = out * (1 - soft[..., None]) + np.clip(rgb, 0, 1) * soft[..., None]
        report[name] = int(m.sum())
    res = cur.copy()
    res[..., :3] = np.where(alpha[..., None], out * 255, cur[..., :3])
    Image.fromarray(res.clip(0, 255).astype(np.uint8), "RGBA").save(view)
    dbg = np.zeros((h, w, 3), np.uint8)
    for (name, (m, _)), col in zip(weights.items(), [(255, 0, 0), (255, 200, 150), (0, 0, 255), (255, 255, 0),
                                                     (0, 255, 0)]):
        dbg[m] = col
    Image.fromarray(dbg).save(tier / f"raw/pre_r4/classes_{vname[:2]}.png")
    rec = {"view": str(view), "source": str(keep), "base": str(base_path), "box": box, "classes_px": report, "fist_gain":
           [round(float(g), 3) for g in gain], "patches": {"sleeve": SLEEVE[t], "cape": CAPE[t],
                                                           "gold": GOLD if t == "c" else None}}
    (tier / f"r4_{Path(vname).stem}.json").write_text(json.dumps(rec, indent=1) + "\n")
    print(t, report, "fist gain", rec["fist_gain"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
