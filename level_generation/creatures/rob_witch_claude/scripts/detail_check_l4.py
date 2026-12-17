#!/usr/bin/env python3
"""Fine-band detail of the Witch (tiers A, B) and Succubus body base colours against Meshy's raw 4K paint, by the method
of rise_of_baa/audit_detail_20261211/scripts/detail_audit.py (read-only on that folder): raw 4K -> Lanczos to the
shipped 2K; coverage = the UV raster of the body faces (head-set faces left out: the head material shows those),
eroded 1 px; both gutters re-padded identically; log2 linear luminance; fine = G(1 s) - G(4 s), form = G(4 s) - G(16 s),
s = size / 2048; shipped/raw std ratio, median-|band| ratio (robust), regression gain (beta) and correlation. Also the
stages: raw -> graded (grade_basecolor.py) and graded -> shipped (compose final + clean-ups + gutter fill).
Shipped = the base colour images extracted from export/*.glb (work/detail_check/extracted).
Usage: detail_check_l4.py   (writes work/detail_check/numbers.json and prints a table)"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

C = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
W, S = C / 'rob_witch_claude', C / 'rob_succubus_claude'
X = W / 'work/detail_check/extracted'
D = np.load(W / 'work/uv_v1_faces.npz')
NAMES = {1: 'body', 2: 'hair', 4: 'pauldrons', 5: 'accessories', 6: 'skirt panels', 7: 'front flap', 8: 'hands'}
SETS = {
    'witch_a': (W / 'meshy/wi_retex_body_a_v1/texture_urls_0_base_color.png', W / 'textures/wi_a_raw_graded.png',
                X / 'witch__Witch_A__img1.png'),
    'witch_b': (W / 'meshy/wi_retex_body_b_v1/texture_urls_0_base_color.png', W / 'textures/wi_b_raw_graded.png',
                X / 'witch__Witch_B__img6.png'),
    'succubus': (S / 'meshy/su_retex_body_v1/texture_urls_0_base_color.png', S / 'textures/su_raw_graded.png',
                 X / 'succubus__Succubus_A__img1.png'),
}
LUMA = np.array([0.2126, 0.7152, 0.0722])


def raster(faces, values, size):
    im = Image.new('I', (size, size)); d = ImageDraw.Draw(im)
    for f, v in zip(faces, values):
        d.polygon([(float(u * size), float((1 - w) * size)) for u, w in D['UV'][f]], fill=int(v))
    return np.asarray(im).astype(np.int64)


def loglum(rgb):
    x = rgb.astype(float) / 255
    x = np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)
    return np.log2(x @ LUMA + 1e-3)


def bands(L, s):
    g1, g4, g8, g16 = (ndimage.gaussian_filter(L, k * s) for k in (1, 4, 8, 16))
    return g1 - g4, g4 - g16, g8


def stats(a, b, m):
    x = a[m] - a[m].mean(); y = b[m] - b[m].mean()
    sa, sb = float(x.std()), float(y.std())
    ra, rb = float(np.median(np.abs(x))), float(np.median(np.abs(y)))
    return dict(ratio=round(sb / max(sa, 1e-9), 3), robust=round(rb / max(ra, 1e-9), 3),
                beta=round(float((x * y).mean() / max(sa * sa, 1e-12)), 3),
                corr=round(float((x * y).mean() / max(sa * sb, 1e-12)), 3))


def main():
    part = D['part'].copy(); part[D['hand'] > 0] = 8
    body = np.nonzero((D['head'] == 0) & (part > 0) & (part != 3))[0]
    out = {}
    for name, (rawp, gradp, shipp) in SETS.items():
        ship = np.asarray(Image.open(shipp).convert('RGB')); N = ship.shape[0]; s = N / 2048
        lab = raster(body, body + 1, N); cov0 = lab > 0
        _, (iy, ix) = ndimage.distance_transform_edt(~cov0, return_indices=True)
        raw = np.asarray(Image.open(rawp).convert('RGB').resize((N, N), Image.LANCZOS))[iy, ix]
        grd = np.asarray(Image.open(gradp).convert('RGB').resize((N, N), Image.LANCZOS))[iy, ix]
        shp = ship[iy, ix]
        m = ndimage.binary_erosion(cov0, iterations=1)
        pm = np.where(cov0, part[np.maximum(lab - 1, 0)], 0)
        (fr, mr, lr), (fg, mg, _), (fs, ms, ls) = (bands(loglum(a), s) for a in (raw, grd, shp))
        r = dict(coverage_pct=round(float(m.mean()) * 100, 1), layout_lowpass_corr=stats(lr, ls, m)['corr'],
                 fine=stats(fr, fs, m), form=stats(mr, ms, m),
                 raw_to_graded_fine=stats(fr, fg, m)['ratio'], graded_to_ship_fine=stats(fg, fs, m)['ratio'],
                 graded_to_ship_fine_robust=stats(fg, fs, m)['robust'], regions={})
        for k, rn in NAMES.items():
            rm = m & (pm == k)
            if rm.sum() < 2000:
                continue
            f = stats(fr, fs, rm)
            r['regions'][rn] = dict(pct=round(float(rm.sum() / m.sum()) * 100, 1), fine=f['ratio'],
                                    fine_robust=f['robust'], fine_beta=f['beta'], fine_corr=f['corr'],
                                    raw_to_graded=stats(fr, fg, rm)['ratio'], graded_to_ship=stats(fg, fs, rm)['ratio'],
                                    graded_to_ship_robust=stats(fg, fs, rm)['robust'])
        out[name] = r
        print(name, 'cov %.1f%% layout %.3f | fine %.3f robust %.3f beta %.3f corr %.3f | form %.3f | raw->graded %.3f '
              'graded->ship %.3f (robust %.3f)' % (r['coverage_pct'], r['layout_lowpass_corr'], r['fine']['ratio'],
                                                   r['fine']['robust'], r['fine']['beta'], r['fine']['corr'],
                                                   r['form']['ratio'], r['raw_to_graded_fine'],
                                                   r['graded_to_ship_fine'], r['graded_to_ship_fine_robust']))
        for rn, v in r['regions'].items():
            print('   %-13s %5.1f%%  fine %.3f robust %.3f beta %.3f corr %.3f | raw->graded %.3f graded->ship %.3f '
                  '(robust %.3f)' % (rn, v['pct'], v['fine'], v['fine_robust'], v['fine_beta'], v['fine_corr'],
                                     v['raw_to_graded'], v['graded_to_ship'], v['graded_to_ship_robust']))
        # sheet rows: raw | shipped in the 12 % box of highest raw fine-band energy in the body and in the hair
        for rn, k in (('body', 1), ('hair', 2)):
            wm = m & (pm == k); w = int(0.12 * N); h = w // 2
            e = ndimage.uniform_filter(fr ** 2 * wm, w, mode='constant')
            c = ndimage.uniform_filter(wm.astype(float), w, mode='constant')
            sc = np.where(c >= 0.6, e / np.maximum(c, 1e-6), -1)
            sc[:h] = -1; sc[N - w + h:] = -1; sc[:, :h] = -1; sc[:, N - w + h:] = -1
            cy, cx = np.unravel_index(int(np.argmax(sc)), sc.shape)
            y0, x0 = cy - h, cx - h
            ROWS.append(('%s %s box (%.2f,%.2f)' % (name, rn, x0 / N, y0 / N),
                         [Image.fromarray(a[y0:y0 + w, x0:x0 + w]).resize((520, 520), Image.LANCZOS)
                          for a in (raw, shp)]))
    json.dump(out, open(W / 'work/detail_check/numbers.json', 'w'), indent=1)
    P, gap, head = 520, 10, 30
    sheet = Image.new('RGB', (2 * P + 3 * gap, len(ROWS) * (P + head + gap) + gap), (30, 30, 30))
    d = ImageDraw.Draw(sheet)
    for i, (label, ims) in enumerate(ROWS):
        y = gap + i * (P + head + gap)
        for j, im in enumerate(ims):
            x = gap + j * (P + gap)
            sheet.paste(im, (x, y + head))
            d.text((x, y + 8), '%s  %s' % (label, ('Meshy raw 4K->2K', 'shipped')[j]), fill=(235, 235, 235))
    sheet.save(W / 'work/detail_check/detail_sheet.png')


ROWS = []


main()
