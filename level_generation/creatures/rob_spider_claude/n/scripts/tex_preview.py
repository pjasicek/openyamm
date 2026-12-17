"""Texture preview sheet: A base, C base, region mask (RGB = legs, ceph, abdomen; mark drawn red), 640 px each.
Writes review/tex_preview.png."""
from pathlib import Path
import numpy as np
from PIL import Image

T = Path(__file__).resolve().parents[1] / 'textures'
S = 640
a = Image.open(T / 'spider_basecolor.png').convert('RGB').resize((S, S), Image.LANCZOS)
c = Image.open(T / 'spider_c_basecolor.png').convert('RGB').resize((S, S), Image.LANCZOS)
m = np.asarray(Image.open(T / 'spider_region_mask.png').convert('RGBA').resize((S, S), Image.NEAREST)).astype(float)
vis = m[..., :3].copy() * 0.6
vis[m[..., 3] > 64] = [255, 40, 40]
sheet = Image.new('RGB', (3 * S, S))
for i, im in enumerate([a, c, Image.fromarray(vis.astype(np.uint8))]):
    sheet.paste(im, (i * S, 0))
sheet.save(T.parent / 'review' / 'tex_preview.png')
print('PREVIEW written')
