"""Reviewer 3 analysis: alpha stats, raw IoU vs base, overlay sheets. Usage: r3_analyse.py <tierdir> <basedir> <maestro_set> <outdir>"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

VIEWS = ['00_three_quarter.png', '01_front.png', '02_back.png', '03_left.png', '04_right.png']
NATIVE = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native')


def outline(mask):
    m = mask
    e = m.copy()
    e[1:, :] &= m[:-1, :]
    e[:-1, :] &= m[1:, :]
    e[:, 1:] &= m[:, :-1]
    e[:, :-1] &= m[:, 1:]
    return m & ~e


def thick(edge, r=2):
    out = edge.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            out |= np.roll(np.roll(edge, dy, 0), dx, 1)
    return out


def main():
    tier = Path(sys.argv[1])
    base = Path(sys.argv[2])
    mset = sys.argv[3]
    out = Path(sys.argv[4])
    out.mkdir(parents=True, exist_ok=True)
    report = {}
    tiles = []
    for v in VIEWS:
        im = Image.open(tier / v)
        b = Image.open(base / v).convert('RGBA')
        a = np.array(im.convert('RGBA'))
        ba = np.array(b)
        alpha = a[:, :, 3]
        balpha = ba[:, :, 3]
        semi = ((alpha > 0) & (alpha < 255)).sum()
        rgb_under0 = int((a[:, :, :3][alpha == 0] > 0).any(axis=1).sum())
        m = alpha > 127
        bm = balpha > 127
        ys, xs = np.nonzero(m)
        bbox = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
        h, w = alpha.shape
        margins = {'l': bbox[0], 't': bbox[1], 'r': w - 1 - bbox[2], 'b': h - 1 - bbox[3]}
        inter = (m & bm).sum()
        union = (m | bm).sum()
        only_new = (m & ~bm).sum()
        only_base = (~m & bm).sum()
        # light/near-white fringe: pixels on the outline that are very bright
        edge = outline(m)
        bright_edge = int(((a[:, :, :3].min(axis=2) > 225) & edge).sum())
        report[v] = {
            'size': im.size, 'mode': im.mode, 'semi_alpha_px': int(semi), 'rgb_under_alpha0': rgb_under0,
            'bbox': bbox, 'margins': margins, 'raw_iou': round(inter / union, 4),
            'only_new_px': int(only_new), 'only_base_px': int(only_base),
            'bright_edge_px': bright_edge, 'edge_px': int(edge.sum()),
        }
        # overlay tile: master on grey, base outline red, new-only area tinted blue, base-only area tinted red
        bg = np.full((h, w, 3), 128, np.uint8)
        af = alpha[:, :, None] / 255.0
        comp = (a[:, :, :3] * af + bg * (1 - af)).astype(np.uint8)
        ov = comp.copy()
        ov[m & ~bm] = (ov[m & ~bm] * 0.4 + np.array([0, 80, 255]) * 0.6).astype(np.uint8)
        ov[~m & bm] = (ov[~m & bm] * 0.4 + np.array([255, 40, 40]) * 0.6).astype(np.uint8)
        ov[thick(outline(bm), 1)] = [255, 0, 0]
        bcomp = (ba[:, :, :3] * (balpha[:, :, None] / 255.0) + bg * (1 - balpha[:, :, None] / 255.0)).astype(np.uint8)
        # also black background version to expose fringes
        dark = (a[:, :, :3] * af).astype(np.uint8)
        row = [Image.fromarray(x).resize((w // 3, h // 3), Image.LANCZOS) for x in (bcomp, comp, ov, dark)]
        tiles.append(row)
    tw, th = tiles[0][0].size
    sheet = Image.new('RGB', (tw * 4, th * 5), (60, 60, 60))
    for r, row in enumerate(tiles):
        for c, t in enumerate(row):
            sheet.paste(t, (c * tw, r * th))
    sheet.save(out / 'overlay_sheet.png')
    # maestro sheet x2 upscaled on grey
    for f in ('standing_views.png', 'attack_front.png'):
        mi = Image.open(NATIVE / mset / f).convert('RGBA')
        g = Image.new('RGBA', mi.size, (128, 128, 128, 255))
        g.alpha_composite(mi)
        g = g.convert('RGB').resize((mi.size[0] * 2, mi.size[1] * 2), Image.NEAREST)
        g.save(out / f'maestro_{mset}_{f}')
    # full-res master on grey, 5 in a row at half size for identity reading
    row = Image.new('RGB', (512 * 5, 768), (128, 128, 128))
    for i, v in enumerate(VIEWS):
        im = Image.open(tier / v).convert('RGBA')
        g = Image.new('RGBA', im.size, (128, 128, 128, 255))
        g.alpha_composite(im)
        row.paste(g.convert('RGB').resize((512, 768), Image.LANCZOS), (i * 512, 0))
    row.save(out / 'masters_row.png')
    (out / 'stats.json').write_text(json.dumps(report, indent=1))
    for v, r in report.items():
        print(v, r)


if __name__ == '__main__':
    main()
