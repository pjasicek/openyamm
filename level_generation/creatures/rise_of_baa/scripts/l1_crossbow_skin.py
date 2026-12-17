#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (coordinator, crossbowman tier A reviews): the face and neck keep the base's dark brown skin
while the arms and hands are light tan; Maestro's crossbowman is light-skinned. A grade in a face mask, per view:

- skin pixels = warm hue (r > g > b), saturation 0.18-0.8, value > 20;
- the face mask = skin pixels in the head band (the top HEAD_F of the silhouette: helmet, hood, face, neck);
- the arm reference = skin pixels in the arm band (ARM_F rows) brighter than the face's median: the light tan;
- each face pixel gets a per-channel mean and spread transfer from the face's skin statistics to the arms', blended
  in over a 2 px soft edge. Features keep their relative darkness.
Originals in raw/pre_skin/.

    l1_crossbow_skin.py [views...]
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

R = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_crossbowman_claude/references_hd")
VIEWS = sys.argv[1:] or ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]
HEAD_F = 0.21
ARM_F = (0.25, 0.48)


def skin_mask(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx, mn = rgb.max(2), rgb.min(2)
    sat = (mx - mn) / np.maximum(mx, 1)
    return (r > g) & (g > b) & (sat > 0.18) & (sat < 0.8) & (mx > 20) & (r - b > 25)


def main() -> None:
    keep = R / "raw/pre_skin"
    keep.mkdir(parents=True, exist_ok=True)
    ref_all = []
    data = {}
    for v in VIEWS:
        if not (keep / v).exists():
            shutil.copy2(R / v, keep / v)
        im = np.asarray(Image.open(keep / v).convert("RGBA")).astype(np.float32)
        a = im[..., 3] > 127
        rows = np.where(a.any(1))[0]
        y0, y1 = rows[0], rows[-1]
        h = y1 - y0
        sk = skin_mask(im[..., :3]) & a
        head = np.zeros_like(a)
        head[y0:int(y0 + HEAD_F * h)] = True
        arm = np.zeros_like(a)
        arm[int(y0 + ARM_F[0] * h):int(y0 + ARM_F[1] * h)] = True
        # the face: the largest skin component of the head band (not the quiver), holes and dark shadow gaps closed,
        # every warm-or-dark pixel in it (not the white hood or the grey helmet)
        lab, n = ndimage.label(sk & head)
        if n:
            big = 1 + int(np.argmax(ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))))
            reg = ndimage.binary_fill_holes(ndimage.binary_closing(lab == big, iterations=6))
            rgb = im[..., :3]
            face = reg & a & ((rgb[..., 0] >= rgb[..., 2] + 6) | (rgb.max(2) < 70))
        else:
            face = sk & head
        data[v] = (im, face)
        fm = np.median(im[..., :3][face].mean(1)) if face.any() else 0
        armpx = im[..., :3][sk & arm]
        ref_all.append(armpx[armpx.mean(1) > fm + 20])
    ref = np.concatenate(ref_all)
    mu_r, sd_r = ref.mean(0), ref.std(0)
    for v, (im, face) in data.items():
        src = im[..., :3][face]
        mu_s, sd_s = src.mean(0), src.std(0) + 1e-3
        new = (im[..., :3] - mu_s) / sd_s * sd_r + mu_r
        m = np.asarray(Image.fromarray(face.astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(1.0)))
        m = m.astype(np.float32)[..., None] / 255.0
        out = im.copy()
        out[..., :3] = np.clip(im[..., :3] * (1 - m) + new * m, 0, 255)
        Image.fromarray(out.round().astype(np.uint8)).save(R / v)
        print(f"{v}: face px {int(face.sum())}, mean {src.mean(0).round()} -> {mu_r.round()}")


main()
