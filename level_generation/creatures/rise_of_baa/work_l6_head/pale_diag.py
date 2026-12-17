"""Diagnose recruit B's pale patches: graded head paint beside maps of L minus local skin L and chroma ratio to the
local skin's (24 px box means of strict_skin texels). Writes rob_recruit_claude/work/head_review/pale_diag.png.
Usage: pale_diag.py <graded png> <out png> [window]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import l6_headlib as HL  # noqa: E402

img = np.asarray(Image.open(sys.argv[1]).convert('RGB'))
win = int(sys.argv[3]) if len(sys.argv) > 3 else 24
H = HL.Head('recruit')
tri_id, _ = H.raster(img.shape[0])
cov = tri_id >= 0
lab = HL.rgb_to_lab(img)
skin = (HL.strict_skin(img) & cov).astype(np.float64)
frac = ndimage.uniform_filter(skin, win)
mean = np.stack([ndimage.uniform_filter(lab[..., c] * skin, win) for c in range(3)], -1) / np.maximum(frac, 1e-6)[..., None]
ch = np.hypot(lab[..., 1], lab[..., 2])
lch = np.hypot(mean[..., 1], mean[..., 2])
dl = np.where(cov, lab[..., 0] - mean[..., 0], 0)
ratio = np.where(cov & (frac > 0.05), ch / np.maximum(lch, 1e-3), 1)
print('cov', cov.sum(), 'skin', int(skin.sum()), 'frac>=0.4', int((cov & (frac >= 0.4)).sum()))
for cr in (0.55, 0.7, 0.8):
    for lm in (0, 3, 6):
        m = cov & (frac >= 0.2) & (ratio < cr) & (dl > lm)
        print('ratio<', cr, 'dL>', lm, int(m.sum()))
# global stats of strict skin texels
s = skin > 0
print('skin L p10/50/90', np.percentile(lab[..., 0][s], [10, 50, 90]).round(1),
      'chroma p10/50/90', np.percentile(ch[s], [10, 50, 90]).round(1))
a = np.clip(128 + dl * 4, 0, 255).astype(np.uint8)
b = np.clip(ratio * 128, 0, 255).astype(np.uint8)
sk = (skin * 255).astype(np.uint8)
row = np.concatenate([img, np.stack([a] * 3, -1), np.stack([b] * 3, -1), np.stack([sk] * 3, -1)], 1)
Image.fromarray(row).resize((row.shape[1] // 2, row.shape[0] // 2)).save(sys.argv[2])
print('wrote', sys.argv[2])
