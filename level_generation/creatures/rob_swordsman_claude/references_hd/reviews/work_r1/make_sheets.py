"""Reviewer 1 work sheets: base vs tier masters, outline overlays, alpha stats, Maestro upscale.

usage: python3 make_sheets.py <tier_dir> <base_dir> <maestro_set_dir> <out_dir> <tag>
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

VIEWS = ['00_three_quarter.png', '01_front.png', '02_back.png', '03_left.png', '04_right.png']


def checker(w, h, c=24):
    yy, xx = np.mgrid[0:h, 0:w]
    v = (((yy // c) + (xx // c)) % 2) * 40 + 180
    return np.stack([v, v, v], -1).astype(np.float32)


def over_checker(im):
    a = np.asarray(im.convert('RGBA')).astype(np.float32)
    bg = checker(a.shape[1], a.shape[0])
    al = a[..., 3:4] / 255.0
    return Image.fromarray((a[..., :3] * al + bg * (1 - al)).astype(np.uint8))


def main():
    tier, base, maestro, out, tag = [Path(p) for p in sys.argv[1:5]] + [sys.argv[5]]
    out.mkdir(parents=True, exist_ok=True)
    rows_base, rows_tier, rows_ov = [], [], []
    lines = []
    for v in VIEWS:
        t = Image.open(tier / v).convert('RGBA')
        b = Image.open(base / v).convert('RGBA')
        ta = np.asarray(t)[..., 3]
        ba = np.asarray(b)[..., 3]
        semi = int(((ta > 0) & (ta < 255)).sum())
        semi_lo = int(((ta > 0) & (ta < 128)).sum())
        rgb = np.asarray(t)[..., :3]
        rgb_under0 = int((rgb[ta == 0].max(axis=1) > 0).sum()) if (ta == 0).any() else 0
        ys, xs = np.nonzero(ta > 16)
        bb = (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None
        tm = ta > 127
        bm = ba > 127
        iou = (tm & bm).sum() / max(1, (tm | bm).sum())
        corners = [int(ta[0, 0]), int(ta[0, -1]), int(ta[-1, 0]), int(ta[-1, -1])]
        # light: mean luminance of opaque pixels, and whitish halo along edge
        lum = rgb[tm].mean()
        edge = tm ^ np.pad(tm, 2, mode='constant')[4:, 4:][: tm.shape[0], : tm.shape[1]]
        lines.append(f'{v}: size={t.size} iou_raw={iou:.4f} semi={semi} semi<128={semi_lo} '
                     f'rgb_under_a0={rgb_under0} bbox={bb} corners={corners} lum={lum:.1f} '
                     f'tier_only={int((tm & ~bm).sum())} base_only={int((bm & ~tm).sum())}')
        sc = 0.4
        size = (int(t.size[0] * sc), int(t.size[1] * sc))
        rows_tier.append(over_checker(t).resize(size, Image.LANCZOS))
        rows_base.append(over_checker(b).resize(size, Image.LANCZOS))
        ov = np.zeros(ta.shape + (3,), np.uint8)
        ov[tm & bm] = (200, 200, 200)
        ov[tm & ~bm] = (255, 40, 40)
        ov[bm & ~tm] = (40, 120, 255)
        rows_ov.append(Image.fromarray(ov).resize(size, Image.NEAREST))
        # full-size side-by-side per view
        pair = Image.new('RGB', (t.size[0] * 2, t.size[1]))
        pair.paste(over_checker(b), (0, 0))
        pair.paste(over_checker(t), (t.size[0], 0))
        pair.save(out / f'{tag}_pair_{v}')
    w, h = rows_tier[0].size
    sheet = Image.new('RGB', (w * 5, h * 3), (60, 60, 60))
    for i in range(5):
        sheet.paste(rows_base[i], (i * w, 0))
        sheet.paste(rows_tier[i], (i * w, h))
        sheet.paste(rows_ov[i], (i * w, 2 * h))
    sheet.save(out / f'{tag}_sheet.png')
    for f in ['standing_views.png', 'attack_front.png']:
        m = Image.open(maestro / f).convert('RGBA')
        k = 2
        over_checker(m.resize((m.size[0] * k, m.size[1] * k), Image.NEAREST)).save(out / f'{tag}_maestro_{f}')
    (out / f'{tag}_stats.txt').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
