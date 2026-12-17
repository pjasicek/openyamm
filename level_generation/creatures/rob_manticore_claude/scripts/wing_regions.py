"""Manticore wing tiers (TIERS.md: A tan, B red, C white membrane on red bones): one wing paint (A) recoloured per
tier through a region mask built from the geometry (wing_thickness.py): channel R = membrane, G = bones (triangles
thicker than <thr> mm, dilated a little, soft edge). Ramps: tier A reproduces its own paint (fit to itself); B and C
take the colours of Maestro's frames for each class (xm1098 red wings, xm1099 white membrane and red bones) by
luminance quantile at the paint's own luminance.
Usage: wing_regions.py <thickness npz> <A wing basecolor> <thr mm> <out mask> <out ramps json> <preview prefix>
       [native B dir] [native C dir]"""
import colorsys
import glob
import json
import os
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), 'claude_shared'))
import region_variants as RV  # noqa: E402

npz, a_png, thr, out_mask, out_json, preview = sys.argv[1:7]
nat_b = sys.argv[7] if len(sys.argv) > 7 else None
nat_c = sys.argv[8] if len(sys.argv) > 8 else None
thr = float(thr) / 1000
BONE_SHARE = 0.3
S = 2048
z = np.load(npz)
UV, tri, thick = z['UV'], z['tri'], np.nan_to_num(z['thick'], nan=0.0)
ft = np.median(thick[tri], axis=1)
lab = Image.new('L', (S, S), 0)
draw = ImageDraw.Draw(lab)
for f, t in zip(tri, ft):
    draw.polygon([(float(UV[i, 0] * S), float(UV[i, 1] * S)) for i in f], fill=2 if t > thr else 1)
lab = np.asarray(lab)
island = lab > 0
# whole UV charts: a chart whose texels are mostly on thick triangles is a bone chart (the bones are their own long
# charts); thick texels inside membrane charts (the bone edges they border) stay membrane
charts, nch = ndimage.label(island)
share = ndimage.mean((lab == 2).astype(np.float64), charts, index=np.arange(1, nch + 1))
area = ndimage.sum(np.ones_like(charts), charts, index=np.arange(1, nch + 1)) / float(S * S)
# the membrane panels are the large charts; the finger bones are long thin charts (some too thin to measure)
bone_ids = np.where((share > BONE_SHARE) | (area < 0.015))[0] + 1
bones = np.isin(charts, bone_ids)
print("CHARTS", nch, "bone charts", len(bone_ids))
membrane = island & ~bones
_, (iy, ix) = ndimage.distance_transform_edt(~island, return_indices=True)
weights = []
for r in (membrane, bones):
    rp = np.where(island, r, r[iy, ix]).astype(np.float64)      # pad the class first, then soften
    weights.append(np.clip(ndimage.gaussian_filter(rp, 1.5), 0, 1))
print('TEXELS membrane', int(membrane.sum()), 'bones', int(bones.sum()))
base = RV.load_srgb(a_png, S)
LUMA = np.array([0.2126, 0.7152, 0.0722])
lum = RV.srgb_to_linear(base) @ LUMA


def native_classes(folder):
    px = []
    for f in sorted(glob.glob(os.path.join(folder, '*.png'))):
        a = np.asarray(Image.open(f).convert('RGBA'), np.float64) / 255
        px.append(a[a[..., 3] > 0.5][:, :3])
    return np.concatenate(px)


def quantile_target(region, cols):
    """Maestro's colour at the same luminance quantile (his tone and brightness, the paint's order of light and
    dark); 32 bins of the sorted native pixels, interpolated."""
    cl = RV.srgb_to_linear(cols)
    nl = cl @ LUMA
    order = np.argsort(nl)
    bins = np.array_split(order, 32)
    cb = np.array([cl[b].mean(0) for b in bins])
    q = np.argsort(np.argsort(lum[region])) / max(region.sum() - 1, 1)
    x = q * 31
    i0 = np.minimum(np.floor(x).astype(int), 30)
    f = (x - i0)[:, None]
    lin = np.clip(cb[i0] * (1 - f) + cb[i0 + 1] * f, 0, 1)
    return np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)


targets = {'ma_a': base}
for tier, folder in (('ma_b', nat_b), ('ma_c', nat_c)):
    if not folder:
        continue
    px = native_classes(folder)
    hsv = np.array([colorsys.rgb_to_hsv(*c) for c in px])
    H, Sat, V = hsv[:, 0] * 360, hsv[:, 1], hsv[:, 2]
    red = ((H < 20) | (H > 340)) & (Sat > 0.5) & (V > 0.2)
    pale = (Sat < 0.25) & (V > 0.55)
    tgt = base.copy()
    if tier == 'ma_b':
        tgt[membrane] = quantile_target(membrane, px[red])
        tgt[bones] = quantile_target(bones, px[red])
    else:
        tgt[membrane] = quantile_target(membrane, px[pale])
        tgt[bones] = quantile_target(bones, px[red])
    print('NATIVE', tier, 'red', int(red.sum()), 'pale', int(pale.sum()))
    targets[tier] = tgt
ramps, report = [], {}
per_tier = {t: [] for t in targets}
for k, w in enumerate(weights):
    rk, rep = RV.fit_ramps(base, targets, w * island)      # fit on the islands only
    for t in targets:
        per_tier[t].append(rk[t])
    report[f'region{k}'] = rep
print('FIT', json.dumps(report))
RV.write_mask(weights, out_mask, 1024)
json.dump({'mask': out_mask, 'ramps': per_tier, 'fit': report, 'threshold_mm': thr * 1000}, open(out_json, 'w'),
          indent=1)
for t, rl in per_tier.items():
    pv = base.copy()
    for k, w in enumerate(weights):
        lo, hi = rl[k]['range']
        x = np.clip((lum - lo) / (hi - lo), 0, 1) * 15
        i0 = np.minimum(np.floor(x).astype(int), 14)
        f = x - i0
        C = np.array(rl[k]['colors'])
        lin = C[i0] * (1 - f[..., None]) + C[i0 + 1] * f[..., None]
        srgb = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.maximum(lin, 0) ** (1 / 2.4) - 0.055)
        pv = pv * (1 - w[..., None]) + srgb * w[..., None]
    Image.fromarray((np.clip(pv, 0, 1) * 255).astype(np.uint8)).resize((1024, 1024)).save(f'{preview}_{t}.png')
lv = np.zeros((S, S, 3), np.uint8)
lv[membrane] = (200, 170, 120)
lv[bones] = (120, 30, 30)
Image.fromarray(lv).resize((1024, 1024)).save(f'{preview}_regions.png')
print('WROTE', out_mask, out_json)
