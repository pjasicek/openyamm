"""Colours of the raw stand sprites per material and tier -> scripts/native.json: 16-stop curves (sRGB 0..255, dark to light) of both cloth stripes per tier, the thin line between them, gold, collar, cuffs. Regions: stand.png shows the stripes in green and magenta whatever the tier."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
P = Path(__file__).resolve().parents[1]; R = P / 'review/lead_native/raw'; L = np.array([.2126, .7152, .0722]); hsv = lambda a: np.asarray(Image.fromarray(a.astype('u1')).convert('HSV'), int); acc = {}
for k in '01234':
    q = {t: np.asarray(Image.open(R / f'm254sa{k}_{t}.png').convert('RGBA'), int) for t in 'abc'}; b = q['b']; on = b[..., 3] > 128; a_, b_, c_ = (q[t][..., :3] for t in 'abc'); ch = np.abs(b_ - c_).max(-1) > 14; h = hsv(b_); s = h[..., 1] > 90; hue = h[..., 0] * 360 / 255
    A = on & ch & s & (hue > 155) & (hue < 200); B = on & ch & s & (hue > 215) & (hue < 285); ln = on & ndimage.binary_dilation(A) & ndimage.binary_dilation(B) & ~A & ~B & (h[..., 1] < 90)
    ha = hsv(a_); H_ = ha[..., 0] * 360 / 255; same = on & ~ch; y = np.arange(on.shape[0])[:, None] / on.shape[0] * np.ones(on.shape); gold = same & (H_ > 18) & (H_ < 58) & (ha[..., 1] > 60) & ((y > .33) & (y < .84) | (y > .92)) & ndimage.binary_erosion(on)
    for n, m in (('clothA', A), ('clothB', B), ('line', ln), ('gold', gold)): [acc.setdefault((n, t), []).append(q[t][..., :3][m]) for t in 'abc']
o = {}
for (n, t), v in acc.items():
    v = np.vstack(v).astype(float); i = np.argsort(v @ L); v = v[i]; e = np.linspace(0, len(v), 17).astype(int); c = np.array([v[a:max(b, a + 1)].mean(0) for a, b in zip(e[:-1], e[1:])]); c = ndimage.gaussian_filter1d(c, .8, axis=0, mode='nearest'); o.setdefault(n, {})[t] = c.round(1).tolist(); print(n, t, len(v), 'px median', np.median(v, 0).astype(int), 'p10', v[len(v) // 10].astype(int), 'p90', v[len(v) * 9 // 10].astype(int))
(P / 'scripts/native.json').write_text(json.dumps(o))
