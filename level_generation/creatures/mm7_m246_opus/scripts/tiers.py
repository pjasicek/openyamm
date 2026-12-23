"""Preview pictures of the three tiers the way the engine ramps them: work/maps/tier_{a,b,c}.png (2K body set; the head set has no ramps)."""
import json; from pathlib import Path; import numpy as np; from PIL import Image
P = Path(__file__).resolve().parents[1]; M = P / 'work/maps'; lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); enc = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 0) ** (1 / 2.4) - .055)
b = lin(np.asarray(Image.open(M / 'm246_basecolor.png').convert('RGB'), 'f8') / 255); k = np.asarray(Image.open(M / 'm246_region_mask.png').resize(b.shape[1::-1], Image.BILINEAR), 'f8') / 255; l = b @ [.2126, .7152, .0722]
for v, rs in json.loads((M / 'ramps.json').read_text())['materials'][0]['ramps'].items():
    o = b.copy()
    for i, r in enumerate(rs): c = np.array(r['colors']); x = (l - r['range'][0]) / (r['range'][1] - r['range'][0]) * 15; q = np.stack([np.interp(x, np.arange(16), c[:, j]) for j in range(3)], 2); o += k[..., i:i + 1] * (q - b)
    Image.fromarray((np.clip(enc(o), 0, 1) * 255 + .5).astype('u1')).save(M / f'tier_{v[-1]}.png')
