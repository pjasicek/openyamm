"""Reviewer 3 checks: alpha vs base, RGB under alpha 0, and interior paint alignment per tile.

usage: python3 check_r3.py <base_dir> <new_dir> <out_dir> <tag> [views...]
"""
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage


def load(p):
    im = Image.open(p)
    info = (im.size, im.mode)
    a = np.asarray(im.convert('RGBA')).astype(np.float32)
    return a, info


def grad(img, mask):
    lum = img[..., 0] * 0.299 + img[..., 1] * 0.587 + img[..., 2] * 0.114
    lum = ndimage.gaussian_filter(lum, 1.5)
    gx = ndimage.sobel(lum, 1)
    gy = ndimage.sobel(lum, 0)
    g = np.hypot(gx, gy)
    g[~mask] = 0
    return g


def phase_shift(a, b):
    a = a - a.mean()
    b = b - b.mean()
    if a.std() < 1e-3 or b.std() < 1e-3:
        return None, 0.0
    fa = np.fft.fft2(a)
    fb = np.fft.fft2(b)
    r = fa * np.conj(fb)
    r /= np.abs(r) + 1e-9
    c = np.real(np.fft.ifft2(r))
    idx = np.unravel_index(np.argmax(c), c.shape)
    peak = c[idx]
    dy, dx = idx
    if dy > a.shape[0] // 2:
        dy -= a.shape[0]
    if dx > a.shape[1] // 2:
        dx -= a.shape[1]
    return (int(dx), int(dy)), float(peak)


def main():
    base_dir, new_dir, out_dir, tag = sys.argv[1:5]
    views = sys.argv[5:] or ['00_three_quarter.png', '01_front.png', '02_back.png', '03_left.png', '04_right.png']
    os.makedirs(out_dir, exist_ok=True)
    report = {}
    for v in views:
        pb = os.path.join(base_dir, v)
        pn = os.path.join(new_dir, v)
        if not os.path.exists(pn):
            continue
        b, binfo = load(pb)
        n, ninfo = load(pn)
        rec = {'base_size': binfo, 'new_size': ninfo}
        if b.shape != n.shape:
            rec['error'] = 'size mismatch'
            report[v] = rec
            continue
        ab = b[..., 3] > 127
        an = n[..., 3] > 127
        inter = (ab & an).sum()
        union = (ab | an).sum()
        rec['iou'] = round(float(inter / union), 4)
        rec['alpha_exact_equal'] = bool(np.array_equal(b[..., 3], n[..., 3]))
        rec['alpha_diff_px'] = int((np.abs(b[..., 3] - n[..., 3]) > 16).sum())
        semi = (n[..., 3] > 0) & (n[..., 3] < 255)
        rec['semi_alpha_px'] = int(semi.sum())
        rec['opaque_px'] = int((n[..., 3] == 255).sum())
        z = n[..., 3] == 0
        rec['rgb_max_under_a0'] = float(n[z][:, :3].max()) if z.any() else 0
        # interior holes: alpha<128 regions enclosed by figure
        filled = ndimage.binary_fill_holes(an)
        holes = filled & ~an
        rec['enclosed_hole_px_new'] = int(holes.sum())
        hb = ndimage.binary_fill_holes(ab) & ~ab
        rec['enclosed_hole_px_base'] = int(hb.sum())
        # edge halo: bright near-white pixels in the outer 3 px ring
        ring = an & ~ndimage.binary_erosion(an, iterations=3)
        rgb = n[..., :3]
        white = (rgb.min(axis=2) > 225) & ring
        rec['white_ring_px'] = int(white.sum())
        rec['ring_px'] = int(ring.sum())
        # tile alignment of interior paint
        mask = ndimage.binary_erosion(ab & an, iterations=6)
        gb = grad(b, mask)
        gn = grad(n, mask)
        h, w = mask.shape
        t = 128
        tiles = []
        for y in range(0, h - t + 1, t // 2):
            for x in range(0, w - t + 1, t // 2):
                m = mask[y:y + t, x:x + t]
                if m.mean() < 0.5:
                    continue
                win = np.outer(np.hanning(t), np.hanning(t))
                s, peak = phase_shift(gn[y:y + t, x:x + t] * win, gb[y:y + t, x:x + t] * win)
                if s is None:
                    continue
                tiles.append({'x': x, 'y': y, 'shift': s, 'peak': round(peak, 3)})
        good = [tt for tt in tiles if tt['peak'] > 0.06]
        big = [tt for tt in good if max(abs(tt['shift'][0]), abs(tt['shift'][1])) >= 6]
        rec['tiles'] = len(tiles)
        rec['tiles_confident'] = len(good)
        rec['tiles_shift_ge6'] = [(tt['x'], tt['y'], tt['shift'], tt['peak']) for tt in big]
        report[v] = rec
        # images: side by side base | new | blend
        sb = Image.fromarray(b.astype(np.uint8))
        sn = Image.fromarray(n.astype(np.uint8))
        bg = Image.new('RGBA', sb.size, (128, 128, 128, 255))
        cb = Image.alpha_composite(bg, sb)
        cn = Image.alpha_composite(bg, sn)
        blend = Image.blend(cb, cn, 0.5)
        sheet = Image.new('RGB', (sb.size[0] * 3, sb.size[1]), (128, 128, 128))
        sheet.paste(cb.convert('RGB'), (0, 0))
        sheet.paste(cn.convert('RGB'), (sb.size[0], 0))
        sheet.paste(blend.convert('RGB'), (sb.size[0] * 2, 0))
        sheet.save(os.path.join(out_dir, '%s_%s_sbs.png' % (tag, v[:-4])))
        cn.convert('RGB').save(os.path.join(out_dir, '%s_%s_ongrey.png' % (tag, v[:-4])))
    with open(os.path.join(out_dir, '%s_report.json' % tag), 'w') as f:
        json.dump(report, f, indent=1)
    for v, rec in report.items():
        short = {k: rec[k] for k in rec if k not in ('tiles_shift_ge6',)}
        print(v, json.dumps(short))
        print('   shifts>=6:', rec.get('tiles_shift_ge6'))


main()
