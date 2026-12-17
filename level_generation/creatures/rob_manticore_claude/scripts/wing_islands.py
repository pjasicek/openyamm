"""Recolour small wing UV islands that Meshy painted off-tone (the dark squares over the finger bones, the pale squares
beside them): islands are UV-connected triangle sets of the wings' LOD0 primitive; an island smaller than MAXFRAC of
the wing's UV area whose mean colour differs from that of its 3D neighbours (triangles across its seam, by welded
position) by more than DIFF in luma is repainted with the neighbours' mean colour, keeping its own fine detail.
Usage: wing_islands.py <basecolor png> <glb> <out png> <overlay png> [maxfrac 0.004] [diff 0.12]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

src, glbf, out, overlay = sys.argv[1:5]
MAXFRAC = float(sys.argv[5]) if len(sys.argv) > 5 else 0.004
DIFF = float(sys.argv[6]) if len(sys.argv) > 6 else 0.12
img = np.asarray(Image.open(src).convert('RGB'), np.float64)
h, w = img.shape[:2]
G = Glb(glbf)
wp = next(p for p in G.doc['meshes'][0]['primitives'] if 'Wings' in G.doc['materials'][p['material']]['name'])
uv = G.accessor(wp['attributes']['TEXCOORD_0']) * [w, h]
pos = G.accessor(wp['attributes']['POSITION'])
tri = G.accessor(wp['indices']).reshape(-1, 3)
uvid = np.unique(np.round(uv, 2), axis=0, return_inverse=True)[1].ravel()
pid = np.unique(np.round(pos / 1e-5), axis=0, return_inverse=True)[1].ravel()
n = len(tri)


def components(vid):
    parent = np.arange(vid.max() + 1)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for a, b, c in vid[tri]:
        for u, v in ((a, b), (b, c)):
            ru, rv = find(u), find(v)
            if ru != rv:
                parent[ru] = rv
    return np.array([find(a) for a in vid[tri][:, 0]])


isl = components(uvid)
p3 = pid[tri]
# triangles by welded 3D vertex, to find each island's neighbours across its seam
by_vert = {}
for t, vs in enumerate(p3):
    for v in vs:
        by_vert.setdefault(int(v), []).append(t)


def raster(ts):
    im = Image.new('L', (w, h), 0)
    dr = ImageDraw.Draw(im)
    for t in ts:
        dr.polygon([tuple(uv[k]) for k in tri[t]], fill=255)
    return np.asarray(im) > 0


def tri_area(ts):
    a = uv[tri[ts]]
    return 0.5 * np.abs(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0])).sum()


total = tri_area(np.arange(n))
luma = img @ [0.299, 0.587, 0.114] / 255
res = img.copy()
changed = np.zeros((h, w), bool)
blur3 = np.stack([ndi.gaussian_filter(img[..., k], 3) for k in range(3)], -1)
detail = np.clip(img / np.maximum(blur3, 1), 0.85, 1.15)
fixed = 0
for cid in np.unique(isl):
    ts = np.nonzero(isl == cid)[0]
    if tri_area(ts) > MAXFRAC * total:
        continue
    own = raster(ts)
    nb = sorted({t2 for t in ts for v in p3[t] for t2 in by_vert[int(v)]} - set(ts.tolist()))
    if not nb or not own.any():
        continue
    nbm = raster(nb) & ~own
    if nbm.sum() < 20:
        continue
    d = luma[own].mean() - luma[nbm].mean()
    if abs(d) < DIFF:
        continue
    col = img[nbm].mean(0)
    grow = ndi.binary_dilation(own, iterations=2)
    res[grow] = col * detail[grow]
    changed |= grow
    fixed += 1
    print(f'ISLAND {cid} tris {len(ts)} luma {luma[own].mean():.2f} vs neighbours {luma[nbm].mean():.2f}')
Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(out)
ov = img.copy()
ov[changed] = ov[changed] * 0.3 + np.array([0, 255, 255]) * 0.7
Image.fromarray(ov.astype(np.uint8)).resize((1024, 1024)).save(overlay)
print('WING ISLANDS recoloured', fixed, 'of', len(np.unique(isl)), 'islands')
