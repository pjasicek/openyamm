"""Tier B (Plague Eye, xm1014) = tier C's paint through a region mask and ramps (TIERS.md, CLAUDE_CREATURE_TEXTURES.md).
Regions on C's graded base colour, by UV raster of the skinned export (triangle -> tentacle or not) and colour class:
  R skin (brain, tentacles, stalks, mouth), G the tentacle tips (C's violet and yellow), B the main iris (C's magenta).
Eye whites, the stalk eyes' grey irises and the teeth stay out of the mask. Ramps: per region, the chromaticity of
Maestro's B pixels (xm1014 standing frames, same class) by luminance quantile, applied at C's own linear luminance, so
the paint keeps its detail and takes B's orange; fitted with region_variants.fit_ramps.
Usage: eye_tier_b.py <skinned glb> <C basecolor png> <native stand dir> <out mask png> <out json> <preview png>"""
import colorsys
import glob
import json
import os
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
HERE = os.path.dirname(os.path.abspath(__file__))
CS = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'claude_shared')
sys.path.insert(0, HERE)
sys.path.insert(0, CS)
from glb import Glb  # noqa: E402
import region_variants as RV  # noqa: E402

skinned, c_png, native_dir, out_mask, out_json, preview = sys.argv[1:7]
S = 2048
G = Glb(skinned)
d = G.doc
names = [n.get('name') for n in d['nodes']]
joints = [names[j] for j in d['skins'][0]['joints']]
node = next(n for n in d['nodes'] if 'mesh' in n and 'skin' in n)
p = d['meshes'][node['mesh']]['primitives'][0]
uv = G.accessor(p['attributes']['TEXCOORD_0'])
J = G.accessor(p['attributes']['JOINTS_0'])
W = G.accessor(p['attributes']['WEIGHTS_0'])
tri = G.accessor(p['indices']).reshape(-1, 3)
is_tent = np.array([n.startswith('Tent') for n in joints])
vt = (W * is_tent[J]).sum(1)
ftent = vt[tri].mean(1) > 0.5
# position along the tentacle (0 root .. 1 tip) from the chain weights: bone b of NB covers ((b + 0.5) / NB)
seg = np.array([int(n.split('_')[1]) if n.startswith('Tent') else 0 for n in joints])
NB = seg.max()
vpos = (W * np.where(seg[J] > 0, (seg[J] - 0.5) / NB, 0.0)).sum(1) / np.maximum(vt, 1e-6)
fpos = vpos[tri].mean(1)
# triangle raster in UV space: 1 = tentacle, 2 = other; tip = position along the tentacle x 250
lab = Image.new('L', (S, S), 0)
tpos = Image.new('L', (S, S), 0)
draw = ImageDraw.Draw(lab)
drawp = ImageDraw.Draw(tpos)
for f, t, q in zip(tri, ftent, fpos):
    pts = [(float(uv[i, 0] * S), float(uv[i, 1] * S)) for i in f]
    draw.polygon(pts, fill=1 if t else 2)
    if t:
        drawp.polygon(pts, fill=int(round(q * 250)))
lab = np.asarray(lab)
tpos = np.asarray(tpos) / 250.0
island = lab > 0

base = RV.load_srgb(c_png, S)
hsv = np.asarray(Image.fromarray((base * 255).astype(np.uint8)).convert('HSV'), np.float64) / 255.0
h, s, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
white = (s < 0.22) & (v > 0.45)
teeth = (lab == 2) & (h > 30) & (h < 70) & (s < 0.6) & (v > 0.5)
violet = (h > 250) & (h < 345) & (s > 0.3)
yellow = (h > 35) & (h < 70) & (s > 0.5)
# the tips: the last 30 % of each tentacle (B's orange tips), plus any violet or yellow C paints nearer the root
tips = (lab == 1) & ((tpos >= 0.7) | violet | yellow)
iris = (lab == 2) & violet & (s > 0.35)
skin = island & ~white & ~teeth & ~tips & ~iris
regions = [skin, tips, iris]
# pad every channel into the gutters from the nearest island texel (mip levels and bilinear reads stay in region)
_, (iy, ix) = ndimage.distance_transform_edt(~island, return_indices=True)
weights = []
for r in regions:
    rp = np.where(island, r, r[iy, ix]).astype(np.float64)      # pad the class first, then soften
    w = ndimage.gaussian_filter(rp, 1.0)
    weights.append(np.clip(w, 0, 1))
