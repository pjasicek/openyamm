"""Render atlas relief from the four original ODM authoring height fields, north up."""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom

ROOT = Path(__file__).resolve().parent
PROJECTS = ROOT.parents[1]
PALETTES = [
    ([33, 30, 37], [143, 127, 128], [217, 200, 174]),
    ([39, 27, 26], [160, 102, 68], [221, 174, 125]),
    ([28, 32, 35], [113, 131, 103], [174, 178, 140]),
    ([33, 28, 37], [135, 113, 147], [197, 171, 155]),
]
for i, palette in enumerate(PALETTES, 1):
    source = PROJECTS / f'hesper_out{i}/source/hes_out{i}.terrain.yml'
    height = np.frombuffer(bytes.fromhex(json.loads(source.read_text())['height_map_hex']), np.uint8)
    height = zoom(height.reshape(128, 128)[18:110, 18:110].astype(float), 8, order=3)
    dy, dx = np.gradient(gaussian_filter(height, 1))
    slope = np.clip((-dx - dy * .8) * .22, -.75, .75)
    norm = np.clip((height - np.percentile(height, 3)) / max(np.percentile(height, 95) - np.percentile(height, 3), 1), 0, 1)
    contour = np.clip(1 - np.abs((height + 3) % 6 - 3) / (.20 + np.hypot(dx, dy) * .32), 0, 1)
    rng = np.random.default_rng(2026 + i)
    paper = gaussian_filter(rng.normal(0, .16, height.shape), 4) + rng.normal(0, .013, height.shape)
    value = np.clip(.24 + .46 * norm + slope * .55 + paper - contour * .11, 0, 1)
    rgb = np.stack([np.interp(value, [0, .64, 1], np.array(palette)[:, k]) for k in range(3)], -1)
    Image.fromarray(rgb.astype('uint8')).save(ROOT / f'art/relief-{i}.webp', quality=80)
