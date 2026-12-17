#!/usr/bin/env python3
"""Lane B3 (T2R): region mask and per-skin ramps of one texture set from its new graded paint, for families whose
regions follow the mesh (carried base mask, triangle sets) as well as the paint's colours, and whose other skins are
ramps on the same paint (CLAUDE_CREATURE_TEXTURES.md: one shared texture set, a region mask, per-skin ramps).
The output files are those of rise_of_baa/scripts/l6_regions.py, so l6_finalize.py and l6_add_tiers.py use them:
textures/<prefix>_region_mask.png (1024 RGBA), textures/rob_<skin>_ramps.json per skin ({"tier", "ramps", "report"}),
textures/rob_<skin>_preview.png per skin (the shader's mix at the paint's size).

Config (project-relative JSON):
{"layout": "work/uv_rob1.npz", "paint": "textures/rob_a_raw_graded.png", "mask_out": "textures/rob_a_region_mask.png",
 "ramps_out": "textures/rob_{skin}_ramps.json", "preview_out": "textures/rob_{skin}_preview.png",
 "raster": "work/raster2048.npz", "skins": ["a", "b", "c"],
 "regions": [{"name": "...",
              "carry": ["work/approved_region_mask.png", <channel>, <threshold>],   (optional selectors, AND-ed)
              "carry_below": [<png>, <channel>, <threshold>],                     the complement of carry
              "tri": ["work/x.npz", "<key>", <value or [values]>],                  per layout triangle
              "hue": [[lo, hi], ...], "sat": [lo, hi], "val": [lo, hi], "y": [lo, hi],
              "ny": [lo, hi],                                                      triangle normal's up component
              "not_hue": [[lo, hi], ...],
              "any": [{selectors}, {selectors}],                                   OR of selector sets
              "open": 1, "close": 2,
              "<skin>": {"identity": true} | {"mid": "#rrggbb", "contrast": k, "lift": l}
                        | {"hue_to": deg, "sat": k, "val": k}}]}
Regions are taken in order (a texel goes to the first region that selects it). Skin rules:
- identity: the paint as it is.
- mid (rise_of_baa T spec semantics, xeen_tiers_claude/xeen_tiers.py): every texel becomes mid scaled by
  lift + (1 - lift) * (luminance / region mean luminance) ** contrast, so the region averages to mid.
- hue_to: the region's median hue moves to deg (every texel shifted by the same angle), saturation and value scaled,
  then the texel's own luminance restored.
Usage: b3_regions.py <family> <config json, project-relative>"""
import colorsys
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

CREATURES = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CREATURES / 'claude_shared'))
import region_variants as RV  # noqa: E402

family, cfg_rel = sys.argv[1:3]
HERE = CREATURES / f'rob_{family}_claude'
cfg = json.load(open(HERE / cfg_rel))
col = RV.load_srgb(HERE / cfg['paint'])
S = col.shape[0]
r = np.load(HERE / cfg['raster'])
tri_id, bary = r['tri_id'], r['bary']
assert tri_id.shape[0] == S, 'raster size differs from the paint'
cov = tri_id >= 0
layout = np.load(HERE / cfg['layout'])
pos = np.zeros((S, S, 3))
pos[cov] = (layout['xyz'][tri_id[cov]] * bary[cov][:, :, None]).sum(1)
_xyz = layout['xyz']
_n = np.cross(_xyz[:, 1] - _xyz[:, 0], _xyz[:, 2] - _xyz[:, 0])
tri_ny = _n[:, 1] / np.maximum(np.linalg.norm(_n, axis=1), 1e-12)
hsv = np.asarray(Image.fromarray((col * 255).round().astype(np.uint8)).convert('HSV'), np.float64)
H, Sa, V = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
lum = RV.luminance(col)
lin = RV.srgb_to_linear(col)


def encode(v):
    return np.where(v <= 0.0031308, v * 12.92, 1.055 * np.clip(v, 0, None) ** (1 / 2.4) - 0.055)


def hue_in(h, ranges):
    out = np.zeros(h.shape, bool)
    for lo, hi in ranges:
        out |= (h >= lo) & (h <= hi)
    return out


def select(reg):
    sel = cov.copy()
    if 'any' in reg:      # a list of selector sets, OR-ed (each opened/closed by its own settings), then AND-ed below
        alt = np.zeros_like(sel)
        for sub in reg['any']:
            alt |= select(sub)
        sel &= alt
    if 'carry' in reg:
        path, ch, thr = reg['carry']
        m = Image.open(HERE / path).convert('RGBA').split()[ch]
        if m.size != (S, S):
            m = m.resize((S, S), Image.BILINEAR)
        sel &= np.asarray(m, np.float64) / 255 > thr
    if 'carry_below' in reg:      # the complement: texels whose carried channel is at most the threshold
        path, ch, thr = reg['carry_below']
        m = Image.open(HERE / path).convert('RGBA').split()[ch]
        if m.size != (S, S):
            m = m.resize((S, S), Image.BILINEAR)
        sel &= np.asarray(m, np.float64) / 255 <= thr
    if 'tri' in reg:
        path, key, val = reg['tri']
        arr = np.load(HERE / path)[key]
        vals = val if isinstance(val, list) else [val]
        sel &= cov & np.isin(arr[np.maximum(tri_id, 0)], vals)
    if 'y' in reg:
        sel &= (pos[..., 1] >= reg['y'][0]) & (pos[..., 1] <= reg['y'][1])
    if 'ny' in reg:      # the triangle's bind-pose normal's y (up) component
        sel &= (tri_ny[np.maximum(tri_id, 0)] >= reg['ny'][0]) & (tri_ny[np.maximum(tri_id, 0)] <= reg['ny'][1])
    if 'hue' in reg:
        sel &= hue_in(H, reg['hue'])
    if 'not_hue' in reg:
        sel &= ~hue_in(H, reg['not_hue'])
    if 'sat' in reg:
        sel &= (Sa >= reg['sat'][0]) & (Sa <= reg['sat'][1])
    if 'val' in reg:
        sel &= (V >= reg['val'][0]) & (V <= reg['val'][1])
    if reg.get('open', 1):
        sel = ndimage.binary_opening(sel, iterations=reg.get('open', 1))
    if reg.get('close', 2):
        sel = ndimage.binary_closing(sel, iterations=reg.get('close', 2))
    return sel & cov


