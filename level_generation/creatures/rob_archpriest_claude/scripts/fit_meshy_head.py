"""Fit the head-only Meshy model (ap_head_multiview_v1) onto our head: a similarity transform from the landmark rows.

Meshy landmarks are measured on its mid-sagittal profile (dense pre-remeshed model): nose tip (front-most point), mouth
line (the recess between the lips), jaw underside (last profile point before the neck). Their image rows (527, 625, 747
in the aligned uploads) give Meshy's row scale, which places the eye row (430.8). The scale and height then come from a
least-squares fit to our model_z of the same rows (head_landmarks.json); x is centred on the nose tip; depth so that
the median gap to our cheeks and forehead is zero.
Writes work/meshy_head_fit.json and review/head/fit_*.png. Args: <project>"""
import json
import os
import sys

import numpy as np
from PIL import Image

project = sys.argv[1]
sys.path.insert(0, os.path.join(project, 'scripts'))
import glbmesh
import raster

mdir = os.path.join(project, 'meshy', 'ap_head_multiview_v1')
v, f = glbmesh.load(os.path.join(mdir, 'model_urls_pre_remeshed_glb.glb'))
dense = np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)
v2, f2 = glbmesh.load(os.path.join(mdir, 'model_urls_glb.glb'))
low = np.stack([v2[:, 0], -v2[:, 2], v2[:, 1]], 1)

c0 = dense[(np.abs(dense[:, 0]) < 0.06) & (dense[:, 2] > 0.0) & (dense[:, 2] < 0.25)]
tip = c0[np.argmin(c0[:, 1])]
xc = tip[0]
mid = dense[(np.abs(dense[:, 0] - xc) < 0.006) & (dense[:, 1] < tip[1] + 0.6)]
zs = np.arange(-0.4, 0.6, 0.004)
prof = []
for z in zs:
    s = mid[np.abs(mid[:, 2] - z) < 0.005]
    prof.append(s[:, 1].min() if len(s) else np.nan)
prof = np.array(prof)
# mouth: the most recessed profile point between 0.10 and 0.20 below the tip (between the lips)
w = (zs < tip[2] - 0.10) & (zs > tip[2] - 0.20)
mouth_z = zs[w][np.nanargmax(prof[w])]
# jaw underside: walking down from the mouth, the last profile point before it jumps back by more than 0.1 (under the chin to the neck)
jaw_z = None
last = None
for k in np.nonzero(zs < mouth_z)[0][::-1]:
    if not np.isfinite(prof[k]):
        continue
    if last is not None and prof[k] - prof[last] > 0.1:
        jaw_z = zs[last]
        break
    last = k
marks = json.load(open(os.path.join(project, 'scripts', 'head_landmarks.json')))
rows = np.array(marks['views']['01_front']['rows'], float)  # jaw, mouth, nose, eye
model_z = np.array(marks['model_z'], float)
mz = np.array([jaw_z, mouth_z, tip[2]])
A = np.stack([rows[:3], np.ones(3)], 1)
a, b = np.linalg.lstsq(A, mz, rcond=None)[0]
mz_all = a * rows + b
B = np.stack([mz_all, np.ones(4)], 1)
s, t = np.linalg.lstsq(B, model_z, rcond=None)[0]
print('MESHYMARKS tip', tip.round(4), 'mouth %.4f jaw %.4f eye(pred) %.4f row scale %.6f' % (mouth_z, jaw_z, mz_all[3], a))
print('FITZ scale %.4f residuals mm' % s, ((s * mz_all + t - model_z) * 1000).round(1))


def tf(p, y0):
    return np.stack([(p[:, 0] - xc) * s, (p[:, 1] - tip[1]) * s + y0, p[:, 2] * s + t], 1)


