#!/usr/bin/env python3
"""Tier A: clean the red smear on the white gambeson just above the sash (coordinator, 2026-12-11: "a red smear on
tier A's white gambeson, just above the sash on the figure's left flank"; it shows in A chest_q in v3 and e16 and
faintly left of the sash in A chest_f). Runs after polish_emblem.py on its output maps, before the gutter fill
(try_emblem.sh).

Where (red_on_chest.py, texel_positions.py, bind pose, +z front, angle round the y axis through z=-0.04, 0 = front,
+90 = the figure's left): the left flank, angle 25..90.5 above the sash (y from 1.168, from 1.135 over the gambeson
patch that lies on the sash's end at 60..90.5; up to 1.25), and the same band on the right flank (-84..-25, y
1.165..1.25), where chest_f shows the faint red. The side sash starts at +90.5 / -84 and is left alone.

What: the rendered albedo (base colour through the region ramps, as polish_emblem.py bakes it) is red there because
smear texels sit in the sash's region channel (G, the red ramp), in no region (raw pink base), or have dark red paint.
Smear = zone texels whose rendered red excess (R - max(G, B)) is over SEED, grown into those over GROW. Fix:
- the region mask: every 1024 texel of the smear (dilated 1) whose 2x2 base texels all lie in the zone goes to the
  gambeson channel alone (A = 255, the white ramp), as its neighbours;
- the base colour: light smear texels keep their red channel as the value (red paint over white keeps R, the
  quilting's dark channels and dots stay) times the clean gambeson's base chroma; dark texels (value under DARK of the
  clean gambeson round them) take the cloth of a clean patch nearby (per smear blob, the offset whose patch is all clean
  gambeson and closest in value to the blob's surroundings), so the quilting continues;
- repeated until the zone has no rendered red over SEED left (3 passes at most). The normal map is untouched.
Usage: clean_smear.py <glb> <out dir> [debug dir]   (edits <out dir>/gua_basecolor.png and gua_region_mask.png)"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
from polish_glb_images import read  # noqa: E402
from texel_positions import texel_positions  # noqa: E402

GLB, OUT = sys.argv[1], Path(sys.argv[2])
DBG = Path(sys.argv[3]) if len(sys.argv) > 3 else None
W = np.array([0.2126, 0.7152, 0.0722])
SEED, GROW, DARK = 18, 9, 0.8
CZ = -0.04
GAMBESON = 3                       # region channel of the white gambeson (ramp 3)


def lin(s):
    return np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)


def srgb(l):
    l = np.clip(l, 0, 1)
    return np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055)


def ramp(colors, t):
    c = np.array(colors, float)
    x = np.clip(t, 0, 1) * (len(c) - 1)
    i = np.minimum(x.astype(int), len(c) - 2)
    f = (x - i)[..., None]
    return c[i] * (1 - f) + c[i + 1] * f


def bake(base_l, mask4, ramps):
    lum = base_l @ W
    out = base_l.copy()
    for c, reg in enumerate(ramps):
        lo, hi = reg['range']
        out = out * (1 - mask4[..., c:c + 1]) + ramp(reg['colors'], (lum - lo) / (hi - lo)) * mask4[..., c:c + 1]
    return out


def upmask(m8, S):
    return np.stack([np.asarray(Image.fromarray(m8[..., k]).resize((S, S), Image.BILINEAR)) for k in range(4)],
                    -1).astype(float) / 255


doc, _ = read(GLB)
mat = next(m for m in doc['materials'] if m['name'] == 'Guard_A')
ramps = mat['extras']['openyamm_region_ramps']
base8 = np.asarray(Image.open(OUT / 'gua_basecolor.png').convert('RGB')).copy()
mask8 = np.asarray(Image.open(OUT / 'gua_region_mask.png').convert('RGBA')).copy()
S, M = base8.shape[0], mask8.shape[0]
f = S // M
pos = texel_positions(GLB, 'Guard_A', S)
cov = pos[..., 3] > 0
x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
ang = np.degrees(np.arctan2(x, z - CZ))
body = cov & (np.abs(x) < 0.3)
left = (ang >= 25) & (ang <= 90.5) & (y <= 1.25) & (y >= np.where(ang < 60, 1.168, 1.135))
right = (ang >= -84) & (ang <= -25) & (y <= 1.25) & (y >= 1.165)
zone = body & (left | right)


def rendered(b8, m8):
    return (srgb(bake(lin(b8.astype(float) / 255), upmask(m8, S), ramps)) * 255 + 0.5).astype(np.uint8)


def red_excess(r8):
    r = r8.astype(int)
    return r[..., 0] - np.maximum(r[..., 1], r[..., 2])


R0 = rendered(base8, mask8)
rx0 = red_excess(R0)
m4 = upmask(mask8, S)
clean = zone & (rx0 < GROW) & (m4[..., GAMBESON] > 0.9)
print('zone texels', int(zone.sum()), 'clean gambeson', int(clean.sum()),
      'rendered red excess in zone p50/p90/p99', np.percentile(rx0[zone], [50, 90, 99]).round(1),
      'clean p99', np.percentile(rx0[clean], 99).round(1))
cb = base8[clean].astype(float)
chroma = np.median(cb / np.maximum(cb[:, :1], 1), 0)          # clean gambeson base relative to its red channel
print('clean gambeson base chroma (rel. R)', chroma.round(3))
val = base8[..., 0].astype(float)
blk_all = zone.reshape(M, f, M, f).all((1, 3))              # 1024 texels wholly inside the zone
w_clean = ndimage.gaussian_filter(clean.astype(float), 10)
local_val = ndimage.gaussian_filter(np.where(clean, val, 0), 10) / np.maximum(w_clean, 1e-6)

done = np.zeros((S, S), bool)
stats = []
for it in range(3):
    R = rendered(base8, mask8)
    rx = red_excess(R)
    seed = zone & (rx > SEED)
    if it and not seed.any():
        break
    grow = zone & (rx > GROW)
    lab, n = ndimage.label(grow | seed)
    keep = np.unique(lab[seed]); keep = keep[keep > 0]
    smear = np.isin(lab, keep) & ~done
    smear = ndimage.binary_dilation(smear, iterations=1) & zone
    # region mask: 1024 texels of the smear whose 2x2 base texels all lie in the zone -> gambeson only
    blk = smear.reshape(M, f, M, f).any((1, 3)) & blk_all
    mask8[blk] = (0, 0, 0, 255)
    # base colour: light texels keep R as their value, dark ones clone a clean patch nearby
    dark = smear & (val < DARK * local_val)
    light = smear & ~dark
    nb = np.clip(val[light][:, None] * chroma[None, :], 0, 255)
    base8[light] = (nb + 0.5).astype(np.uint8)
    dl, dn = ndimage.label(ndimage.binary_dilation(dark, iterations=1) & zone)
    cloned = 0
    for k, sl in enumerate(ndimage.find_objects(dl), 1):
        comp = dl == k
        ys_, xs_ = np.nonzero(comp)
        ring = ndimage.binary_dilation(comp, iterations=3) & ~comp & clean
        target = val[ring].mean() if ring.any() else val[clean].mean()
        best = None
        for s in range(6, 40, 2):
            for dy, dx in ((0, s), (0, -s), (s, 0), (-s, 0), (s, s), (-s, s), (s, -s), (-s, -s)):
                sy, sx = ys_ + dy, xs_ + dx
                if sy.min() < 0 or sx.min() < 0 or sy.max() >= S or sx.max() >= S:
                    continue
                if not clean[sy, sx].all():
                    continue
                score = abs(val[sy, sx].mean() - target)
                if best is None or score < best[0]:
                    best = (score, dy, dx)
            if best is not None and s >= 12:
                break
        if best is None:
            # no clean patch of the same shape: neutralise like the light texels, lifted to the surroundings
            nb = np.clip(np.full((len(ys_), 1), target) * chroma[None, :], 0, 255)
            base8[ys_, xs_] = (nb + 0.5).astype(np.uint8)
            continue
        _, dy, dx = best
        base8[ys_, xs_] = base8[ys_ + dy, xs_ + dx]
        inside = blk_all[ys_ // f, xs_ // f]
        mask8[ys_[inside] // f, xs_[inside] // f] = (0, 0, 0, 255)
        cloned += 1
    done |= smear
    stats.append(dict(pass_=it, seed=int(seed.sum()), smear=int(smear.sum()), mask_texels=int(blk.sum()),
                      light=int(light.sum()), dark=int(dark.sum()), dark_blobs=int(dn), cloned=cloned))
    print(stats[-1])

R1 = rendered(base8, mask8)
rx1 = red_excess(R1)
res = dict(zone=int(zone.sum()), changed_base=int((base8 != np.asarray(Image.open(OUT / 'gua_basecolor.png')
                                                                         .convert('RGB'))).any(-1).sum()),
           rendered_red_over_seed_before=int((zone & (rx0 > SEED)).sum()),
           rendered_red_over_seed_after=int((zone & (rx1 > SEED)).sum()),
           zone_red_excess_p99_before=float(np.percentile(rx0[zone], 99)),
           zone_red_excess_p99_after=float(np.percentile(rx1[zone], 99)), passes=stats)
print(json.dumps(res))
if DBG:
    DBG.mkdir(parents=True, exist_ok=True)
    Image.fromarray(R0).save(DBG / 'rendered_before_a.png')
    Image.fromarray(R1).save(DBG / 'rendered_after_a.png')
    zm = np.zeros((S, S, 3), np.uint8); zm[zone] = (80, 80, 80); zm[done] = (0, 255, 0)
    Image.fromarray(zm).save(DBG / 'smear_zone_a.png')
Image.fromarray(base8).save(OUT / 'gua_basecolor.png')
Image.fromarray(mask8, 'RGBA').save(OUT / 'gua_region_mask.png')
rep = OUT / 'report.json'
if rep.exists():
    r = json.loads(rep.read_text())
    r['a_smear'] = res
    rep.write_text(json.dumps(r, indent=1))
