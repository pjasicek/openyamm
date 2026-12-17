"""Paint out the dark blotches Meshy left on the wing membrane (the masters have none, references_hd/prop_wings/):
on the membrane (region mask R > 128), texels darker than 0.8 of the membrane's local mean (Gaussian, membrane only)
that form compact components of 12..8000 texels are replaced by that local mean colour with the texel's own fine
detail kept (ratio to its 3 px blur), feathered 2 px. Writes the fixed PNG and an overlay of what changed.
Only texels at least 8 px inside the wing charts count (the charts rasterised from the wings' LOD0 UVs in the GLB),
and thin diagonal components (filling under a quarter of their box) are left: those are rim shading, not blotches.
Usage: wing_spots.py <basecolor png> <region mask png> <glb> <out png> <overlay png> [ratio 0.8]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

src, maskf, glbf, out, overlay = sys.argv[1:6]
RATIO = float(sys.argv[6]) if len(sys.argv) > 6 else 0.8
img = np.asarray(Image.open(src).convert('RGB'), np.float64)
h, w = img.shape[:2]
m = np.asarray(Image.open(maskf).convert('RGBA').resize((w, h), Image.NEAREST))[..., 0] > 128
m = ndi.binary_erosion(m, iterations=3)   # keep off the bone edges
G = Glb(glbf)
wp = next(p for p in G.doc['meshes'][0]['primitives']
          if 'Wings' in G.doc['materials'][p['material']]['name'])
uv = G.accessor(wp['attributes']['TEXCOORD_0']) * [w, h]
tri = G.accessor(wp['indices']).reshape(-1, 3)
cov = Image.new('L', (w, h), 0)
dr = ImageDraw.Draw(cov)
for t in tri:
    dr.polygon([tuple(uv[k]) for k in t], fill=255)
inside = ndi.binary_erosion(np.asarray(cov) > 0, iterations=8)
m &= inside
luma = img @ [0.299, 0.587, 0.114]


def mean_on(a, sel, s):
    num = ndi.gaussian_filter(np.where(sel, a, 0.0), s)
    den = ndi.gaussian_filter(sel.astype(np.float64), s)
    return num / np.maximum(den, 1e-6)


local = mean_on(luma, m, 24)
dark = m & (luma < RATIO * local)
dark = ndi.binary_opening(dark, iterations=1)
lab, n = ndi.label(dark)
sizes = ndi.sum(np.ones_like(luma), lab, np.arange(1, n + 1))
keep = np.zeros(n + 1, bool)
objs = ndi.find_objects(lab)
for i, s in enumerate(sizes, 1):
    if not 12 <= s <= 8000:
        continue
    sl = objs[i - 1]
    bh, bw = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
    if max(bh, bw) > 6 * max(1, min(bh, bw)):   # long thin = a fold line or a bone shadow, not a blotch
        continue
    if s > 60 and s < 0.25 * bh * bw:   # a thin diagonal line
        continue
    keep[i] = True
spots = ndi.binary_dilation(keep[lab], iterations=3) & m
good = m & ~spots
fill = np.stack([mean_on(img[..., k], good, 10) for k in range(3)], -1)
blur3 = np.stack([ndi.gaussian_filter(img[..., k], 3) for k in range(3)], -1)
detail = np.clip(img / np.maximum(blur3, 1), 0.85, 1.15)
# inside a spot the detail is the blotch's own; take it from a texel 24 px to the side instead
detail = np.where(spots[..., None], np.roll(detail, 24, axis=1), detail)
wgt = np.clip(ndi.gaussian_filter(spots.astype(np.float64), 2) * 1.5, 0, 1)[..., None]
res = img * (1 - wgt) + fill * detail * wgt
Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(out)
ov = img.copy()
ov[spots] = ov[spots] * 0.3 + np.array([255, 0, 255]) * 0.7
Image.fromarray(ov.astype(np.uint8)).resize((1024, 1024)).save(overlay)
print('WING SPOTS', int(keep.sum()), 'blotches', int(spots.sum()), 'texels of', int(m.sum()), 'membrane')
