#!/usr/bin/env python3
"""Lane L6: torso and leg luminance of Maestro's stand frames against our viewer shots (coordinator, 2026-12-11, from
L7: Meshy's raw metal comes out near-white; grade to a ratio of about 0.9-1.1). Same measure as
rob_crusader_claude/scripts/value_vs_maestro.py: mean sRGB luminance in rows 25-95 % of the figure box; Maestro's
mask from alpha, ours from pixels away from the viewer background; contrast p90 - p10.
Shots: review/shots/vm_<t>_{front,quarter,right,rear,back}.png (l6_shots.sh). Frames: rise_of_baa/native/<id>/stand/.
Usage: l6_value.py <family> <tier> <maestro id>"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

CREATURES = Path(__file__).resolve().parents[2]
family, T, MID = sys.argv[1:4]
HERE = CREATURES / f'rob_{family}_claude'
VIEWS = [('0', 'front'), ('1', 'quarter'), ('2', 'right'), ('3', 'rear'), ('4', 'back')]


def lum_of(rgb):
    return rgb[..., 0] * 0.2126 + rgb[..., 1] * 0.7152 + rgb[..., 2] * 0.0722


def band(lum, mask):
    rows = np.flatnonzero(mask.any(1))
    top, bot = rows.min(), rows.max()
    h = bot - top
    sel = np.zeros_like(mask)
    sel[int(top + 0.25 * h):int(top + 0.95 * h)] = True
    v = lum[mask & sel]
    return float(v.mean()), float(np.percentile(v, 90) - np.percentile(v, 10))


rows = []
for vi, shot in VIEWS:
    o_path = HERE / 'review' / 'shots' / f'vm_{T}_{shot}.png'
    m_path = CREATURES / 'rise_of_baa' / 'native' / MID / 'stand' / f'{MID}sa{vi}.png'
    if not o_path.exists() or not m_path.exists():
        continue
    m = np.asarray(Image.open(m_path).convert('RGBA'), np.float64)
    o = np.asarray(Image.open(o_path).convert('RGB'), np.float64)
    bg = np.median(o[:40, :40].reshape(-1, 3), 0)
    om = np.abs(o - bg).sum(-1) > 18
    om[int(o.shape[0] * 0.92):] = False
    mm, mc = band(lum_of(m[..., :3]), m[..., 3] > 128)
    ol, oc = band(lum_of(o), om)
    rows.append({'view': shot, 'maestro': round(mm, 1), 'maestro_contrast': round(mc, 1), 'ours': round(ol, 1),
                 'ours_contrast': round(oc, 1), 'ratio': round(mm / ol, 3)})
    print(f'{shot:8s} maestro {mm:5.1f} (p90-p10 {mc:5.1f}) | ours {ol:5.1f} (p90-p10 {oc:5.1f}) | ratio {mm / ol:.2f}')
ratio = float(np.mean([r['ratio'] for r in rows]))
print(f'VALUE {family} {T} vs {MID}: mean ratio maestro/ours {ratio:.2f}')
out = HERE / 'review' / f'value_{T}.json'
out.write_text(json.dumps({'maestro': MID, 'views': rows, 'mean_ratio': round(ratio, 3)}, indent=1))
