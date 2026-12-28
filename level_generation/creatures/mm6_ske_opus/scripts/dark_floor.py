"""dark_floor.py: soft floor for creases: (x^4 + f^4)^(1/4) on the brightest channel, f = 24 of 255, hue kept: body and cutlass base colour (from the accepted pictures in work/before_dark/maps) and the darkest steps of every tier ramp. Paint above 64 stays. Run after head_paint.py, before tiermap.py. The head has its floor in head_paint.py."""
import json, numpy as np
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; A, M = P / 'work/before_dark/maps', P / 'work/maps'; F = 24.; lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); enc = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
def floor(a, hue): x = a.max(-1); y = (x ** 4 + F ** 4) ** .25; k = np.clip(x / 12, 0, 1)[..., None]; h = np.where(x[..., None] > 0, a / np.maximum(x, 1e-6)[..., None], 0) * k + hue * (1 - k); return h * y[..., None]
for s in ('ske', 'ske_sword'):
    a = np.asarray(Image.open(A / f'{s}_basecolor.png').convert('RGB'), float); b = floor(a, np.array([1, .78, .6])); b = np.where(a.max(-1, keepdims=True) > 64, a, b); Image.fromarray((b + .5).clip(0, 255).astype('u1')).save(M / f'{s}_basecolor.png'); print(s, 'texels changed by more than 2:', round(float((np.abs(a - b).max(-1) > 2).mean()) * 100, 2), '%')
R = json.loads((A / 'ramps.json').read_text())
for key in ('bone', 'copper'):
    for t, rs in R[key].items():
        for r in rs:
            c = np.array(r['colors']); e = enc(c) * 255; n = lin(floor(e, (lambda q: enc(q) / enc(q).max())(c[1])) / 255); k = e.max(1) < 64; c[k] = n[k]; r['colors'] = c.round(6).tolist()
        print(key, t, [int(x) for x in enc(np.array(rs[0]['colors'][:3])).max(1) * 255])
(M / 'ramps.json').write_text(json.dumps(R))
