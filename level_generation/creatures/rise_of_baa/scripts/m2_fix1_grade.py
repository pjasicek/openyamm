#!/usr/bin/env python3
"""Lane M2, 2026-12-12: the colour-only touch-ups the orchestrator asked for after review round 1 (rat, bat and
serpentfly accepted with fixes). Paint edits on the conformed masters; alpha is never touched. The first run keeps
each view as raw/prefix1/<view> and every run starts from that copy, so a re-run does not grade twice.

    m2_fix1_grade.py bat_a | bat_c [--masks]

bat_a   membranes (blue in the base master) graded to a mid ash grey with a slight mauve tint, darker on the
        underside (01 front shows the underside, 02 back the upper side, 00/03/04 in between); body fur darker,
        towards brown-black (ears, teeth, claws and eyes kept).
bat_c   03/04: the red halo on the cheek fur around the eyes taken back to the fur colour; 02: the red belly tint
        taken off the rump; 03/04: body fur lifted to the front view's fur brightness.
(serpentfly A's eyes: m2_fix1_serp_eyes.py.)
--masks writes the masks to work_m2/fix1_masks/ instead of grading.
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")
VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]
job = sys.argv[1]
masks_only = "--masks" in sys.argv
JOBS = {
    "bat_a": (C / "rob_bat_claude/references_hd", C / "mm6_bat_claude/references_hd"),
    "bat_c": (C / "rob_bat_claude/references_hd/tier_c", C / "mm6_bat_claude/references_hd"),
}
mdir, bdir = JOBS[job]
mask_dir = C / "rise_of_baa/work_m2/fix1_masks"


def load(p):
    return np.asarray(Image.open(p).convert("RGBA")).astype(np.float32)


def feather(mask, sigma=1.2):
    return np.clip(ndimage.gaussian_filter(mask.astype(np.float32), sigma), 0, 1)


def lum(px):
    return px[..., 0] * 0.299 + px[..., 1] * 0.587 + px[..., 2] * 0.114


def bat_membrane(base):
    return (base[..., 2] > base[..., 0] + 25) & (base[..., 2] > base[..., 1] + 5)


def grade_bat_a(v, a, base, al):
    mem = bat_membrane(base) & al
    target = {"01_front.png": 66.0, "02_back.png": 94.0}.get(v, 82.0)
    tint = np.array([1.035, 0.97, 1.0])
    m = a[mem][:, :3]
    mean = m.mean(0)
    k = target / lum(mean[None])[0]
    graded = (a[..., :3] - mean) * k + target * tint
    out = a[..., :3].copy()
    w = feather(mem)[..., None] * al[..., None]
    out = out * (1 - w) + graded * w
    l = lum(a[..., :3])
    ears = (base[..., 0] > base[..., 1] + 45) & (lum(base[..., :3]) > 90)
    body = al & ~ndimage.binary_dilation(mem, iterations=2) & ~ndimage.binary_dilation(ears, iterations=3) \
        & (l < 140)
    wb = feather(body)[..., None] * al[..., None]
    darker = a[..., :3] * np.array([0.86, 0.82, 0.78])
    out = out * (1 - wb) + darker * wb
    return out, {"membrane": mem, "body": body}


def fur_tint(a, sel):
    c = np.median(a[sel][:, :3], 0)
    return c / lum(c[None])[0]


def grade_bat_c(v, a, base, al, front_fur_lum):
    mem = bat_membrane(base) & al
    body = al & ~ndimage.binary_dilation(mem, iterations=2)
    px = a[..., :3]
    l = lum(px)
    red = px[..., 0] - px[..., 1]
    fur = body & (red < 30) & (l > 30) & (l < 140)
    tint = fur_tint(a, fur)
    out = px.copy()
    masks = {}
    if v in ("03_left.png", "04_right.png"):
        # the eye itself: the bright saturated red-orange ball only (the glow around it is darker or pinker)
        core = body & (px[..., 0] > 200) & (px[..., 1] < 100) & (px[..., 2] < 70)
        lab, n = ndimage.label(core)
        if n:
            sizes = ndimage.sum(core, lab, range(1, n + 1))
            core = lab == (1 + int(np.argmax(sizes)))
        core = ndimage.binary_fill_holes(ndimage.binary_closing(core, iterations=2))
        near = ndimage.binary_dilation(core, iterations=40) & ~ndimage.binary_dilation(core, iterations=1)
        ys, xs = np.where(core)
        ear = (px[..., 1] > 95) & (px[..., 0] > 150) & (np.arange(a.shape[0])[:, None] < ys.min() - 6)
        # the fur itself is a warm grey (r - g about 20): only redder pixels are the halo
        fur_red = float(np.median(red[fur]))
        halo = near & body & ~ear & (red > fur_red + 8)
        w = np.clip((red - fur_red - 8) / 20.0, 0, 1) * feather(halo, 1.5)
        fur_l = lum(np.median(a[fur][:, :3], 0)[None])[0]
        knee = fur_l * 1.3
        tl = np.where(l > knee, knee + (l - knee) * 0.4, l)
        target = tl[..., None] * tint
        out = out * (1 - w[..., None]) + target * w[..., None]
        masks["eye_core"] = core
        masks["halo"] = halo
        # lift the side-view fur to the front view's fur brightness
        cur = lum(np.median(a[fur][:, :3], 0)[None])[0]
        gain = min(1.3, max(1.0, front_fur_lum / cur))
        wf = feather(fur & ~ndimage.binary_dilation(core, iterations=4), 1.5)[..., None]
        out = out * (1 - wf) + out * gain * wf
        masks["fur"] = fur
        print(f"  {v}: fur lum {cur:.1f} -> x{gain:.3f} (front {front_fur_lum:.1f})")
    if v == "02_back.png":
        ys, xs = np.where(body)
        cy = np.percentile(ys, 55)
        rump = body & (np.arange(a.shape[0])[:, None] > cy) & (red > 18) & (l < 150)
        w = np.clip((red - 18) / 25.0, 0, 1) * feather(rump, 2.0)
        target = l[..., None] * tint
        out = out * (1 - w[..., None]) + target * w[..., None]
        masks["rump"] = rump
    return out, masks


front_fur = None
if job == "bat_c":
    a0 = load(mdir / "raw/prefix1/01_front.png") if (mdir / "raw/prefix1/01_front.png").exists() \
        else load(mdir / "01_front.png")
    b0 = load(bdir / "01_front.png")
    body0 = (a0[..., 3] >= 128) & ~ndimage.binary_dilation(bat_membrane(b0), iterations=2)
    l0 = lum(a0[..., :3])
    fur0 = body0 & (a0[..., 0] - a0[..., 1] < 30) & (l0 > 30) & (l0 < 140)
    front_fur = lum(np.median(a0[fur0][:, :3], 0)[None])[0]

views = {"bat_c": ["02_back.png", "03_left.png", "04_right.png"]}.get(job, VIEWS)
for v in views:
    keep = mdir / "raw/prefix1" / v
    src = keep if keep.exists() else mdir / v
    a = load(src)
    base = load(bdir / v)
    al = a[..., 3] >= 1
    if job == "bat_a":
        out, masks = grade_bat_a(v, a, base, al)
    else:
        out, masks = grade_bat_c(v, a, base, al, front_fur)
    if masks_only:
        mask_dir.mkdir(parents=True, exist_ok=True)
        for k, m in masks.items():
            Image.fromarray((m * 255).astype(np.uint8)).save(mask_dir / f"{job}_{k}_{v}")
        print(v, {k: int(m.sum()) for k, m in masks.items()})
        continue
    if not keep.exists():
        keep.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(mdir / v, keep)
    res = a.copy()
    res[..., :3] = np.clip(out, 0, 255)
    res[..., 3] = a[..., 3]
    res[res[..., 3] == 0, :3] = 0
    tmp = mdir / (v + ".tmp.png")
    Image.fromarray(res.round().astype(np.uint8), "RGBA").save(tmp)
    tmp.replace(mdir / v)
    print(v, "graded", {k: int(m.sum()) for k, m in masks.items()})
