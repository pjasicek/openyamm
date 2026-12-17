import sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
BASE = ROOT / 'mm6_gua_rebuild_claude/references_head'
HEAD = ROOT / 'rob_soldier_claude/references_hd/head'
OUT = HEAD / 'reviews/work_r3'
VIEWS = {'01_front': '00_front', '02_back': '03_back', '03_left': '02_left', '04_right': '04_right'}
TIERS = {'A': HEAD, 'B': HEAD / 'tier_b', 'C': HEAD / 'tier_c'}


def load(p):
    return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)


def bbox(m):
    ys, xs = np.nonzero(m)
    return (xs.min(), ys.min(), xs.max(), ys.max())


for tier, folder in TIERS.items():
    for view, bview in VIEWS.items():
        b = load(BASE / f'{bview}.png')
        c = load(folder / 'clean' / f'{view}.png')
        s = load(folder / f'{view}.png')
        bm = b[..., 3] > 127
        cm = c[..., 3] > 127
        iou = (bm & cm).sum() / (bm | cm).sum()
        semi = ((c[..., 3] > 5) & (c[..., 3] < 250)).sum()
        # white halo: bright pixels on the alpha edge
        edge = (c[..., 3] > 5) & (c[..., 3] < 200)
        bright = edge & (c[..., :3].mean(axis=2) > 200)
        diff_cs = np.abs(c - s).max()
        diff_alpha_cs = np.abs(c[..., 3] - s[..., 3]).max()
        bonly = (bm & ~cm).sum()
        conly = (cm & ~bm).sum()
        print(f'{tier} {view}: size={c.shape[1]}x{c.shape[0]} IoU={iou:.4f} base_only={bonly} new_only={conly} '
              f'bbox_base={bbox(bm)} bbox_new={bbox(cm)} semi={semi} bright_edge={bright.sum()} '
              f'corner_alpha={c[0,0,3]:.0f} clean_vs_sel_maxdiff={diff_cs:.0f} alpha_diff={diff_alpha_cs:.0f}')
        # overlay: grey bg composite, red = base-only, green = new-only
        rgb = c[..., :3] * (c[..., 3:] / 255.0) + 128 * (1 - c[..., 3:] / 255.0)
        rgb[bm & ~cm] = [255, 0, 0]
        rgb[cm & ~bm] = [0, 255, 0]
        Image.fromarray(rgb.clip(0, 255).astype(np.uint8)).save(OUT / f'ovl_{tier}_{view}.png')
