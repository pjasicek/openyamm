"""tiermap.py: work/maps/tier_<ske|ske_head|ske_sword>_<a|b|c>.png = the base colour as the engine's ramps show it (for tview.py and to judge the tiers)."""
import json, sys
import numpy as np
from PIL import Image
from pathlib import Path
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); from region_variants import srgb_to_linear, luminance; M = P / 'work/maps'; R = json.loads((M / 'ramps.json').read_text()); L = np.array([.2126, .7152, .0722])
enc = lambda o: np.where(o <= .0031308, o * 12.92, 1.055 * np.maximum(o, 1e-9) ** (1 / 2.4) - .055)
for stem, key in (('ske', 'bone'), ('ske_head', 'bone'), ('ske_sword', 'copper')):
    b = np.asarray(Image.open(M / f'{stem}_basecolor.png').convert('RGB')) / 255.; m = np.stack([np.asarray(c.resize(b.shape[1::-1], Image.BILINEAR)) for c in Image.open(M / f'{stem}_mask.png').split()], -1) / 255.; lin = srgb_to_linear(b); y = luminance(b)
    for t in 'abc':
        o = lin.copy()
        for i, r in enumerate(R[key]['ske_' + t]): x = np.linspace(*r['range'], 16); c = np.array(r['colors']); q = np.stack([np.interp(y, x, c[:, j]) for j in range(3)], -1); o = o * (1 - m[..., i:i + 1]) + q * m[..., i:i + 1]
        Image.fromarray((enc(o).clip(0, 1) * 255 + .5).astype('u1')).save(M / f'tier_{stem}_{t}.png')
