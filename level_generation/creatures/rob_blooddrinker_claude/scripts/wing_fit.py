"""Fit the wing Smart Topology's front silhouette (orthographic along -Z, glTF) to a prop master's alpha (01_front, or
02_back mirrored): scale and offset from the opaque bounding boxes, then a small grid search on the IoU. Writes the
fit json and an overlay (mesh triangles over the master). Usage: wing_fit.py <wing glb> <master png> <out prefix>
[mirror]"""
import sys
import json
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from glb import Glb

wing, master, out = sys.argv[1:4]
mirror = len(sys.argv) > 4 and sys.argv[4] == 'mirror'
g = Glb(wing)
prim = g.doc['meshes'][0]['primitives'][0]
P = g.accessor(prim['attributes']['POSITION'])
T = g.accessor(prim['indices']).reshape(-1, 3)
im = Image.open(master).convert('RGBA')
A = np.asarray(im)[..., 3] >= 128
ys, xs = np.where(A)
bx0, bx1, by0, by1 = xs.min(), xs.max(), ys.min(), ys.max()
x = -P[:, 0] if mirror else P[:, 0]
y = P[:, 1]


def raster(s, ox, oy):
    m = Image.new('L', im.size, 0)
    dr = ImageDraw.Draw(m)
    px = ox + s * x
    py = oy - s * y
    for t in T:
        dr.polygon([(px[i], py[i]) for i in t], fill=255)
    return np.asarray(m) >= 128, px, py


s0 = (bx1 - bx0) / (x.max() - x.min())
ox0 = bx0 - s0 * x.min()
oy0 = by0 + s0 * y.max()
best = None
for ds in (0.97, 0.985, 1.0, 1.015, 1.03):
    for dx in (-6, -3, 0, 3, 6):
        for dy in (-6, -3, 0, 3, 6):
            s = s0 * ds
            ox = 0.5 * (bx0 + bx1) - s * 0.5 * (x.min() + x.max()) + dx
            oy = by0 + s * y.max() + dy
            M, _, _ = raster(s, ox, oy)
            iou = (M & A).sum() / (M | A).sum()
            if best is None or iou > best[0]:
                best = (iou, s, ox, oy)
iou, s, ox, oy = best
M, px, py = raster(s, ox, oy)
json.dump({'scale_px_per_unit': s, 'ox': ox, 'oy': oy, 'iou': iou, 'mirror': mirror, 'size': im.size},
          open(out + '.json', 'w'), indent=1)
ov = im.copy().convert('RGB')
dr = ImageDraw.Draw(ov)
for t in T[::3]:
    dr.line([(px[i], py[i]) for i in list(t) + [t[0]]], fill=(0, 120, 255))
edge = A & ~M
ov_np = np.asarray(ov).copy()
ov_np[edge] = [255, 0, 0]
ov_np[M & ~A] = [0, 255, 0]
Image.fromarray(ov_np).save(out + '_overlay.png')
print('FIT iou', round(float(iou), 4), 'scale', round(float(s), 2), 'master only px', int(edge.sum()),
      'mesh only px', int((M & ~A).sum()))
