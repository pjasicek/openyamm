#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (coordinator, reviews r2/r3 of rob_executioner): 02_back drew the greaves as whole metal calf
shells; 00, 03, 04 and Maestro show front shin plates only, the bare maroon calf behind crossed by dark straps.
Paint fix by script, outline kept exactly:

- per leg and row of the greave band, the devil's own back-of-calf skin (rob_devil 02_back, the same body) is resampled
  across the Executioner's leg span and recoloured to the Executioner's maroon (per-channel mean and spread matched to
  the bare back of his knees just above the greaves);
- the strap rows (rows of the span that are mostly dark leather, with their buckles) are kept as drawn, so the straps
  now cross bare skin;
- a thin metal edge (EDGE px) is kept at each side of the leg: the front plate's rim seen from behind, as in 03/04.
The original goes to raw/pre_calf_fix/02_back.png; the alpha is untouched.

    l1_exec_calves.py
"""
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")
R = C / "rob_executioner_claude/references_hd"
DEV = C / "rob_devil_claude/references_hd/02_back.png"
# per leg: x window, the greave band rows (top rim to ankle rim), read from rise_of_baa/work_l1/b3/exec_legs.png
LEGS = [((290, 460), 1055, 1405), ((570, 740), 1055, 1405)]
RAMP = 28                  # rows over which the repaint fades in from the bare knee skin at the band top
REF_ROWS = (1020, 1070)    # bare back of the knees above the greaves: the maroon reference
EDGE = 7


def main() -> None:
    keep = R / "raw/pre_calf_fix"
    keep.mkdir(parents=True, exist_ok=True)
    if not (keep / "02_back.png").exists():
        shutil.copy2(R / "02_back.png", keep / "02_back.png")
    ex = np.asarray(Image.open(keep / "02_back.png").convert("RGBA")).astype(np.float32)
    dv = np.asarray(Image.open(DEV).convert("RGBA")).astype(np.float32)
    out = ex.copy()
    a_ex, a_dv = ex[..., 3] > 127, dv[..., 3] > 127
    mask = np.zeros(a_ex.shape, np.float32)
    straps = []
    for (x0, x1), y0, y1 in LEGS:
        # colour match: devil calf skin -> Executioner knee skin
        ref = ex[REF_ROWS[0]:REF_ROWS[1], x0:x1][a_ex[REF_ROWS[0]:REF_ROWS[1], x0:x1]][:, :3]
        mu_r, sd_r = ref.mean(0), ref.std(0) + 1e-3
        rows = []
        for y in range(y0, y1):
            ce = np.where(a_ex[y, x0:x1])[0]
            if len(ce) < 2 * EDGE + 4:
                continue
            e0, e1 = x0 + ce[0], x0 + ce[-1]
            # the devil's leg: the alpha run holding the Executioner leg's centre (not the loincloth beside it)
            row = a_dv[y]
            mid = (e0 + e1) // 2
            if not row[mid]:
                continue
            d0 = d1 = mid
            while d0 > 0 and row[d0 - 1]:
                d0 -= 1
            while d1 < len(row) - 1 and row[d1 + 1]:
                d1 += 1
            span = ex[y, e0 + EDGE:e1 - EDGE + 1, :3]
            mx, mn = span.max(1), span.min(1)
            sat = (mx - mn) / np.maximum(mx, 1)
            if ((sat < 0.42) & (mx < 120)).mean() > 0.5:   # a strap row (dark leather, buckles): keep as drawn
                straps.append(y)
                continue
            xs = np.linspace(d0, d1, e1 - e0 + 1)
            skin = np.stack([np.interp(xs, np.arange(dv.shape[1]), dv[y, :, c]) for c in range(3)], 1)
            rows.append((y, e0, e1, skin))
        src = np.concatenate([s for _, _, _, s in rows])
        mu_s, sd_s = src.mean(0), src.std(0) + 1e-3
        for y, e0, e1, skin in rows:
            skin = (skin - mu_s) / sd_s * sd_r + mu_r
            out[y, e0 + EDGE:e1 - EDGE + 1, :3] = np.clip(skin[EDGE:len(skin) - EDGE], 0, 255)
            mask[y, e0 + EDGE:e1 - EDGE + 1] = min(1.0, (y - y0 + 1) / RAMP)
    # soften the seams (strap edges, the side rims, the band ends) by 1.5 px
    soft = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)))
    soft = soft.astype(np.float32)[..., None] / 255.0
    res = ex[..., :3] * (1 - soft) + out[..., :3] * soft
    img = np.dstack([res, ex[..., 3]]).round().astype(np.uint8)
    Image.fromarray(img).save(R / "02_back.png")
    print("02_back.png: calf rows repainted", int(mask.any(1).sum()), "strap rows kept", len(straps))


main()
