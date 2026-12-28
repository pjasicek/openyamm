"""mouth_paint.py: colours of the mouth in the free tiles of the head atlas (work/panel/mouth.json), over the maps of compose.py: blunt yellowish teeth, dark pocket, plain tongue. Runs before every export; the same input gives the same pixels."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
P = Path(__file__).resolve().parents[1]; T = json.loads((P / 'work/panel/mouth.json').read_text()); rng = np.random.default_rng(3); M = P / 'work/maps'; ims = {k: np.asarray(Image.open(M / f'cyc_head_{k}.png').convert('RGB')).astype(float) for k in ('basecolor', 'normal', 'orm')}; S = 1024
def mix(a, b, t): return np.asarray(a, float) * (1 - t[..., None]) + np.asarray(b, float) * t[..., None]
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def put(k, name, col, rough, spec=.3):
    x, y, w, h = T[name]; g = 3; pad = lambda a: np.pad(a, ((g, g), (g, g), (0, 0)), 'edge'); ims['basecolor'][y - g:y + h + g, x - g:x + w + g] = pad(col); ims['normal'][y - g:y + h + g, x - g:x + w + g] = (128, 128, 255); q = ims['orm'].shape[0] / S; a, b, c, d = (int(round(v * q)) for v in (x - 2, y - 2, x + w + 2, y + h + 2)); ims['orm'][b:d, a:c] = (spec * 255, rough * 255, 0)
for name, (x, y, w, h) in T.items():
    v, u = (np.mgrid[0:h, 0:w] + .5) / np.array([h, w])[:, None, None]; n = ndimage.gaussian_filter(rng.normal(size=(h, w)), 1.2); n /= n.std()
    if name == 'cave': c = mix((112, 56, 42), (66, 25, 20), ss(.0, .20, v)); c = mix(c, (44, 15, 13), ss(.18, .55, v)); c = mix(c, (20, 7, 6), ss(.55, .9, v)); c = c * (1 + .06 * n[..., None]); put(0, name, c, .45)
    elif name == 'tongue': c = mix((96, 38, 32), (176, 86, 72), ss(.0, .7, v)); c = c * (1 - .22 * np.exp(-((u - .5) / .05) ** 2))[..., None] * (1 + .07 * n[..., None]); put(0, name, c, .4)
    else:
        t = (u * 4) % 1; k = (u * 4).astype(int); e = np.minimum(t, 1 - t); tone = 1 + .07 * rng.normal(size=4)[k]; c = mix((112, 72, 42), (186, 160, 112), ss(.05, .55, v)); c = mix(c, (150, 118, 74), ss(.66, .95, v)); c = mix(np.broadcast_to((52, 26, 18), c.shape), c, ss(.02, .13, e)); c = c * (tone * (1 + .04 * n))[..., None]; put(0, name, c, .34, .4)
for k, a in ims.items(): Image.fromarray(np.clip(a + .5, 0, 255).astype('u1')).save(M / f'cyc_head_{k}.png')
print('mouth painted', {k: v for k, v in T.items()})
