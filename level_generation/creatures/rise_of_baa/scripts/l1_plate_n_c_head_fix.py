#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (plate woman N review r1, item 2): tier C head views, by hand, because Codex's edit redrew both
views at another scale and outline.

- 02_back: the strip between the helmet's gold rim and the collar (box x 395-632, y 706-746) is painted steel; the
  side views show her bare neck there. Non-gold pixels in the box are recoloured to the neck skin sampled from
  03_left's neck (x 430-640, y 630-690), keeping their own shading (luminance ratio), darker toward the rim (nape
  shadow).
- 01_front and 02_back: the white highlight on the dome (above the gold band) is softened: its hot core is blended
  with a blurred copy of the dome, then values above 185 keep half their excess. Gold pixels are left alone.

Starts from raw/pre_review/<view> (the views before the review), writes the views. Prints the changed pixel counts.
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

H = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude/references_hd/tier_c/head")


def load(p: Path) -> np.ndarray:
    return np.asarray(Image.open(p).convert("RGBA")).astype(np.float32)


def gold(a: np.ndarray) -> np.ndarray:
    return (a[..., 0] - a[..., 2]) > 45


def lum(a: np.ndarray) -> np.ndarray:
    return 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]


def soften_dome(a: np.ndarray, y1: int) -> int:
    box = np.zeros(a.shape[:2], bool)
    box[100:y1, 280:760] = True
    m = box & (a[..., 3] > 0) & ~gold(a)
    rgb = a[..., :3]
    # the hot core is clipped flat white: blend it with a blurred copy of the dome (weights normalised inside the
    # mask, so the background does not bleed in), then a gentle knee above 185
    mf = m.astype(np.float32)
    norm = ndimage.gaussian_filter(mf, 16) + 1e-6
    blur = np.stack([ndimage.gaussian_filter(rgb[..., c] * mf, 16) / norm for c in range(3)], -1)
    w = ndimage.gaussian_filter(np.clip((lum(a) - 175.0) / 60.0, 0, 1) * mf, 6)[..., None]
    new = rgb * (1 - w) + blur * w
    new = np.where(new > 185.0, 185.0 + 0.5 * (new - 185.0), new)
    changed = m & ((np.abs(new - rgb).max(-1)) > 1)
    rgb[m] = np.clip(new, 0, 255)[m]
    return int(changed.sum())


def neck_strip(a: np.ndarray, side: np.ndarray) -> int:
    s = side[630:690, 430:640]
    sm = (s[..., 3] > 200) & ~gold(s) & ((s[..., 0] - s[..., 2]) > 15)
    skin = s[..., :3][sm]
    mean = skin.mean(0)
    lmean = lum(skin[None])[0].mean()
    y0, y1, x0, x1 = 706, 746, 395, 632
    reg = a[y0:y1, x0:x1]
    m = (reg[..., 3] > 0) & ~gold(reg)
    lr = lum(reg) / max(float(lum(reg)[m].mean()), 1.0)
    ramp = np.linspace(0.55, 1.0, y1 - y0)[:, None]
    col = mean[None, None, :] * np.clip(lr, 0.5, 1.3)[..., None] * ramp[..., None]
    reg[..., :3][m] = np.clip(col, 0, 255)[m]
    print(f"neck skin mean {mean.round(1)} (luminance {lmean:.1f}), {int(sm.sum())} sample px")
    return int(m.sum())


def main() -> None:
    side = load(H / "03_left.png")
    back = load(H / "raw/pre_review/02_back.png")
    n_neck = neck_strip(back, side)
    n_back = soften_dome(back, 368)
    Image.fromarray(back.round().astype(np.uint8)).save(H / "02_back.png")
    front = load(H / "raw/pre_review/01_front.png")
    n_front = soften_dome(front, 385)
    Image.fromarray(front.round().astype(np.uint8)).save(H / "01_front.png")
    print(f"02_back: neck {n_neck} px, dome highlight {n_back} px; 01_front: dome highlight {n_front} px")


main()
