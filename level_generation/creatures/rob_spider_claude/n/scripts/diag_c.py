"""Diagnostic: C's abdomen luminance against its ramp range, and the colour the ramp gives (sRGB 0-255)."""
import json
import numpy as np
from PIL import Image
from pathlib import Path

T = Path(__file__).resolve().parents[1] / 'textures'
base = np.asarray(Image.open(T / 'spider_c_basecolor.png').convert('RGB')).astype(float) / 255
mask = np.asarray(Image.open(T / 'spider_region_mask.png').convert('RGBA').resize(base.shape[1::-1], Image.NEAREST)) / 255
lin = np.where(base <= 0.04045, base / 12.92, ((base + 0.055) / 1.055) ** 2.4)
lum = lin @ np.array([0.2126, 0.7152, 0.0722])
sel = mask[..., 2] > 0.9
r = json.loads((T / 'spider_ramps_bc.json').read_text())['materials'][0]['ramps']['spider_c'][2]
lo, hi = r['range']
p = np.percentile(lum[sel], [5, 25, 50, 75, 95, 99, 99.9])
print('abdomen texels', int(sel.sum()), 'lum p5/25/50/75/95/99/99.9', p.round(4), 'range', lo, hi)
cols = np.array(r['colors'])
for v in p:
    t = np.clip((v - lo) / (hi - lo), 0, 1) * 15
    c = cols[int(t)] * (1 - t % 1) + cols[min(int(t) + 1, 15)] * (t % 1)
    s = np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
    print(f'  lum {v:.4f} -> t {t / 15:.2f} -> sRGB {(s * 255).round().astype(int).tolist()}')
