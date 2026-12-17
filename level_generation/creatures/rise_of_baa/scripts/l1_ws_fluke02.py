#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (coordinator, water spirit reviews): from behind, the tail fluke is seen edge-on (the fluke is
horizontal: 03/04 show it flat), as tier A's 02 draws it (two small side lobes and a thin hanging sliver); tiers B and
C painted a wide whale fluke there. Below row Y0 tiers B and C take tier A's 02 pixels and alpha, recoloured to the
tier: a per-channel mean and spread transfer from tier A's tail scales (rows REF) to the tier's own (same rows),
blended over BAND rows. The tier's previous view goes to raw/pre_fluke/02_back.png.

    l1_ws_fluke02.py
"""
import shutil
from pathlib import Path

import numpy as np
from PIL import Image

R = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude/references_hd")
Y0S, BAND = {"tier_b": 846, "tier_c": 846}, 16
WIDEN = {"tier_c": (736, 846)}    # C: its drawn tail narrows below the old fluke keep line (y 740)
REF = (640, 720)


def load(p):
    return np.asarray(Image.open(p).convert("RGBA")).astype(np.float32)


def main() -> None:
    a = load(R / "02_back.png")
    ra = a[REF[0]:REF[1]]
    ma = ra[..., 3] > 200
    mu_a, sd_a = ra[..., :3][ma].mean(0), ra[..., :3][ma].std(0) + 1e-3
    for tier in ("tier_b", "tier_c"):
        keep = R / tier / "raw/pre_fluke"
        keep.mkdir(parents=True, exist_ok=True)
        if not (keep / "02_back.png").exists():
            shutil.copy2(R / tier / "02_back.png", keep / "02_back.png")
        t = load(keep / "02_back.png")
        rt = t[REF[0]:REF[1]]
        mt = rt[..., 3] > 200
        mu_t, sd_t = rt[..., :3][mt].mean(0), rt[..., :3][mt].std(0)
        rec = a.copy()
        rec[..., :3] = np.clip((a[..., :3] - mu_a) / sd_a * sd_t + mu_t, 0, 255)
        if tier in WIDEN:
            # the tier's own tail (narrower than the base from the old fluke keep line), each row stretched to
            # tier A's row (conformed to the base), so its own scales stay
            y0w, y1w = WIDEN[tier]
            for y in range(y0w, y1w):
                ca, cc = np.where(a[y, :, 3] > 127)[0], np.where(t[y, :, 3] > 127)[0]
                if len(ca) < 2 or len(cc) < 2:
                    continue
                xa = np.arange(ca[0], ca[-1] + 1, dtype=np.float32)
                src = cc[0] + (xa - ca[0]) * (cc[-1] - cc[0]) / max(ca[-1] - ca[0], 1)
                row = t[y].copy()
                for c in range(3):
                    row[ca[0]:ca[-1] + 1, c] = np.interp(src, np.arange(t.shape[1]), t[y, :, c])
                row[:, 3] = 0
                row[ca[0]:ca[-1] + 1, 3] = a[y, ca[0]:ca[-1] + 1, 3]
                t[y] = row
        Y0 = Y0S[tier]
        w = np.clip((np.arange(t.shape[0]) - (Y0 - BAND)) / BAND, 0, 1)[:, None, None]
        # premultiplied blend, tier above, recoloured tier A below
        pa, pt = rec[..., 3:4] / 255.0, t[..., 3:4] / 255.0
        al = pt * (1 - w) + pa * w
        rgb = (t[..., :3] * pt * (1 - w) + rec[..., :3] * pa * w) / np.maximum(al, 1e-4)
        out = np.dstack([np.where(al > 1e-4, rgb, 0), al * 255]).round().clip(0, 255).astype(np.uint8)
        out[out[..., 3] < 8] = 0
        Image.fromarray(out).save(R / tier / "02_back.png")
        print(f"{tier}/02_back.png: fluke from tier A below y {Y0}, colours {mu_a.round()} -> {mu_t.round()}")


main()
