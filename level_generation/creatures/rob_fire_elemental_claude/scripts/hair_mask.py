"""UV mask of the flame hair (shared by every tier: one layout, Meshy painted the hair in the same charts):
faces of the head above the brow that are not the face (geometry, mesh frame), kept where tier A's paint is the
hair's saturated orange-yellow (the skin and crust are grey-brown), closed and softened by a pixel.
Usage: hair_mask.py <npz> <rig_joints.json> <tier A basecolor png> <out png>"""
import sys, json
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

d = np.load(sys.argv[1]); J = json.load(open(sys.argv[2]))['joints']
col = np.asarray(Image.open(sys.argv[3]).convert('RGB')).astype(np.float32) / 255
out = sys.argv[4]
S = col.shape[0]
co = d['co']; tris = d['tris']; cuv = d['corner_uv']
h = np.array(J['Head']); top = np.array(J['HeadTop_End']); neck = np.array(J['Neck'])
face = (np.linalg.norm(co - h, axis=1) < 0.065) & (co[:, 1] < h[1] - 0.015) & (co[:, 2] < top[2] - 0.035)
cand_v = (co[:, 2] > neck[2] + 0.01) & ~face
cand = cand_v[tris].all(1)
img = Image.new('L', (S, S), 0); dr = ImageDraw.Draw(img)
for f in np.nonzero(cand)[0]:
    pts = [(float(u * S), float((1 - v) * S)) for u, v in cuv[f]]
    dr.polygon(pts, fill=255)
geo = np.asarray(img) > 0
geo = ndimage.binary_dilation(geo, iterations=3)
mx = col.max(2); mn = col.min(2)
sat = (mx - mn) / np.maximum(mx, 1e-6)
hue_ok = (col[..., 0] >= col[..., 1]) & (col[..., 1] >= col[..., 2])       # red >= green >= blue: orange-yellow
hair = geo & (sat > 0.45) & (mx > 0.45) & hue_ok
hair = ndimage.binary_closing(hair, iterations=2)
hair = ndimage.binary_opening(hair, iterations=1)
soft = ndimage.gaussian_filter(hair.astype(np.float32), 1.0)
Image.fromarray((np.clip(soft, 0, 1) * 255).astype(np.uint8)).save(out)
print('HAIR MASK', out, 'geometry px', int(geo.sum()), 'hair px', int(hair.sum()))
