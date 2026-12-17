"""Lane L1, 2026-12-11 (item 22, Corrupted Elf tier A head): make Codex's five head views one object.

The views are orthographic from cameras at one height, so the top of the head is the same row in every view, the back
outline is the front outline mirrored, and the right side is the left side mirrored (the base views obey this
exactly). Codex's returns did not (hair tops at rows 161, 128, 73, 97, 149; front and back off by up to 52 px).

From each selected raw return (raw/run1_<view>_1.png):
  1. alpha: (a - 15) * 255 / (250 - 15), clipped: Codex's haze (alpha 1-15) goes, the interior (alpha ~253) becomes
     solid; pieces with no pixel at alpha >= 128 are removed; RGB 0 under alpha 0;
  2. crown: the rows from the view's top down to ANCHOR (above the braids, the ears and the face) are stretched or
     squeezed vertically so the top lands on TOP (the front view's), premultiplied linear resampling;
  3. writes the view, then the conform targets in raw/targets/: the mean of 01 and mirrored 02 (and mirrored back),
     the mean of 03 and mirrored 04 (and mirrored back), blurred 1.5 px and cut at 0.5; 00 keeps its own outline.
conform_to_base.py --masters <head> --base <head>/raw/targets then moves each outline onto its target.

    l1_elf_a_consistency.py <head dir> [--top 128] [--anchor 320] [--axis 673.5]

--axis: the head's axis in the front view (l1_axis.py on the base front, rows 450-650: 673.5); the front/back target
is then also symmetric about it above the collar.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

M = Path(sys.argv[1])
opt = dict(zip(sys.argv[2::2], sys.argv[3::2]))
TOP = int(opt.get("--top", 128))
ANCHOR = int(opt.get("--anchor", 320))
AXIS = float(opt.get("--axis", 0.0))
SYM_ROWS = 900
SYM_BLEND = 80.0
# --hshift view:dx:y_full:y_zero (e.g. 02_back:-40:900:980: Codex drew the back's head 40 px off the axis, the
# collar in place)
SHIFTS = {}
if "--hshift" in opt:
    for item in opt["--hshift"].split(","):
        name, dx, y_full, y_zero = item.split(":")
        SHIFTS[name] = (float(dx), int(y_full), int(y_zero))
VIEWS = ["00_three_quarter", "01_front", "02_back", "03_left", "04_right"]


def clean_alpha(im: np.ndarray) -> np.ndarray:
    a = im[..., 3].astype(np.float32)
    a = np.clip((a - 15.0) * 255.0 / (250.0 - 15.0), 0, 255)
    labels, count = ndimage.label(a > 0)
    if count:
        strong = ndimage.maximum(a, labels, range(1, count + 1))
        keep = np.zeros(count + 1, bool)
        keep[1:] = np.asarray(strong) >= 128
        a[~keep[labels]] = 0
    out = im.copy()
    out[..., 3] = np.round(a).astype(np.uint8)
    out[out[..., 3] == 0] = 0
    return out


def crown(im: np.ndarray) -> tuple:
    a = im[..., 3]
    top = int(np.where((a >= 128).any(axis=1))[0][0])
    H, W = a.shape
    pm = im.astype(np.float32)
    pm[..., :3] *= pm[..., 3:4] / 255.0
    ys = np.arange(H, dtype=np.float32)
    src = ys.copy()
    band = ys <= ANCHOR
    src[band] = top + (ys[band] - TOP) * (ANCHOR - top) / (ANCHOR - TOP)
    src[ys < TOP] = -10.0
    yy = np.repeat(src[:, None], W, axis=1)
    xx = np.repeat(np.arange(W, dtype=np.float32)[None, :], H, axis=0)
    out = np.stack([ndimage.map_coordinates(pm[..., c], [yy, xx], order=1, mode="constant", cval=0.0)
                    for c in range(4)], axis=-1)
    alpha = out[..., 3:4]
    rgb = np.where(alpha > 0, out[..., :3] * 255.0 / np.maximum(alpha, 1e-3), 0)
    res = np.concatenate([np.clip(rgb, 0, 255), np.clip(alpha, 0, 255)], axis=-1)
    res = np.round(res).astype(np.uint8)
    res[res[..., 3] == 0] = 0
    return res, top


def hshift(im: np.ndarray, dx: float, y_full: int, y_zero: int) -> np.ndarray:
    """Move the rows above y_full sideways by dx (the head and hair Codex drew off the head's axis), fading the move
    to 0 at y_zero (the collar below stays where the base has it); premultiplied linear resampling."""
    H, W = im.shape[:2]
    pm = im.astype(np.float32)
    pm[..., :3] *= pm[..., 3:4] / 255.0
    rows = np.arange(H, dtype=np.float32)
    shift = dx * np.clip((y_zero - rows) / (y_zero - y_full), 0, 1)
    yy = np.repeat(rows[:, None], W, axis=1)
    xx = np.arange(W, dtype=np.float32)[None, :] - shift[:, None]
    out = np.stack([ndimage.map_coordinates(pm[..., c], [yy, xx], order=1, mode="constant", cval=0.0)
                    for c in range(4)], axis=-1)
    alpha = out[..., 3:4]
    rgb = np.where(alpha > 0, out[..., :3] * 255.0 / np.maximum(alpha, 1e-3), 0)
    res = np.round(np.concatenate([np.clip(rgb, 0, 255), np.clip(alpha, 0, 255)], axis=-1)).astype(np.uint8)
    res[res[..., 3] == 0] = 0
    return res


def target(a1: np.ndarray, a2_mirrored: np.ndarray, axis: float = 0.0) -> np.ndarray:
    """Mean outline of a view and its mirrored partner; with an axis (front view x), also made symmetric about it
    above the collar (rows < SYM_ROWS, blended over SYM_BLEND rows): the centre-parted hair is centred on the head,
    as the base's head is (Codex drew it 9 and 40 px off)."""
    mean = (a1.astype(np.float32) + a2_mirrored.astype(np.float32)) / 510.0
    if axis:
        W = mean.shape[1]
        src = np.round(2 * axis - np.arange(W)).astype(int)
        ok = (src >= 0) & (src < W)
        refl = np.zeros_like(mean)
        refl[:, ok] = mean[:, src[ok]]
        rows = np.arange(mean.shape[0], dtype=np.float32)[:, None]
        w = np.clip((SYM_ROWS + SYM_BLEND / 2 - rows) / SYM_BLEND, 0, 1)
        mean = mean * (1 - w) + (mean + refl) / 2 * w
    return ndimage.gaussian_filter(mean, 1.5) >= 0.5


done = {}
for v in VIEWS:
    raw = np.asarray(Image.open(M / "raw" / f"run1_{v}_1.png").convert("RGBA"))
    im, top = crown(clean_alpha(raw))
    if v in SHIFTS:
        im = hshift(im, *SHIFTS[v])
        print(f"{v}: head and hair moved {SHIFTS[v][0]:+.0f} px above row {SHIFTS[v][1]}, fading to 0 at row "
              f"{SHIFTS[v][2]}")
    Image.fromarray(im).save(M / f"{v}.png")
    done[v] = im
    print(f"{v}: top {top} -> {TOP} (rows {top}-{ANCHOR} -> {TOP}-{ANCHOR}), opaque {int((im[..., 3] >= 128).sum())}")

T = M / "raw" / "targets"
T.mkdir(parents=True, exist_ok=True)
alpha = {v: done[v][..., 3] for v in VIEWS}
fb = target(alpha["01_front"], alpha["02_back"][:, ::-1], AXIS)
lr = target(alpha["03_left"], alpha["04_right"][:, ::-1])
masks = {"00_three_quarter": alpha["00_three_quarter"] >= 128, "01_front": fb, "02_back": fb[:, ::-1],
         "03_left": lr, "04_right": lr[:, ::-1]}
for v, m in masks.items():
    t = np.zeros(m.shape + (4,), np.uint8)
    t[..., 3] = np.where(m, 255, 0)
    Image.fromarray(t).save(T / f"{v}.png")
    own = alpha[v] >= 128
    print(f"target {v}: {int(m.sum())} px, own IoU {(own & m).sum() / max(1, (own | m).sum()):.3f}")