def hex_lin(text):
    rgb = np.array([int(text[i:i + 2], 16) for i in (1, 3, 5)], np.float64) / 255
    return RV.srgb_to_linear(rgb)


def skin_target(rule, core):
    """sRGB target image of the region for one skin (only the core texels matter to the fit)."""
    if rule.get('identity'):
        return col, {}
    if 'mid' in rule:
        mid = hex_lin(rule['mid'])
        ref = max(float(lum[core].mean()), 1e-5)
        k = rule.get('lift', 0.0) + (1 - rule.get('lift', 0.0)) * (np.maximum(lum, 0) / ref) ** rule.get('contrast', 1)
        out = np.clip(mid[None, None, :] * k[..., None], 0, 1)
        return encode(out), {'ref_lum': round(ref, 5)}
    if 'hue_to' in rule:
        med = float(np.median(H[core]))
        shift = 0.0 if rule['hue_to'] is None else (rule['hue_to'] - med) / 360     # null: keep the hues
        out = col.copy()
        pix = col[core]
        res = np.empty_like(pix)
        for i, (rr, gg, bb) in enumerate(pix):
            h, s, v = colorsys.rgb_to_hsv(rr, gg, bb)
            res[i] = colorsys.hsv_to_rgb((h + shift) % 1.0, min(1.0, s * rule.get('sat', 1.0)),
                                         min(1.0, v * rule.get('val', 1.0)))
        rl = RV.srgb_to_linear(res)
        want = lum[core] * rule.get('val', 1.0) ** 2.2
        have = np.maximum(rl @ RV.LUMA, 1e-6)
        out[core] = encode(np.clip(rl * (want / have)[:, None], 0, 1))
        return out, {'median_hue_from': round(med, 1)}
    raise ValueError(f'unknown skin rule {rule}')


skins = cfg['skins']
weights, ramps, report = [], {s: [] for s in skins}, []
taken = np.zeros((S, S), bool)
for reg in cfg['regions']:
    sel = select(reg) & ~taken
    taken |= sel
    w = ndimage.gaussian_filter(sel.astype(np.float64), 0.7) * cov
    w[sel] = 1.0
    core = w >= 0.9
    targets, notes = {}, {}
    for s in skins:
        targets[s], notes[s] = skin_target(reg.get(s, {'identity': True}), core)
    fitted, err = RV.fit_ramps(col, targets, w)
    for s in skins:
        ramps[s].append(fitted[s])
    weights.append(w)
    mean_hex = {}
    for s in skins:
        m = RV.srgb_to_linear(targets[s][core]).mean(0)
        mean_hex[s] = '#' + ''.join(f'{int(round(float(encode(np.array(c)) * 255))):02x}' for c in m)
    report.append({'name': reg['name'], 'texels': int(sel.sum()),
                   'share_of_atlas_pct': round(100 * sel.sum() / cov.sum(), 2), 'fit': err, 'mean_srgb': mean_hex,
                   'notes': notes})
    print(reg['name'], json.dumps(report[-1]))
if len(weights) > 4:
    raise SystemExit('more than four regions')

_, (pad_y, pad_x) = ndimage.distance_transform_edt(~cov, return_indices=True)
RV.write_mask([w[pad_y, pad_x] for w in weights], HERE / cfg['mask_out'], 1024)
for s in skins:
    json.dump({'tier': s, 'ramps': ramps[s], 'report': report}, open(HERE / cfg['ramps_out'].format(skin=s), 'w'),
              indent=1)
    out = lin.copy()
    for w, ramp in zip(weights, ramps[s]):
        lo, hi = ramp['range']
        t = np.clip((lum - lo) / (hi - lo), 0, 1)
        i0, f = RV._hat_weights(t)
        stops = np.asarray(ramp['colors'])
        rc = stops[i0] * (1 - f[..., None]) + stops[i0 + 1] * f[..., None]
        out = out * (1 - w[..., None]) + rc * w[..., None]
    Image.fromarray(np.clip(encode(out) * 255 + 0.5, 0, 255).astype(np.uint8)).save(
        HERE / cfg['preview_out'].format(skin=s))
print('WROTE', HERE / cfg['mask_out'], [cfg['ramps_out'].format(skin=s) for s in skins])
