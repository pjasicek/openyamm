"""far_tomb.py: the tomb pictures of far_game.sh, per level at its largest size: how red the eyes are (sum of red over green in the head's box) and how far each body stands out from the wall (mean difference of its pixels to the wall beside it, and the light of its bones) -> stdout"""
import numpy as np
from PIL import Image
from pathlib import Path
I = Path(__file__).resolve().parents[1] / 'review/ingame'; L = np.array([.2126, .7152, .0722])
# heads (centre x, y) and bodies in the 1600 x 900 picture, measured on LOD0
def load(l, d): return np.asarray(Image.open(next((I / f'fartomb_{l}').glob(f'*d{d:05d}.png'))).convert('RGB')).astype(float)
HEAD = {345: dict(C=(395, 310), B=(787, 375), A=(1205, 440)), 855: dict(C=(640, 407), B=(794, 430), A=(961, 454)), 2130: dict(C=(737, 422), B=(797, 432), A=(863, 441))}
for d, lv in ((345, (0, 1)), (855, (0, 1, 2)), (2130, (0, 2, 3))):
    s = {345: 1, 855: 345 / 855, 2130: 345 / 2130}[d]
    for l in lv:
        a = load(l, d); o = [f'{d:5d} LOD{l}']
        for k, (x, y) in HEAD[d].items():
            r = int(round(42 * s)) + 2; h = a[max(y - r, 0):y + r, x - r:x + r]; red = np.clip(h[..., 0] - 1.6 * h[..., 1:].max(2), 0, None); o.append(f'{k} eyes sum {red.sum() * (1 / s) ** 2 / 1000:5.1f}k brightest {h[..., 0][red > 12].max() if (red > 12).any() else 0:3.0f}')
        x, y = HEAD[d]['C']; w = int(110 * s); y0, y1 = int(y + 60 * s), int(y + 520 * s); b = a[y0:min(y1, 899), max(x - w, 0):x + w] @ L; wall = a[y0:min(y1, 899), max(x - int(300 * s), 0):max(x - int(180 * s), 1)] @ L if d != 345 else a[y0:y1, x + int(130 * s):x + int(200 * s)] @ L; t = np.percentile(wall, 95); on = b > t
        o.append(f'| Lord: wall {wall.mean():.1f}, his lighter pixels {100 * on.mean():.1f} % of his box, on average {b[on].mean():.1f}, brightest 2 % {np.percentile(b, 98):.1f}'); print(' '.join(o))
