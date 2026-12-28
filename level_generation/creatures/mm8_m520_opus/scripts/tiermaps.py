"""tiermaps.py: work/maps/tier_<stem>_<a|b|c>.png as the engine's ramps give them (only for the pictures of tview.py)"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[1]; M = P / 'work/maps'; D = json.loads((M / 'ramps.json').read_text()); lin = lambda v: np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4); enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055)
for e, stem in zip(D['materials'], ('cyc_trim',)):
    im = Image.open(M / f'{stem}_basecolor.png').convert('RGB'); a = lin(np.asarray(im, 'f4') / 255); w = np.stack([np.asarray(c.resize(im.size, Image.BILINEAR), 'f4') for c in Image.open(M / e['mask']).split()[:3]], -1) / 255; lum = a @ [.2126, .7152, .0722]
    for v, R in e['ramps'].items():
        o = a.copy()      # as fs_model.sc: one region over the other
        for i, r in enumerate(R): x = np.linspace(*r['range'], 16); c = np.array(r['colors']); t = np.stack([np.interp(lum, x, c[:, j]) for j in range(3)], -1); o += w[..., i, None] * (t - o)
        Image.fromarray((enc(np.clip(o, 0, 1)) * 255 + .5).astype('u1')).save(M / f'tier_{stem}_{v[-1]}.png')
print('TIER MAPS')
