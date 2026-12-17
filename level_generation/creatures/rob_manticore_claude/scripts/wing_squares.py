"""Paint out the dark squares Meshy left beside the wing bones (flat brown patches that read as holes; the masters have
none): they are the texels whose roughness (metal_rough G) is well above the membrane's local level (squares ~150,
membrane ~130, bones ~113) while the colour is dark. Those texels, grown 3 px, take the membrane's local mean colour
(from bright membrane texels only) with their neighbours' fine detail, and the membrane's local roughness.
Usage: wing_squares.py <basecolor png> <metal_rough png> <glb> <out basecolor> <out metal_rough> <overlay png>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

bc_f, mr_f, glbf, out_bc, out_mr, overlay = sys.argv[1:7]
img = np.asarray(Image.open(bc_f).convert('RGB'), np.float64)
h, w = img.shape[:2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
Gl = Glb(glbf)
wp = next(p for p in Gl.doc['meshes'][0]['primitives'] if 'Wings' in Gl.doc['materials'][p['material']]['name'])
uv = Gl.accessor(wp['attributes']['TEXCOORD_0']) * [w, h]
cov = Image.new('L', (w, h), 0)
dr = ImageDraw.Draw(cov)
for t in Gl.accessor(wp['indices']).reshape(-1, 3):
    dr.polygon([tuple(uv[k]) for k in t], fill=255)
inside = ndi.binary_erosion(np.asarray(cov) > 0, iterations=6)
mr_img = Image.open(mr_f).convert('RGB')
mr_size = mr_img.size
mr = np.asarray(mr_img.resize((w, h), Image.BILINEAR), np.float64)
luma = img @ [0.299, 0.587, 0.114]
G = mr[..., 1]


def mean_on(a, sel, s):
    num = ndi.gaussian_filter(np.where(sel, a, 0.0), s)
    den = ndi.gaussian_filter(sel.astype(np.float64), s)
    return num / np.maximum(den, 1e-6)


bright = luma > 0.8 * ndi.maximum_filter(ndi.gaussian_filter(luma, 8), 61)
membrane = bright & (np.abs(G - np.median(G[bright])) < 12)
lg = mean_on(G, membrane, 30)
ll = mean_on(luma, membrane, 30)
cand = (G > lg + 10) & (luma < 0.75 * ll) & inside
raw = cand   # (kept for the record: the automatic candidates)
# the two squares found on the 2048 map (texel_faces.py: both on the membrane faces near x -0.7, y 1.4): a box each;
# an automatic search also caught slivers along every bone and chart edge
BOXES = [(1240, 200, 1380, 350), (210, 1250, 360, 1390)]
box = np.zeros_like(raw)
for x0, y0, x1, y1 in BOXES:
    box[y0:y1, x0:x1] = True
G8 = (G > lg + 8) & (luma < 0.8 * ll) & box
sq = ndi.binary_dilation(ndi.binary_opening(G8, iterations=1), iterations=3) & box
keep = np.array([0] * (len(BOXES) + 1))
good = membrane & ~sq
fill = np.stack([mean_on(img[..., k], good, 12) for k in range(3)], -1)
blur3 = np.stack([ndi.gaussian_filter(img[..., k], 3) for k in range(3)], -1)
detail = np.clip(img / np.maximum(blur3, 1), 0.85, 1.15)
detail = np.where(sq[..., None], np.roll(detail, 40, axis=1), detail)
wgt = np.clip(ndi.gaussian_filter(sq.astype(np.float64), 2) * 1.5, 0, 1)[..., None]
res = img * (1 - wgt) + fill * detail * wgt
Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(out_bc)
mr2 = mr.copy()
mr2[..., 1] = mr[..., 1] * (1 - wgt[..., 0]) + mean_on(G, good, 12) * wgt[..., 0]
Image.fromarray(np.clip(mr2, 0, 255).astype(np.uint8)).resize(mr_size, Image.BILINEAR).save(out_mr)
ov = img.copy()
ov[sq] = ov[sq] * 0.3 + np.array([0, 255, 0]) * 0.7
Image.fromarray(ov.astype(np.uint8)).resize((1024, 1024)).save(overlay)
print('WING SQUARES', int(keep.sum()), 'patches', int(sq.sum()), 'texels')
