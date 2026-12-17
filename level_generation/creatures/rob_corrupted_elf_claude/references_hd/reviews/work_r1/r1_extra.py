#!/usr/bin/env python3
"""Reviewer 1 extra checks: duplicate paint across tiers / vs base, alpha histogram, figure margins vs base,
low-alpha haze outside the figure. Read only; prints, and writes haze maps into each project's reviews/work_r1/."""
import hashlib
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")
SETS = [("rob_corrupted_elf_claude", "mm7_m154_claude"), ("rob_druid_claude", "mm7_m218_claude"),
        ("rob_dwarf_claude", "mm7_m190_claude"), ("rob_outlaw_claude", "mm6_thf_rebuild_claude"),
        ("rob_troll_claude", "mm8_m480_claude")]
VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]


def margins(m):
    r, c = np.where(m)
    h, w = m.shape
    return [int(r.min()), int(h - 1 - r.max()), int(c.min()), int(w - 1 - c.max())]


def main():
    only = sys.argv[1:] or None
    for proj, base in SETS:
        if only and proj not in only:
            continue
        hd = C / proj / "references_hd"
        bd = C / base / "references_hd"
        work = hd / "reviews" / "work_r1"
        print("=====", proj)
        for v in VIEWS:
            ba = np.array(Image.open(bd / v).convert("RGBA"))
            bm = ba[..., 3] >= 128
            bh = hashlib.sha1(ba[..., :3][bm].tobytes()).hexdigest()[:8]
            print(f"  base {v:22s} marg {margins(bm)} alpha-mean-in {ba[...,3][bm].mean():.1f} rgbhash {bh}")
            for tier, folder in (("A", hd), ("B", hd / "tier_b"), ("C", hd / "tier_c")):
                a = np.array(Image.open(folder / v).convert("RGBA"))
                al = a[..., 3]
                m = al >= 128
                lab, n = ndimage.label(m)
                sizes = ndimage.sum(m, lab, range(1, n + 1))
                main_c = lab == (int(np.argmax(sizes)) + 1)
                h = hashlib.sha1(a[..., :3][bm & m].tobytes()).hexdigest()[:8]
                same_base = np.mean(np.abs(a[..., :3][bm & m].astype(int) - ba[..., :3][bm & m].astype(int)))
                far = ndimage.distance_transform_edt(~ndimage.binary_dilation(m, iterations=3)) > 0
                haze = (al > 0) & far
                hist = np.histogram(al[m], bins=[128, 200, 240, 250, 255, 256])[0]
                touch = [bool(main_c[0].any()), bool(main_c[-1].any()), bool(main_c[:, 0].any()),
                         bool(main_c[:, -1].any())]
                print(f"   {tier} marg {margins(main_c)} touch(t,b,l,r) {touch} comps>=128 {n} "
                      f"hazepx {int(haze.sum())} hazemax {int(al[haze].max()) if haze.any() else 0} "
                      f"ahist {hist.tolist()} meanRGBdiff-vs-base {same_base:.1f} rgbhash {h}")
                if haze.sum() > 2000:
                    img = np.zeros(al.shape + (3,), np.uint8)
                    img[m] = (90, 90, 90)
                    img[haze] = np.stack([al[haze]] * 3, -1).clip(60, 255)
                    img[haze, 1:] = 0
                    Image.fromarray(img).resize((341, 512)).save(work / f"haze_{tier}_{v}")


if __name__ == "__main__":
    main()
