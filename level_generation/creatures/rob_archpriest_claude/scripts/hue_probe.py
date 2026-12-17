"""Hue/saturation/value of the graded paint per part and height band (rig frame z). Run from anywhere (gltf venv)."""
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parents[1]
D = np.load(H / 'work/uv_v1_faces.npz'); lab = np.load(H / 'work/ap_labels.npy') - 1; cov = lab >= 0; fl = np.where(cov, lab, 0)
part = D['part']; z = D['P'].mean(1)[:, 2]
hsv = np.asarray(Image.open(H / 'textures/ap_raw_graded.png').convert('HSV')).astype(float) / 255
h, s, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
p = np.where(cov, part[fl], 0); zz = np.where(cov, z[fl], -9)
for name, m in (('hair', p == 2), ('skin_hi', (p == 1) & (zz > 0.6)), ('skin_lo', (p == 1) & (zz > 0.3) & (zz < 0.6))):
    m &= cov
    print(name, int(m.sum()), 'hue p10/50/90', np.percentile(h[m], [10, 50, 90]).round(1), 'sat', np.percentile(s[m], [10, 50, 90]).round(2), 'val', np.percentile(v[m], [10, 50, 90]).round(2))
    hist = np.histogram(h[m & (s > 0.15)], bins=12, range=(0, 60))[0]; print('   hue hist 0-60/5', hist)