print('TEXELS skin', int(skin.sum()), 'tips', int(tips.sum()), 'iris', int(iris.sum()), 'white', int(white.sum()),
      'teeth', int(teeth.sum()))

# Maestro's B pixels per class
px = []
for f in sorted(glob.glob(os.path.join(native_dir, '*.png'))):
    a = np.asarray(Image.open(f).convert('RGBA'), np.float64) / 255
    px.append(a[a[..., 3] > 0.5][:, :3])
px = np.concatenate(px)
nh = np.array([colorsys.rgb_to_hsv(*c) for c in px])
nH, nS, nV = nh[:, 0] * 360, nh[:, 1], nh[:, 2]
classes = [(nH > 8) & (nH < 36) & (nS > 0.25) & (nS < 0.75) & (nV > 0.2),
           (nH > 25) & (nH < 52) & (nS > 0.75) & (nV > 0.45),
           (nH < 22) & (nS > 0.6) & (nV > 0.7)]
LUMA = np.array([0.2126, 0.7152, 0.0722])
lum_c = RV.srgb_to_linear(base) @ LUMA
target = base.copy()
for k, (r, cl) in enumerate(zip(regions, classes)):
    cols = RV.srgb_to_linear(px[cl])
    print('NATIVE class', k, 'pixels', int(cl.sum()))
    if cl.sum() < 20:
        raise SystemExit(f'too few native pixels for region {k}')
    nl = cols @ LUMA
    order = np.argsort(nl)
    chroma = cols[order] / np.maximum(nl[order, None], 1e-4)
    # smooth the chromaticity along the quantiles (16 bins)
    bins = np.array_split(np.arange(len(order)), 16)
    cb = np.array([chroma[b].mean(0) for b in bins])
    q = np.argsort(np.argsort(lum_c[r])) / max(r.sum() - 1, 1)
    ch = cb[np.minimum((q * 16).astype(int), 15)]
    lin = np.clip(lum_c[r][:, None] * ch, 0, 1)
    target[r] = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)
ramps, report = [], {}
for k, w in enumerate(weights):
    rk, rep = RV.fit_ramps(base, {'b': target}, w * island)      # fit on the islands only
    ramps.append(rk['b'])
    report[f'region{k}'] = rep
print('FIT', json.dumps(report))
RV.write_mask(weights, out_mask, 1024)
json.dump({'mask': out_mask, 'ramps': ramps, 'fit': report,
           'native': 'xm1014 standing frames (Maestro), chromaticity by luminance quantile'},
          open(out_json, 'w'), indent=1)
# preview: what the shader gives (mix(colour, ramp(lum), mask)) at 1K
pv = base.copy()
for k, w in enumerate(weights):
    lo, hi = ramps[k]['range']
    t = np.clip((lum_c - lo) / (hi - lo), 0, 1) * 15
    i0 = np.minimum(np.floor(t).astype(int), 14)
    f = t - i0
    C = np.array(ramps[k]['colors'])
    lin = C[i0] * (1 - f[..., None]) + C[i0 + 1] * f[..., None]
    srgb = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.maximum(lin, 0) ** (1 / 2.4) - 0.055)
    pv = pv * (1 - w[..., None]) + srgb * w[..., None]
Image.fromarray((np.clip(pv, 0, 1) * 255).astype(np.uint8)).resize((1024, 1024)).save(preview)
print('WROTE', out_mask, out_json, preview)
