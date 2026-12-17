#!/usr/bin/env python3
"""Lane L1, 2026-12-10, devil round 2 notes: alpha below 8 -> 0 (and its RGB zeroed) in the given PNGs; with
--whip, also grade the whip prop masters toward Maestro's orange-yellow whip.

Grade: Maestro's whip pixels are the orange-yellow pixels of rise_of_baa/native/xm1023/attack_front.png (hue 18-55
degrees, saturation > 0.45, value > 0.35: the red skin is hue < 15 and the loincloth is dark). Per RGB channel, the
prop's opaque pixels get a mean/std transfer to those pixels' statistics, blended at 0.7 with the original (a grade,
not a repaint: the braid and the dark cracks stay). Sources are kept in prop_whip/raw/pregrade/.

    l1_devil_whip_grade.py <png> ... [--whip]
"""
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image

NATIVE = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native/xm1023/attack_front.png")
BLEND = 0.7


def maestro_stats():
    a = np.array(Image.open(NATIVE).convert("RGBA")).astype(np.float32)
    rgb = a[..., :3] / 255
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    hue = np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) % 360
    sel = (a[..., 3] > 128) & (hue >= 18) & (hue <= 55) & (sat > 0.45) & (mx > 0.35)
    px = a[..., :3][sel]
    return px.mean(axis=0), px.std(axis=0), int(sel.sum())


def main() -> int:
    args = sys.argv[1:]
    whip = "--whip" in args
    paths = [Path(p) for p in args if p != "--whip"]
    stats = maestro_stats() if whip else None
    if stats:
        print(f"Maestro whip pixels {stats[2]}: mean {stats[0].round(1)} std {stats[1].round(1)}")
    for p in paths:
        src = p
        if whip:
            pre = p.parent / "raw/pregrade" / p.name
            pre.parent.mkdir(parents=True, exist_ok=True)
            if not pre.exists():
                Image.open(p).save(pre)
            src = pre
        a = np.array(Image.open(src).convert("RGBA")).astype(np.float32)
        al = a[..., 3]
        al[al < 8] = 0
        if whip:
            op = al >= 128
            rgb = a[..., :3]
            mean, std = rgb[op].mean(axis=0), rgb[op].std(axis=0)
            graded = (rgb - mean) / np.maximum(std, 1) * stats[1] + stats[0]
            rgb[:] = np.clip(rgb * (1 - BLEND) + graded * BLEND, 0, 255)
            print(f"{p.name}: mean {mean.round(1)} -> {rgb[op].mean(axis=0).round(1)}")
        a[al == 0, :3] = 0
        a[..., 3] = al
        tmp = p.with_suffix(".tmp.png")
        Image.fromarray(a.astype(np.uint8), "RGBA").save(tmp)
        os.replace(tmp, p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
