#!/usr/bin/env python3
"""T -> R phase, lane B1: colour touch-ups on a tier's 2K body paint, the last step of t2r_b1_paint.sh (after
l6_skin_smooth.py), from scripts/body_touch.json. Reads textures/rob_<t>_raw_graded.png, keeps it once as
rob_<t>_raw_graded_pretouch.png (t2r_b1_paint.sh moves that to work/before/ on its next run, so each run starts
from its own paint) and writes the touched image back to rob_<t>_raw_graded.png (l6_regions.py and l6_finalize.py
read it). A before/after crop of the touched texels goes to review/t2r/body_touch_<t>.png.

body_touch.json: {"<tier>": [{"op": "recolour", "where": <sel>, "target": {"rgb": [r, g, b]} or {"sample": <sel>},
"lum_match": m, "feather": px}]}: the selected texels take the target's chroma at their own luminance (linear),
the selection's median luminance moved towards the target's by the share m. The target is an sRGB triple or the
median of a sample selection.
<sel>: {"tier": t (whose graded paint the colour tests read; default this tier; another tier's
rob_<t>_raw_graded.png, same layout), "hue": [[lo, hi], ...], "sat": [lo, hi], "val": [lo, hi], "y": [lo, hi],
"and": <sel>, "not": <sel>}; all given tests hold. Lane B1 2026-12-12: Meshy's violet specks on the titan C's
bare stone shoulders and chest (tier A's paint, bare there too, is the skin classifier).
Usage: t2r_body_touch.py <family> <tier>"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

CREATURES = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CREATURES / 'claude_shared'))
import region_variants as RV  # noqa: E402

fam, tier = sys.argv[1], sys.argv[2]
P = CREATURES / f'rob_{fam}_claude'
T = P / 'textures'
cfg_path = P / 'scripts' / 'body_touch.json'
LUMA = np.array([0.2126, 0.7152, 0.0722])


def to_srgb(lin):
    return np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.clip(lin, 0, None) ** (1 / 2.4) - 0.055)


def paint(t):
    keep = T / f'rob_{t}_raw_graded_pretouch.png'
    src = keep if keep.exists() else T / f'rob_{t}_raw_graded.png'
    return np.asarray(Image.open(src).convert('RGB')).astype(np.float64) / 255


r = np.load(P / 'work' / 'raster2048.npz')
tri_id, bary = r['tri_id'], r['bary']
cov = tri_id >= 0
pos_y = np.zeros(tri_id.shape)
xyz = np.load(P / 'work' / 'uv_rob1.npz')['xyz']
pos_y[cov] = (xyz[tri_id[cov]][:, :, 1] * bary[cov]).sum(1)


def select(spec, col):
    img = col if spec.get('tier', tier) == tier else paint(spec['tier'])
    m = cov.copy()
    mx, mn = img.max(-1), img.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    if 'hue' in spec:
        rr, g, b = img[..., 0], img[..., 1], img[..., 2]
        d = np.maximum(mx - mn, 1e-9)
        h = np.where(mx == rr, ((g - b) / d) % 6, np.where(mx == g, (b - rr) / d + 2, (rr - g) / d + 4)) * 60
        hm = np.zeros_like(m)
        for lo, hi in spec['hue']:
            hm |= (h >= lo) & (h <= hi)
        m &= hm
    if 'sat' in spec:
        m &= (sat >= spec['sat'][0]) & (sat <= spec['sat'][1])
    if 'val' in spec:
        m &= (mx >= spec['val'][0]) & (mx <= spec['val'][1])
    if 'y' in spec:
        m &= (pos_y >= spec['y'][0]) & (pos_y <= spec['y'][1])
    if 'and' in spec:
        m &= select(spec['and'], col)
    if 'not' in spec:
        m &= ~select(spec['not'], col)
    return m


def main():
    ops = (json.load(open(cfg_path)) if cfg_path.exists() else {}).get(tier, [])
    if not ops:
        print('BODY TOUCH', fam, tier, 'none')
        return
    dst = T / f'rob_{tier}_raw_graded.png'
    keep = T / f'rob_{tier}_raw_graded_pretouch.png'
    if not keep.exists():
        shutil.copy2(dst, keep)
    before = paint(tier)
    col = before.copy()
    changed = np.zeros(cov.shape, bool)
    for op in ops:
        m = select(op['where'], col)
        lin = RV.srgb_to_linear(col)
        lum = lin @ LUMA
        if 'rgb' in op['target']:
            tgt = RV.srgb_to_linear(np.array(op['target']['rgb'], np.float64) / 255)
        else:
            tgt = np.median(lin[select(op['target']['sample'], col)], 0)
        tl = float(tgt @ LUMA)
        med = float(np.median(lum[m])) if m.any() else tl
        gain = (tl / max(med, 1e-6)) ** op.get('lum_match', 0.0)
        new = tgt[None, None, :] * (lum * gain / max(tl, 1e-6))[..., None]
        px = op.get('feather', 0)
        w = m.astype(np.float64)
        if px:
            w = np.where(ndimage.binary_dilation(m, iterations=max(1, int(px))) & cov,
                         np.maximum(ndimage.gaussian_filter(w, px), w * 0.5), 0)
        col = to_srgb(lin * (1 - w[..., None]) + new * w[..., None])
        changed |= w > 0.02
        print(f'BODY TOUCH {fam} {tier} recolour: {int(m.sum())} texels -> linear {np.round(tgt, 3).tolist()} '
              f'(median luminance {med:.3f}, gain {gain:.2f})')
    out = np.clip(col * 255 + 0.5, 0, 255).astype(np.uint8)
    Image.fromarray(out).save(dst)
    ys, xs = np.nonzero(changed)
    if len(xs):
        a = Image.fromarray(np.clip(before * 255 + 0.5, 0, 255).astype(np.uint8)).resize((1024, 1024))
        b = Image.fromarray(out).resize((1024, 1024))
        sheet = Image.new('RGB', (2056, 1024), (40, 40, 40))
        sheet.paste(a, (0, 0))
        sheet.paste(b, (1032, 0))
        o = P / 'review' / 't2r' / f'body_touch_{tier}.png'
        o.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(o)
        print('SHEET', o)
    print('WROTE', dst)


if __name__ == '__main__':
    main()
