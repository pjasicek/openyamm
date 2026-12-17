"""Close look at one pose: robe faces grey, leg faces red, the rest light; four views (front, side, back, from above).
Usage: robe_look.py <glb> <parts npz> <clip> <time> <out png>"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
import extra_clip_gates as ecg  # noqa: E402

body = ecg.Body(sys.argv[1])
RV = np.load(sys.argv[2])['RV']
clip, t, out = sys.argv[3], float(sys.argv[4]), sys.argv[5]
m = body.model
P0 = m.primitives[0]['positions']
n0 = len(P0)
T, tj, names = body.tris, body.tri_joint, body.names
in0 = (T < n0).all(1)
T = T[in0]
tj = tj[in0]
d, _ = cKDTree(RV).query(P0)
robe = (d < 0.002)[T].all(1)
leg = ~(d < 0.008)[T].all(1) & np.array([any(k in names[j] for k in ('Thigh', 'Calf', 'Foot', 'Toe')) for j in tj])
wing = np.array(['Wing' in names[j] for j in tj])
keep = ~wing
V = body.posed(clip, t)[0][:n0]
col = np.where(robe[:, None], [150, 150, 160], np.where(leg[:, None], [220, 40, 40], [235, 225, 210]))
cell = 420
views = [ecg.view_matrix(0, 0), ecg.view_matrix(np.pi / 2, 0), ecg.view_matrix(np.pi, 0),
         ecg.view_matrix(0.3, 1.2)]
sheet = Image.new('RGB', (cell * 4, cell), (255, 255, 255))
for k, R in enumerate(views):
    P = V @ R.T
    TT = T[keep]
    a, b, c = P[TT[:, 0]], P[TT[:, 1]], P[TT[:, 2]]
    n = np.cross(b - a, c - a)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    shade = np.abs(n @ np.array([0.4, 0.7, 0.6]) / np.linalg.norm([0.4, 0.7, 0.6])) * 0.7 + 0.3
    lo, hi = P[np.unique(TT)].min(0), P[np.unique(TT)].max(0)
    s = (cell - 20) / max(hi[0] - lo[0], hi[1] - lo[1])
    img = Image.new('RGB', (cell, cell), (245, 245, 240))
    dr = ImageDraw.Draw(img)
    depth = ((a + b + c) / 3)[:, 2]
    cc = col[keep]
    for i in np.argsort(depth):
        pts = [(10 + (p[0] - lo[0]) * s, cell - 10 - (p[1] - lo[1]) * s) for p in (a[i], b[i], c[i])]
        dr.polygon(pts, fill=tuple(int(v * shade[i]) for v in cc[i]))
    sheet.paste(img, (k * cell, 0))
sheet.save(out)
