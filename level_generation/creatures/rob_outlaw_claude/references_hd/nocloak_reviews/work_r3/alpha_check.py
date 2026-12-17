"""Reviewer 3: alpha and outline checks of the no-cloak A/B masters against the base renders."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd')
OUT = ROOT / 'nocloak_reviews' / 'work_r3'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']


def load(p):
    return np.asarray(Image.open(p).convert('RGBA')).astype(np.int32)


def main():
    for tier in ['nocloak_a', 'nocloak_b']:
        for v in VIEWS:
            m = load(ROOT / tier / f'{v}.png')
            b = load(ROOT / 'nocloak_base' / f'{v}.png')
            ba = np.asarray(Image.open(ROOT / 'nocloak_base' / f'{v}_alpha.png')).astype(np.int32)
            ma = m[..., 3]
            mm = ma > 127
            bm = b[..., 3] > 127
            bam = ba > 127
            inter = (mm & bm).sum()
            union = (mm | bm).sum()
            semi = ((ma > 0) & (ma < 255)).sum()
            # background RGB
            bg = m[ma == 0][:, :3]
            bgmean = bg.mean(axis=0) if len(bg) else None
            # white-ish opaque pixels inside silhouette
            rgb = m[..., :3]
            whiteop = (mm & (rgb.min(axis=2) > 225)).sum()
            # near-black opaque pixels (unpainted)
            blackop = (mm & (rgb.max(axis=2) < 12)).sum()
            print(f'{tier} {v}: IoU vs base rgba-alpha {inter / union:.4f}; master-only {(mm & ~bm).sum()} '
                  f'base-only {(bm & ~mm).sum()}; base_alpha.png vs base rgba diff {(bam != bm).sum()}; '
                  f'semi-alpha px {semi}; alpha values {np.unique(ma)[:6]}..; bg rgb mean {bgmean}; '
                  f'opaque near-white {whiteop}; opaque near-black {blackop}')
            # diff map image
            vis = np.zeros(m.shape[:2] + (3,), np.uint8) + 255
            vis[mm & bm] = (160, 160, 160)
            vis[mm & ~bm] = (220, 30, 30)
            vis[~mm & bm] = (30, 60, 220)
            Image.fromarray(vis).save(OUT / f'diff_{tier}_{v}.png')
            # opaque near-white map
            w = np.zeros(m.shape[:2] + (3,), np.uint8)
            w[mm] = (90, 90, 90)
            w[mm & (rgb.min(axis=2) > 225)] = (255, 0, 0)
            w[mm & (rgb.max(axis=2) < 12)] = (0, 255, 0)
            Image.fromarray(w).save(OUT / f'whiteblack_{tier}_{v}.png')


if __name__ == '__main__':
    sys.exit(main())
