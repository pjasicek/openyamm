"""Reviewer 3 helper: alpha fit, band offsets and comparison sheets for one R master tier.

Usage: python3 r3_review.py <tier_dir> <base_dir> <maestro_dir> <out_prefix>
"""
import json
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

VIEWS = ['00_three_quarter.png', '01_front.png', '02_back.png', '03_left.png', '04_right.png']
BANDS = [('head', 0.0, 0.18), ('shoulders', 0.18, 0.35), ('torso_hands', 0.35, 0.55),
         ('hips_legs', 0.55, 0.85), ('feet', 0.85, 1.0)]


def load(path):
    return np.array(Image.open(path).convert('RGBA'))


def edge_dist(mask_a, mask_b):
    """Per-pixel distances: how far a's outline pixels lie outside b, and b's outside a."""
    dist_out_b = ndimage.distance_transform_edt(~mask_b)
    dist_out_a = ndimage.distance_transform_edt(~mask_a)
    return dist_out_b, dist_out_a


def tier_report(tier_dir, base_dir):
    report = {}
    for view in VIEWS:
        master = load(f'{tier_dir}/{view}')
        base = load(f'{base_dir}/{view}')
        a_m = master[..., 3]
        a_b = base[..., 3]
        m = a_m > 127
        b = a_b > 127
        info = {'size': list(master.shape[:2]), 'base_size': list(base.shape[:2])}
        if master.shape != base.shape:
            report[view] = info
            continue
        inter = (m & b).sum()
        union = (m | b).sum()
        info['iou'] = round(float(inter / union), 4)
        partial = ((a_m > 0) & (a_m < 255)).sum()
        info['partial_alpha_pct'] = round(float(100.0 * partial / max(1, m.sum())), 2)
        border = np.concatenate([a_m[0], a_m[-1], a_m[:, 0], a_m[:, -1]])
        info['border_alpha_max'] = int(border.max())
        # Light halo: semi-transparent pixels that are very bright.
        semi = (a_m > 10) & (a_m < 200)
        lum = master[..., :3].mean(axis=2)
        info['bright_semi_px'] = int((semi & (lum > 200)).sum())
        # Stray islands outside main body.
        lab, n = ndimage.label(a_m > 20)
        sizes = ndimage.sum(np.ones_like(a_m), lab, range(1, n + 1)) if n else []
        info['islands'] = int(n)
        info['small_islands_px'] = int(sum(s for s in sorted(sizes)[:-1])) if n > 1 else 0
        ys = np.where(b.any(axis=1))[0]
        top, bot = int(ys[0]), int(ys[-1])
        h = bot - top
        dist_out_b, dist_out_a = edge_dist(m, b)
        bands = {}
        for name, f0, f1 in BANDS:
            y0 = top + int(f0 * h)
            y1 = top + int(f1 * h) + 1
            sl = slice(y0, y1)
            out_px = (m[sl] & ~b[sl]).sum()
            in_px = (b[sl] & ~m[sl]).sum()
            dout = dist_out_b[sl][m[sl] & ~b[sl]]
            din = dist_out_a[sl][b[sl] & ~m[sl]]
            bands[name] = {
                'extra_px': int(out_px), 'missing_px': int(in_px),
                'extra_max': round(float(dout.max()), 1) if dout.size else 0.0,
                'missing_max': round(float(din.max()), 1) if din.size else 0.0,
                'extra_p95': round(float(np.percentile(dout, 95)), 1) if dout.size else 0.0,
                'missing_p95': round(float(np.percentile(din, 95)), 1) if din.size else 0.0,
            }
        info['bands'] = bands
        report[view] = info
    return report


def overlay(master, base):
    m = master[..., 3] > 127
    b = base[..., 3] > 127
    out = np.full(m.shape + (3,), 255, np.uint8)
    out[m & b] = (170, 170, 170)
    out[m & ~b] = (0, 160, 0)
    out[b & ~m] = (220, 0, 0)
    return Image.fromarray(out)


def on_grey(img):
    bg = Image.new('RGBA', img.size, (128, 128, 128, 255))
    bg.alpha_composite(img)
    return bg.convert('RGB')


def sheet(tier_dir, base_dir, maestro_dir, out_prefix, scale):
    base_imgs = [Image.open(f'{base_dir}/{v}').convert('RGBA') for v in VIEWS]
    mast_imgs = [Image.open(f'{tier_dir}/{v}').convert('RGBA') for v in VIEWS]
    w, h = mast_imgs[0].size
    tw, th = int(w * scale), int(h * scale)
    rows = 3
    canvas = Image.new('RGB', (tw * 5, th * rows), (255, 255, 255))
    for i in range(5):
        canvas.paste(on_grey(base_imgs[i]).resize((tw, th), Image.LANCZOS), (i * tw, 0))
        canvas.paste(on_grey(mast_imgs[i]).resize((tw, th), Image.LANCZOS), (i * tw, th))
        if base_imgs[i].size == mast_imgs[i].size:
            ov = overlay(np.array(mast_imgs[i]), np.array(base_imgs[i]))
            canvas.paste(ov.resize((tw, th), Image.NEAREST), (i * tw, 2 * th))
    canvas.save(f'{out_prefix}_sheet.png')
    sv = Image.open(f'{maestro_dir}/standing_views.png').convert('RGBA')
    sv = sv.resize((sv.width * 3, sv.height * 3), Image.NEAREST)
    on_grey(sv).save(f'{out_prefix}_maestro_x3.png')
    att = Image.open(f'{maestro_dir}/attack_front.png').convert('RGBA')
    att = att.resize((att.width * 3, att.height * 3), Image.NEAREST)
    on_grey(att).save(f'{out_prefix}_maestro_attack_x3.png')


def main():
    tier_dir, base_dir, maestro_dir, out_prefix = sys.argv[1:5]
    scale = float(sys.argv[5]) if len(sys.argv) > 5 else 0.25
    rep = tier_report(tier_dir, base_dir)
    with open(f'{out_prefix}_fit.json', 'w') as f:
        json.dump(rep, f, indent=1)
    for view, info in rep.items():
        line = f"{view}: size {info['size']} iou {info.get('iou')} partial% {info.get('partial_alpha_pct')} " \
               f"border {info.get('border_alpha_max')} brightsemi {info.get('bright_semi_px')} " \
               f"islands {info.get('islands')}/{info.get('small_islands_px')}px"
        print(line)
        for name, b in info.get('bands', {}).items():
            print(f"   {name:12s} extra {b['extra_px']:6d} (p95 {b['extra_p95']:5.1f} max {b['extra_max']:5.1f})"
                  f"  missing {b['missing_px']:6d} (p95 {b['missing_p95']:5.1f} max {b['missing_max']:5.1f})")
    sheet(tier_dir, base_dir, maestro_dir, out_prefix, scale)


if __name__ == '__main__':
    main()
