#!/usr/bin/env python3
"""Read-only detail audit: Meshy raw base colour vs the shipped (installed GLB) base colour, same UV layout.

For each set: raw 4K paint -> Lanczos to the shipped size; coverage from the project's own face rasters (eroded 1 px);
both images' gutters re-padded identically from that coverage; log2 linear luminance (eps 1e-3); band-pass std inside
the islands: fine = G(1 s) - G(4 s), form = G(4 s) - G(16 s), s = size / 2048. Reports shipped/raw std ratios, the
regression gain of the shipped band on the raw band (beta: the share of the raw detail still present) and band
correlations; low-pass (G 8 s) correlation as the layout check. Per-region ratios from the project's region or class
masks. Then the sheet: master crop | raw UV window | shipped UV window (window = 15 % box with the highest raw
fine-band energy inside the islands, or a fixed override).

Usage: detail_audit.py <set> [--window fx,fy] (fractions of the image, top-left corner)
Writes ../<set>_detail_sheet.png and ../<set>_numbers.json in the audit folder."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

C = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
A = C / 'rise_of_baa/audit_detail_20261211'
X = A / 'extracted'
AP, DV, HD, MG, SP = (C / 'rob_archpriest_claude', C / 'rob_devil_claude', C / 'rob_horned_demon_claude',
                      C / 'rob_magog_claude', C / 'rob_spider_claude')


def raster(uv, faces, size):
    im = Image.new('I', (size, size)); d = ImageDraw.Draw(im)
    for f in faces:
        d.polygon([(float(u * size), float((1 - w) * size)) for u, w in uv[f]], fill=int(f) + 1)
    return np.asarray(im).astype(np.int64)


def cov_archpriest():
    lab = np.load(AP / 'work/ap_labels.npy') > 0
    return lab.reshape(1024, 2, 1024, 2).all(axis=(1, 3))          # shipped body is 1K: texel covered in all 4 subtexels


def cov_devil_body():
    D = np.load(DV / 'work/uv_v1_uv.npz')
    fid = np.load(DV / 'work/dv_fid.npy'); cov = fid > 0
    return cov & ~D['whip'][np.where(cov, fid - 1, 0)]              # the whip's texels are whip_tex.py, not Meshy


def cov_devil_head():
    D = np.load(DV / 'work/uv_v1_uv.npz')
    hd = D['head'].copy()
    rim = DV / 'work/head_rim_faces.npy'
    if rim.exists():
        hd[np.load(rim)] = False
    return raster(D['HU'], np.nonzero(hd)[0], 1024) > 0


def cov_hd(name):
    return np.load(HD / f'work/{name}_fid.npy') > 0


def cov_spider():
    return np.load(SP / 'n/work/texels_2k.npz')['fid'] > 0


def mask_channels(path, names, size):
    m = np.asarray(Image.open(path).convert('RGBA').resize((size, size), Image.NEAREST)).astype(float) / 255
    return {n: m[..., i] > 0.5 for i, n in enumerate(names) if n}


def class_map(path, labels, size):
    m = np.asarray(Image.open(path).resize((size, size), Image.NEAREST))
    return {n: np.isin(m, v) for n, v in labels.items()}


SETS = {
    'archpriest': dict(raw=AP / 'meshy/ap_retex_body_v1/texture_urls_0_base_color.png',
                       ship=X / 'archpriest__Archpriest_A__img1.png', cov=cov_archpriest,
                       regions=lambda s: mask_channels(AP / 'textures/ap_region_mask.png', ['feathers', 'gown', 'hair'], s),
                       master=AP / 'references_hd/00_three_quarter.png', crop=(0.20, 0.36, 0.36, 0.60)),
    'devil': dict(raw=DV / 'meshy/retexture_body_v1/texture_urls_0_base_color.png',
                  ship=X / 'devil__BaaDevil_A__img1.png', cov=cov_devil_body,
                  regions=lambda s: mask_channels(DV / 'textures/dv_region_mask.png', ['leather', None, 'skin'], s),
                  master=DV / 'references_hd/01_front.png', crop=(0.30, 0.17, 0.62, 0.38)),
    'devil_head': dict(raw=DV / 'meshy/retexture_head_v1/texture_urls_0_base_color.png',
                       ship=X / 'devil__BaaDevilHead_A__img4.png', cov=cov_devil_head,
                       regions=lambda s: mask_channels(DV / 'textures/dv_head_region_mask.png', [None, None, 'skin'], s),
                       master=DV / 'references_hd/01_front.png', crop=(0.38, 0.03, 0.62, 0.19)),
    'horned_demon': dict(raw=HD / 'meshy/retexture_body_v1/texture_urls_0_base_color.png',
                         ship=X / 'horned_demon__HornedDemon_A__img1.png', cov=lambda: cov_hd('hd'),
                         regions=lambda s: class_map(HD / 'textures/hd_material_classes.png',
                                                     {'skin': [1], 'fur': [2], 'hoof': [4], 'gold': [9], 'molten': [11]}, s),
                         master=HD / 'references_hd/00_three_quarter.png', crop=(0.22, 0.30, 0.52, 0.50)),
    'horned_demon_head': dict(raw=HD / 'meshy/retexture_head_v1/texture_urls_0_base_color.png',
                              ship=X / 'horned_demon__HornedDemonHead_A__img4.png', cov=lambda: cov_hd('hd_head'),
                              regions=lambda s: class_map(HD / 'textures/hd_head_material_classes.png',
                                                          {'skin': [1], 'horn': [4], 'tusk': [5], 'eye': [6]}, s),
                              master=HD / 'references_hd/00_three_quarter.png', crop=(0.38, 0.03, 0.62, 0.19)),
    'magog': dict(raw=DV / 'meshy/retexture_body_v1/texture_urls_0_base_color.png',
                  ship=X / 'magog__BaaDevil_A__img1.png', cov=cov_devil_body,
                  regions=lambda s: mask_channels(MG / 'textures/mg_region_mask.png', ['leather', None, 'skin'], s),
                  master=MG / 'references_hd/00_three_quarter.png', crop=(0.35, 0.22, 0.75, 0.46)),
    'spider': dict(raw=SP / 'meshy/spider_retex_v1/texture_urls_0_base_color.png',
                   ship=X / 'spider__Spider_A__img1.png', cov=cov_spider,
                   regions=lambda s: class_map(SP / 'n/textures/spider_material_classes.png',
                                               {'chitin': [4], 'abdomen': [1], 'fangs': [5]}, s),
                   master=SP / 'references_hd/00_three_quarter.png', crop=(0.36, 0.18, 0.60, 0.46)),
}
GRADED = {'archpriest': AP / 'textures/ap_raw_graded.png', 'devil': DV / 'textures/dv_raw_graded.png',
          'devil_head': DV / 'textures/dv_head_raw_graded.png', 'horned_demon': HD / 'textures/hd_raw_graded.png',
          'horned_demon_head': HD / 'textures/hd_head_raw_graded.png', 'magog': MG / 'textures/dv_raw_graded.png',
          'spider': SP / 'n/textures/spider_raw_graded.png'}
for _k, _p in GRADED.items():
    SETS[_k]['graded'] = _p
LUMA = np.array([0.2126, 0.7152, 0.0722])


def lin(x):
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def loglum(rgb):
    return np.log2(lin(rgb.astype(float) / 255) @ LUMA + 1e-3)


def bands(L, s):
    g1, g4, g8, g16 = (ndimage.gaussian_filter(L, k * s) for k in (1, 4, 8, 16))
    return g1 - g4, g4 - g16, g8


def stats(a, b, m):
    """std ratio b/a, regression gain of b on a, correlation, on mask m"""
    x = a[m] - a[m].mean(); y = b[m] - b[m].mean()
    sa, sb = float(x.std()), float(y.std())
    # robust: median |band| (the typical texel's texture, not the few strong class edges)
    ra, rb = float(np.median(np.abs(x))), float(np.median(np.abs(y)))
    return dict(raw_std=round(sa, 4), ship_std=round(sb, 4), ratio=round(sb / max(sa, 1e-9), 3),
                robust=round(rb / max(ra, 1e-9), 3),
                beta=round(float((x * y).mean() / max(sa * sa, 1e-12)), 3),
                corr=round(float((x * y).mean() / max(sa * sb, 1e-12)), 3))


def main():
    name = sys.argv[1]
    cfg = SETS[name]
    ship = np.asarray(Image.open(cfg['ship']).convert('RGB'))
    N = ship.shape[0]; s = N / 2048
    raw_full = Image.open(cfg['raw']).convert('RGB')
    raw = np.asarray(raw_full.resize((N, N), Image.LANCZOS))
    cov0 = cfg['cov']()
    assert cov0.shape == (N, N), (cov0.shape, N)
    _, (iy, ix) = ndimage.distance_transform_edt(~cov0, return_indices=True)
    rawp, shipp = raw[iy, ix], ship[iy, ix]                       # identical gutter treatment for both
    m = ndimage.binary_erosion(cov0, iterations=1)
    Lr, Ls = loglum(rawp), loglum(shipp)
    fr, mr, lr = bands(Lr, s); fs, ms_, ls = bands(Ls, s)
    out = dict(set=name, size=N, coverage_pct=round(float(m.mean()) * 100, 1),
               layout_lowpass_corr=stats(lr, ls, m)['corr'],
               mean_log2_lum=dict(raw=round(float(Lr[m].mean()), 3), ship=round(float(Ls[m].mean()), 3)),
               fine=stats(fr, fs, m), form=stats(mr, ms_, m), regions={})
    for rn, rm in cfg['regions'](N).items():
        rm = rm & m
        if rm.sum() < 2000:
            continue
        sf, sm = stats(fr, fs, rm), stats(mr, ms_, rm)
        out['regions'][rn] = dict(pct=round(float(rm.sum() / m.sum()) * 100, 1), fine=sf['ratio'], fine_robust=sf['robust'],
                                  fine_beta=sf['beta'], fine_corr=sf['corr'], form=sm['ratio'], form_robust=sm['robust'],
                                  lowpass_corr=stats(lr, ls, rm)['corr'])
    # ---- the project's graded intermediate (grade_basecolor.py output) -> shipped: the final stage's own share
    if cfg.get('graded'):
        g = np.asarray(Image.open(cfg['graded']).convert('RGB').resize((N, N), Image.LANCZOS))[iy, ix]
        Lg = loglum(g); fg, mg_, _ = bands(Lg, s)
        out['raw_to_graded'] = dict(fine=stats(fr, fg, m)['ratio'], fine_robust=stats(fr, fg, m)['robust'],
                                    form=stats(mr, mg_, m)['ratio'])
        out['graded_to_ship'] = dict(fine=stats(fg, fs, m)['ratio'], fine_robust=stats(fg, fs, m)['robust'],
                                     fine_beta=stats(fg, fs, m)['beta'], form=stats(mg_, ms_, m)['ratio'])
        for rn, rm in cfg['regions'](N).items():
            rm = rm & m
            if rm.sum() >= 2000:
                out['regions'][rn]['graded_to_ship_fine'] = stats(fg, fs, rm)['ratio']
                out['regions'][rn]['graded_to_ship_fine_robust'] = stats(fg, fs, rm)['robust']
                out['regions'][rn]['raw_to_graded_fine'] = stats(fr, fg, rm)['ratio']
    # ---- UV window: 15 % box with the highest raw fine-band energy inside the islands (>= 60 % covered)
    w = int(round(0.15 * N))
    wm = m
    if '--region' in sys.argv:                                  # restrict the window search to one region's texels
        wm = m & cfg['regions'](N)[sys.argv[sys.argv.index('--region') + 1]]
    e = ndimage.uniform_filter(fr ** 2 * wm, w, mode='constant'); c = ndimage.uniform_filter(wm.astype(float), w, mode='constant')
    score = np.where(c >= 0.6, e / np.maximum(c, 1e-6), -1)
    h = w // 2
    score[:h] = -1; score[N - (w - h) + 1:] = -1; score[:, :h] = -1; score[:, N - (w - h) + 1:] = -1
    if '--window' in sys.argv:
        fx, fy = map(float, sys.argv[sys.argv.index('--window') + 1].split(','))
        x0, y0 = int(fx * N), int(fy * N)
    else:
        cy, cx = np.unravel_index(int(np.argmax(score)), score.shape)
        y0, x0 = cy - h, cx - h
    out['window'] = dict(x0_frac=round(x0 / N, 3), y0_frac=round(y0 / N, 3), size_frac=0.15, px=w,
                         covered_pct=round(float(m[y0:y0 + w, x0:x0 + w].mean()) * 100, 1),
                         fine_in_window=stats(fr[y0:y0 + w, x0:x0 + w], fs[y0:y0 + w, x0:x0 + w], m[y0:y0 + w, x0:x0 + w]))
    # ---- sheet
    P = 800; HEAD = 56
    mi = Image.open(cfg['master']).convert('RGBA')
    bg = Image.new('RGBA', mi.size, (128, 128, 128, 255)); bg.alpha_composite(mi); mi = bg.convert('RGB')
    bx0, by0, bx1, by1 = cfg['crop']
    W0, H0 = mi.size
    cx0, cy0, cx1, cy1 = int(bx0 * W0), int(by0 * H0), int(bx1 * W0), int(by1 * H0)
    side = max(cx1 - cx0, cy1 - cy0); mx, my = (cx0 + cx1) // 2, (cy0 + cy1) // 2
    sq = (max(0, mx - side // 2), max(0, my - side // 2))
    mcrop = mi.crop((sq[0], sq[1], sq[0] + side, sq[1] + side)).resize((P, P), Image.LANCZOS)
    rcrop = Image.fromarray(raw[y0:y0 + w, x0:x0 + w]).resize((P, P), Image.LANCZOS)
    scrop = Image.fromarray(ship[y0:y0 + w, x0:x0 + w]).resize((P, P), Image.LANCZOS)
    gap = 12
    sheet = Image.new('RGB', (3 * P + 4 * gap, P + HEAD + gap), (30, 30, 30))
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 18)
    except OSError:
        font = ImageFont.load_default()
    labels = ['%s master %s (crop %d px square)' % (name, Path(cfg['master']).name, side),
              'Meshy raw paint, Lanczos 4K->%d, UV box (%.2f,%.2f) 15%%' % (N, x0 / N, y0 / N),
              'shipped base colour %d (installed GLB)  fine %.2f (median %.2f)  form %.2f'
              % (N, out['fine']['ratio'], out['fine']['robust'], out['form']['ratio'])]
    for k, (im, lb) in enumerate(zip((mcrop, rcrop, scrop), labels)):
        x = gap + k * (P + gap)
        sheet.paste(im, (x, HEAD))
        d.text((x, 8), lb, fill=(235, 235, 235), font=font)
    where = ('in region "%s"' % sys.argv[sys.argv.index('--region') + 1]) if '--region' in sys.argv else 'inside islands'
    note = 'window: raw fine-band energy max %s' % where
    if '--window' in sys.argv:
        note = 'window set by hand'
    d.text((gap + P + gap, 30), '%s; panels upscaled x%.1f' % (note, P / w),
           fill=(170, 170, 170), font=font)
    (A / 'rows').mkdir(exist_ok=True)
    sheet.save(A / 'rows' / f'{name}.png')
    json.dump(out, open(A / f'{name}_numbers.json', 'w'), indent=1)
    print(json.dumps(out))


main()
