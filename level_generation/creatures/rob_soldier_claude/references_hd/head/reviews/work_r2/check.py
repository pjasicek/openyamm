import os
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = "/home/pjasicek/github/OpenYAMM/level_generation/creatures"
BASE = ROOT + "/mm6_gua_rebuild_claude/references_head"
HEAD = ROOT + "/rob_soldier_claude/references_hd/head"
OUT = HEAD + "/reviews/work_r2"

VIEWS = [("01_front", "00_front"), ("02_back", "03_back"), ("03_left", "02_left"), ("04_right", "04_right")]
TIERS = [("A", HEAD), ("B", HEAD + "/tier_b"), ("C", HEAD + "/tier_c")]


def load(path):
    return np.array(Image.open(path).convert("RGBA"))


def bbox(mask):
    ys, xs = np.nonzero(mask)
    return (xs.min(), ys.min(), xs.max(), ys.max())


def edge(mask):
    m = mask
    e = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))
    return e


for view, bview in VIEWS:
    b = load(f"{BASE}/{bview}.png")
    bm = b[..., 3] > 127
    print(f"base {bview} size {b.shape[1]}x{b.shape[0]} bbox {bbox(bm)}")
    rowimgs = []
    for tier, folder in TIERS:
        for kind in ("clean", "sel"):
            p = f"{folder}/clean/{view}.png" if kind == "clean" else f"{folder}/{view}.png"
            if not os.path.exists(p):
                print(f"  {tier} {kind} missing")
                continue
            m = load(p)
            a = m[..., 3]
            mm = a > 127
            iou = (mm & bm).sum() / (mm | bm).sum()
            semi = ((a > 8) & (a < 247)).sum()
            only_m = (mm & ~bm).sum()
            only_b = (bm & ~mm).sum()
            # whitish halo: semi-transparent pixels that are bright
            semi_mask = (a > 8) & (a < 247)
            bright_semi = (semi_mask & (m[..., :3].mean(-1) > 200)).sum()
            # stray islands far from base: master pixels > 20px outside base
            print(f"  {tier} {kind:5s} size {m.shape[1]}x{m.shape[0]} IoU {iou:.4f} bbox {bbox(mm)} "
                  f"master_only {only_m} base_only {only_b} semi {semi} bright_semi {bright_semi} "
                  f"a0 {(a == 0).sum()} a255 {(a == 255).sum()}")
            if kind == "clean":
                # overlay: master RGB on grey, base edge in red, master-only green tint, base-only magenta
                rgb = m[..., :3].astype(float)
                af = a[..., None] / 255.0
                comp = rgb * af + 128 * (1 - af)
                comp[mm & ~bm] = comp[mm & ~bm] * 0.4 + np.array([0, 255, 0]) * 0.6
                comp[bm & ~mm] = comp[bm & ~mm] * 0.4 + np.array([255, 0, 255]) * 0.6
                comp[edge(bm)] = [255, 0, 0]
                img = Image.fromarray(comp.astype(np.uint8)).resize((627, 627))
                ImageDraw.Draw(img).text((6, 6), f"{tier} {view} IoU {iou:.3f}", fill=(255, 255, 0))
                rowimgs.append(img)
                # clean vs selected difference
                sp = f"{folder}/{view}.png"
                if os.path.exists(sp):
                    s = load(sp)
                    d = np.abs(s.astype(int) - m.astype(int)).max(-1)
                    print(f"     clean-vs-sel max diff {d.max()} pixels>8: {(d > 8).sum()}")
    sheet = Image.new("RGB", (627 * len(rowimgs), 627))
    for i, im in enumerate(rowimgs):
        sheet.paste(im, (627 * i, 0))
    sheet.save(f"{OUT}/overlay_{view}.png")
