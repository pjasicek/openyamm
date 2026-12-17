"""Reviewer 1 working sheets: masters vs base, alpha overlays, Maestro frames, image stats.

Usage: python3 review_sheets.py <project_refs_hd> <base_refs_hd> <out_dir> <maestro_A,maestro_B,maestro_C> [head_base_dir]
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

CREA = '/home/pjasicek/github/OpenYAMM/level_generation/creatures'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
HVIEWS = ['01_front', '02_back', '03_left', '04_right']


def load(p):
    return Image.open(p).convert('RGBA')


def on_grey(im, grey=128):
    bg = Image.new('RGBA', im.size, (grey, grey, grey, 255))
    return Image.alpha_composite(bg, im).convert('RGB')


def stats(path, base_path):
    im = load(path)
    a = np.asarray(im)[:, :, 3].astype(np.int32)
    rgb = np.asarray(im)[:, :, :3].astype(np.int32)
    out = {'size': im.size}
    semi = (a > 0) & (a < 255)
    out['semi_px'] = int(semi.sum())
    # white halo: semi-transparent or edge pixels very bright
    bright = rgb.min(axis=2) > 225
    out['bright_semi'] = int((semi & bright).sum())
    # opaque pixels touching canvas border (cropping)
    m = a > 128
    out['border'] = int(m[0, :].sum() + m[-1, :].sum() + m[:, 0].sum() + m[:, -1].sum())
    out['bbox'] = im.getbbox()
    if base_path and os.path.exists(base_path):
        b = load(base_path)
        if b.size != im.size:
            b = b.resize(im.size, Image.NEAREST)
        bm = np.asarray(b)[:, :, 3] > 128
        inter = (m & bm).sum()
        union = (m | bm).sum()
        out['iou'] = round(float(inter) / max(1, union), 4)
        out['only_new'] = int((m & ~bm).sum())
        out['only_base'] = int((~m & bm).sum())
    return out


def overlay(path, base_path):
    im = load(path)
    b = load(base_path)
    if b.size != im.size:
        b = b.resize(im.size, Image.NEAREST)
    m = np.asarray(im)[:, :, 3] > 128
    bm = np.asarray(b)[:, :, 3] > 128
    o = np.zeros(m.shape + (3,), np.uint8) + 255
    o[m & bm] = (180, 180, 180)
    o[m & ~bm] = (220, 0, 0)
    o[~m & bm] = (0, 0, 220)
    return Image.fromarray(o)


def row(images, h):
    ims = []
    for im in images:
        w = int(im.width * h / im.height)
        ims.append(im.resize((w, h), Image.LANCZOS))
    W = sum(i.width for i in ims) + 6 * (len(ims) - 1)
    out = Image.new('RGB', (W, h), (60, 60, 60))
    x = 0
    for i in ims:
        out.paste(i, (x, 0))
        x += i.width + 6
    return out


def stack(rows, labels):
    W = max(r.width for r in rows)
    H = sum(r.height + 20 for r in rows)
    out = Image.new('RGB', (W, H), (30, 30, 30))
    d = ImageDraw.Draw(out)
    y = 0
    for r, lab in zip(rows, labels):
        d.text((4, y + 3), lab, fill=(255, 255, 0))
        out.paste(r, (0, y + 20))
        y += r.height + 20
    return out


def main():
    proj, base, outd, maestros = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(',')
    head_base = sys.argv[5] if len(sys.argv) > 5 else None
    os.makedirs(outd, exist_ok=True)
    tiers = [('A', proj), ('B', os.path.join(proj, 'tier_b')), ('C', os.path.join(proj, 'tier_c'))]
    report = []
    rows, labels = [], []
    rows.append(row([on_grey(load(os.path.join(base, v + '.png'))) for v in VIEWS], 400))
    labels.append('BASE ' + base)
    for (t, d), mid in zip(tiers, maestros):
        if not os.path.exists(os.path.join(d, '01_front.png')):
            continue
        rows.append(row([on_grey(load(os.path.join(d, v + '.png'))) for v in VIEWS], 400))
        labels.append('TIER ' + t)
        rows.append(row([overlay(os.path.join(d, v + '.png'), os.path.join(base, v + '.png')) for v in VIEWS], 400))
        labels.append('TIER ' + t + ' alpha vs base (red new only, blue base only)')
        sv = load(os.path.join(CREA, 'rise_of_baa/native', mid, 'standing_views.png'))
        sv = sv.resize((sv.width * 3, sv.height * 3), Image.NEAREST)
        af = load(os.path.join(CREA, 'rise_of_baa/native', mid, 'attack_front.png'))
        af = af.resize((af.width * 3, af.height * 3), Image.NEAREST)
        on_grey(sv).save(os.path.join(outd, 'maestro_%s_%s.png' % (t, mid)))
        on_grey(af).save(os.path.join(outd, 'maestro_attack_%s_%s.png' % (t, mid)))
        for v in VIEWS:
            s = stats(os.path.join(d, v + '.png'), os.path.join(base, v + '.png'))
            report.append('%s %s %s' % (t, v, s))
    stack(rows, labels).save(os.path.join(outd, 'body_sheet.png'))
    if head_base:
        hrows, hlabels = [], []
        hrows.append(row([on_grey(load(os.path.join(head_base, v + '.png'))) for v in HVIEWS], 360))
        hlabels.append('HEAD BASE')
        for t, sub in (('A', ''), ('B', 'tier_b'), ('C', 'tier_c')):
            hd = os.path.join(proj, 'head', sub)
            if not os.path.exists(os.path.join(hd, '01_front.png')):
                continue
            hrows.append(row([on_grey(load(os.path.join(hd, v + '.png'))) for v in HVIEWS], 360))
            hlabels.append('HEAD ' + t)
            hrows.append(row([overlay(os.path.join(hd, v + '.png'), os.path.join(head_base, v + '.png'))
                              for v in HVIEWS], 360))
            hlabels.append('HEAD ' + t + ' alpha vs base')
            for v in HVIEWS:
                s = stats(os.path.join(hd, v + '.png'), os.path.join(head_base, v + '.png'))
                report.append('HEAD %s %s %s' % (t, v, s))
        stack(hrows, hlabels).save(os.path.join(outd, 'head_sheet.png'))
    with open(os.path.join(outd, 'stats.txt'), 'w') as f:
        f.write('\n'.join(report) + '\n')
    print('\n'.join(report))


if __name__ == '__main__':
    main()