d = np.load(os.path.join(project, 'work', 'body_v2_dump.npz'))
co, tri, lab = d['co'], d['tri'], d['lab']
# depth map of the transformed Meshy front surface (y0 = 0), 1 mm cells
T0 = tf(dense, 0.0)
cell = 0.001
ix = np.round(T0[:, 0] / cell).astype(int)
iz = np.round(T0[:, 2] / cell).astype(int)
key = ix * 100000 + iz
order = np.lexsort((T0[:, 1], key))
k_sorted = key[order]
first = np.r_[True, k_sorted[1:] != k_sorted[:-1]]
depth = dict(zip(k_sorted[first].tolist(), T0[order][first, 1].tolist()))
skin = np.nonzero(lab == 1)[0]
p = co[skin]
sel = (np.abs(p[:, 0]) < 0.055) & (p[:, 2] > 0.86) & (p[:, 2] < 1.0) & (p[:, 1] < 0.06)
nose = (np.abs(p[:, 0]) < 0.018) & (p[:, 2] > 0.885) & (p[:, 2] < 0.935)
sel &= ~nose
gaps = []
for q in p[sel]:
    kk = int(round(q[0] / cell)) * 100000 + int(round(q[2] / cell))
    if kk in depth:
        gaps.append(q[1] - depth[kk])
gaps = np.array(gaps)
y0 = float(np.median(gaps))
print('FITY y0 %.4f from %d points, gap spread p10/p90 mm %.1f/%.1f' % (
    y0, len(gaps), (np.percentile(gaps, 10) - y0) * 1000, (np.percentile(gaps, 90) - y0) * 1000))
fit = {'xc': float(xc), 'tip_y': float(tip[1]), 'scale': float(s), 'z_offset': float(t), 'y0': y0,
       'meshy_marks': {'nose': float(tip[2]), 'mouth': float(mouth_z), 'jaw': float(jaw_z), 'eye': float(mz_all[3])},
       'axes': 'Blender = (x_gl, -z_gl, y_gl); ours = ((x - xc) * scale, (y - tip_y) * scale + y0, z * scale + z_offset)',
       'meshy_glb': os.path.join(mdir, 'model_urls_pre_remeshed_glb.glb'),
       # landmarks for head_graft_ap.py: our old eye centre (head_landmarks.py) and midline heights -> Meshy's
       'eye_old': [0.026, 0.0451, 0.9495],
       'eye_new': [float((728.0 - 536.2) / 2 * abs(a) * s), 0.0451, float(s * mz_all[3] + t)],
       'mid_old_y': {'nose': 0.0013, 'mouth': 0.022, 'jaw': 0.031},
       'model_z_old': {'jaw': float(model_z[0]), 'mouth': float(model_z[1]), 'nose': float(model_z[2])},
       'model_z_new': {'jaw': float(s * mz_all[0] + t), 'mouth': float(s * mz_all[1] + t), 'nose': float(s * mz_all[2] + t)},
       'eye_z_new': float(s * mz_all[3] + t)}
json.dump(fit, open(os.path.join(project, 'work', 'meshy_head_fit.json'), 'w'), indent=1)

# eye centres on the Meshy front: the white eyeballs bulge in their sockets; report the front image's spacing scaled
eye_half_px = (728.0 - 536.2) / 2
print('EYES half spacing: image %.4f m (row scale) ours 0.026' % (eye_half_px * abs(a) * s))

L = tf(low, y0)
head = np.isin(lab, [1, 2, 3])
keep = head[tri].all(1) & (co[tri][:, :, 2].min(1) > 0.78)
ours_tri = tri[keep]


def yup(p):
    return np.stack([p[:, 0], p[:, 2], p[:, 1]], 1)



imgs = []
for yaw in (0, 90, 35):
    fr = (0.0 if yaw == 0 else -0.02, 0.95, 0.36)
    a1 = raster.render(yup(co), ours_tri, lab[ours_tri[:, 0]], yaw=yaw, size=500, frame=fr)
    a2 = raster.render(yup(L), f2, None, yaw=yaw, size=500, frame=fr)
    both = raster.render(yup(np.vstack([co, L])), np.vstack([ours_tri, f2 + len(co)]),
                         np.r_[lab[ours_tri[:, 0]], np.full(len(f2), 4)], yaw=yaw, size=500, frame=fr)
    imgs.append([a1, a2, both])
W = 500
sheet = Image.new('RGB', (W * 3, W * 3))
for r, row in enumerate(imgs):
    for c, im in enumerate(row):
        sheet.paste(im, (c * W, r * W))
os.makedirs(os.path.join(project, 'review', 'head'), exist_ok=True)
sheet.save(os.path.join(project, 'review', 'head', 'fit_v1.png'))
print('SHEET review/head/fit_v1.png')
