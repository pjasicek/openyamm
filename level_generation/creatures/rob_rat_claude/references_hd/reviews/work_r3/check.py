"""Reviewer 3: alpha/canvas checks and base-vs-master composites for the three R families."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
FAMILIES = {
    'rat': ('rob_rat_claude', 'mm6_rat_claude', 'xm1187', 'xm1189'),
    'bat': ('rob_bat_claude', 'mm6_bat_claude', 'xm1007', 'xm1009'),
    'serpentfly': ('rob_serpentfly_claude', 'mm9_dfly_claude', 'xm1028', 'xm1030'),
}
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
BG = (128, 128, 128)


def onBg(im):
    bg = Image.new('RGBA', im.size, BG + (255,))
    bg.alpha_composite(im)
    return bg.convert('RGB')


def edgeOverlay(base, new):
    """Draw the base's internal luminance edges in red over the new master (feature registration)."""
    g = np.asarray(base.convert('L').filter(ImageFilter.GaussianBlur(1.5)), dtype=np.float32)
    gx = np.abs(np.diff(g, axis=1, prepend=g[:, :1]))
    gy = np.abs(np.diff(g, axis=0, prepend=g[:1, :]))
    e = (gx + gy) > 18
    a = np.asarray(base)[:, :, 3] > 127
    e &= a
    out = np.asarray(onBg(new)).copy()
    out[e] = (255, 0, 0)
    return Image.fromarray(out)


def main():
    lines = []
    for fam, (proj, baseProj, setA, setC) in FAMILIES.items():
        work = ROOT / proj / 'references_hd' / 'reviews' / 'work_r3'
        work.mkdir(parents=True, exist_ok=True)
        for tier, sub, mset in (('A', '', setA), ('C', 'tier_c', setC)):
            folder = ROOT / proj / 'references_hd' / sub
            rows = []
            for v in VIEWS:
                b = Image.open(ROOT / baseProj / 'references_hd' / (v + '.png')).convert('RGBA')
                n0 = Image.open(folder / (v + '.png'))
                n = n0.convert('RGBA')
                na = np.asarray(n)
                ba = np.asarray(b)
                al = na[:, :, 3]
                partial = int(((al > 0) & (al < 255)).sum())
                opaque = int((al == 255).sum())
                rgbUnder0 = int((na[al == 0][:, :3] > 0).any(axis=1).sum())
                m1 = al > 127
                m2 = ba[:, :, 3] > 127
                iou = (m1 & m2).sum() / max(1, (m1 | m2).sum())
                border = int(m1[0].sum() + m1[-1].sum() + m1[:, 0].sum() + m1[:, -1].sum())
                # near-white fringe: opaque-ish pixels on the outline that are near white
                edge = m1 & ~np.asarray(Image.fromarray(m1.astype(np.uint8) * 255).filter(
                    ImageFilter.MinFilter(5))).astype(bool)
                rgb = na[:, :, :3].astype(int)
                white = edge & (rgb.min(axis=2) > 215)
                lines.append(f'{fam} {tier} {v}: size {n0.size} mode {n0.mode} iou_vs_base {iou:.4f} '
                             f'opaque {opaque} partial {partial} rgb_under_a0 {rgbUnder0} border_px {border} '
                             f'white_edge_px {int(white.sum())} of edge {int(edge.sum())}')
                half = (768, 512)
                pair = Image.new('RGB', (768 * 3, 512), BG)
                pair.paste(onBg(b).resize(half, Image.LANCZOS), (0, 0))
                pair.paste(onBg(n).resize(half, Image.LANCZOS), (768, 0))
                pair.paste(edgeOverlay(b, n).resize(half, Image.LANCZOS), (1536, 0))
                ImageDraw.Draw(pair).text((8, 8), f'{fam} {tier} {v}: base | master | base edges on master',
                                          fill=(255, 255, 0))
                pair.save(work / f'cmp_{tier}_{v}.png')
            for f in ('standing_views.png', 'attack_front.png'):
                m = Image.open(ROOT / 'rise_of_baa' / 'native' / mset / f).convert('RGBA')
                k = max(1, min(4, 2400 // m.size[0]))
                m = m.resize((m.size[0] * k, m.size[1] * k), Image.NEAREST)
                onBg(m).save(work / f'maestro_{tier}_{f}')
    out = ROOT / 'rob_rat_claude' / 'references_hd' / 'reviews' / 'work_r3' / 'checks.txt'
    out.write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    sys.exit(main())
