"""Reviewer 3: alpha/outline stats and comparison sheets for the three R families."""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures'
NATIVE = ROOT + '/rise_of_baa/native'
FAMILIES = {
    'titan': ('rob_titan_claude', 'mm7_m414_claude', ['xm1211', 'xm1212', 'xm1213'], True),
    'monk': ('rob_monk_claude', 'mm6_mnk1_codex', ['xm1106', 'xm1107', 'xm1108'], False),
    'ghoul': ('rob_ghoul_claude', 'mm7_m470_claude', ['xm1256', 'xm1257', 'xm1258'], True),
}
BODY_VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
HEAD_VIEWS = ['01_front', '02_back', '03_left', '04_right']
TIERS = [('A', ''), ('B', 'tier_b/'), ('C', 'tier_c/')]


def load(path):
    return np.array(Image.open(path).convert('RGBA'))


def stats(img, base):
    a = img[..., 3]
    b = base[..., 3] if base is not None else None
    out = {}
    out['size'] = f'{img.shape[1]}x{img.shape[0]}'
    out['a0'] = float((a == 0).mean())
    out['partial'] = float(((a > 0) & (a < 255)).mean())
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    out['border_opaque'] = int((border > 0).sum())
    rgb0 = img[..., :3][a == 0]
    out['rgb_under_a0_max'] = int(rgb0.max()) if rgb0.size else 0
    edge = img[..., :3][(a > 0) & (a < 200)]
    out['edge_mean_rgb'] = [int(v) for v in edge.mean(axis=0)] if edge.size else None
    ys, xs = np.nonzero(a > 127)
    out['bbox'] = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
    if b is not None and b.shape == a.shape:
        m1 = a > 127
        m2 = b > 127
        inter = (m1 & m2).sum()
        uni = (m1 | m2).sum()
        out['iou'] = float(inter / uni)
        out['only_new'] = int((m1 & ~m2).sum())
        out['only_base'] = int((~m1 & m2).sum())
    return out


def diff_overlay(img, base):
    a = img[..., 3] > 127
    b = base[..., 3] > 127
    h, w = a.shape
    out = np.zeros((h, w, 3), np.uint8) + 40
    out[a & b] = (150, 150, 150)
    out[a & ~b] = (255, 40, 40)
    out[~a & b] = (40, 120, 255)
    return Image.fromarray(out)


def on_bg(img, col=(255, 0, 255)):
    im = Image.fromarray(img)
    bg = Image.new('RGBA', im.size, col + (255,))
    bg.alpha_composite(im)
    return bg.convert('RGB')


def sheet(images, labels, cell_w):
    cells = []
    for im in images:
        r = cell_w / im.width
        cells.append(im.resize((cell_w, int(im.height * r)), Image.LANCZOS))
    hmax = max(c.height for c in cells)
    s = Image.new('RGB', (cell_w * len(cells), hmax + 20), (30, 30, 30))
    d = ImageDraw.Draw(s)
    for i, (c, l) in enumerate(zip(cells, labels)):
        s.paste(c, (i * cell_w, 20))
        d.text((i * cell_w + 4, 4), l, fill=(255, 255, 0))
    return s


def main():
    lines = []
    for fam, (proj, base, sets, has_head) in FAMILIES.items():
        work = f'{ROOT}/{proj}/references_hd/reviews/work_r3'
        os.makedirs(work, exist_ok=True)
        for tier, xm in zip('ABC', sets):
            sv = Image.open(f'{NATIVE}/{xm}/standing_views.png').convert('RGBA')
            sv = sv.resize((sv.width * 2, sv.height * 2), Image.NEAREST)
            bg = Image.new('RGBA', sv.size, (90, 90, 90, 255))
            bg.alpha_composite(sv)
            bg.convert('RGB').save(f'{work}/maestro_{tier}_{xm}_standing_x2.png')
            af = Image.open(f'{NATIVE}/{xm}/attack_front.png').convert('RGBA')
            af = af.resize((af.width * 2, af.height * 2), Image.NEAREST)
            bg = Image.new('RGBA', af.size, (90, 90, 90, 255))
            bg.alpha_composite(af)
            bg.convert('RGB').save(f'{work}/maestro_{tier}_{xm}_attack_x2.png')
        for v in BODY_VIEWS:
            bimg = load(f'{ROOT}/{base}/references_hd/{v}.png')
            ims = [on_bg(bimg, (128, 128, 128))]
            labels = ['base']
            diffs = []
            for tier, sub in TIERS:
                p = f'{ROOT}/{proj}/references_hd/{sub}{v}.png'
                if not os.path.exists(p):
                    continue
                img = load(p)
                st = stats(img, bimg)
                lines.append(f'{fam} body {tier} {v}: {st}')
                ims.append(on_bg(img, (128, 128, 128)))
                labels.append(tier)
                diffs.append(diff_overlay(img, bimg))
                on_bg(img, (255, 0, 255)).save(f'{work}/magenta_{tier}_{v}.png')
            sheet(ims, labels, 400).save(f'{work}/cmp_{v}.png')
            sheet(diffs, [l for l in labels[1:]], 400).save(f'{work}/diff_{v}.png')
        if has_head:
            for v in HEAD_VIEWS:
                bimg = load(f'{ROOT}/rise_of_baa/work_l1/head_bases/{base}/{v}.png')
                ims = [on_bg(bimg, (128, 128, 128))]
                labels = ['base']
                diffs = []
                for tier, sub in TIERS:
                    p = f'{ROOT}/{proj}/references_hd/head/{sub}{v}.png'
                    if not os.path.exists(p):
                        continue
                    img = load(p)
                    st = stats(img, bimg)
                    lines.append(f'{fam} head {tier} {v}: {st}')
                    ims.append(on_bg(img, (128, 128, 128)))
                    labels.append(tier)
                    diffs.append(diff_overlay(img, bimg))
                sheet(ims, labels, 420).save(f'{work}/head_cmp_{v}.png')
                sheet(diffs, labels[1:], 420).save(f'{work}/head_diff_{v}.png')
    with open(f'{ROOT}/rob_titan_claude/references_hd/reviews/work_r3/stats_all.txt', 'w') as f:
        f.write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    sys.exit(main())
