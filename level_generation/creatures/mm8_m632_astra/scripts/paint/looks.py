"""Base colour of the body in all three looks, as the shader mixes it (region mask + ramps): looks.py -> work/tmp/look_<a|b|c>.png, for Blender pictures."""
import json
import numpy as np
from PIL import Image
from pathlib import Path
P = Path(__file__).resolve().parents[2]; T = P / 'work/maps'; lin = lambda s: np.where(s <= .04045, s / 12.92, ((s + .055) / 1.055) ** 2.4); srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 0) ** (1 / 2.4) - .055)
c = lin(np.asarray(Image.open(T / 'mm8_m632_basecolor.png').convert('RGB')) / 255.); m = np.asarray(Image.open(T / 'mm8_m632_region_mask.png').resize((2048, 2048), Image.BILINEAR)) / 255.; R = json.loads((T / 'mm8_m632_ramps.json').read_text())['ramps']; l = c @ [.2126, .7152, .0722]
for k in 'abc':
    o = c.copy()
    for i, r in enumerate(R['m632_' + k]):
        if i >= m.shape[2]: break
        t = np.clip((l - r['range'][0]) / (r['range'][1] - r['range'][0]), 0, 1) * (len(r['colors']) - 1); q = np.array(r['colors']); v = np.stack([np.interp(t, np.arange(len(q)), q[:, j]) for j in range(3)], -1); w = m[..., i:i + 1]; o = o * (1 - w) + v * w
    Image.fromarray((srgb(o).clip(0, 1) * 255).round().astype('u1')).save(P / f'work/tmp/look_{k}.png')
