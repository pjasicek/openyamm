"""Weak-texel map on the model: red = outer surface that no painted picture sees well (weight under .35, filled from its neighbours). Hair, cape, shoulder piece, nails, linings, eyes, headband and jewel are own
paint made on the surface itself, they have no weak texels (grey-blue). weak.py -> tier texture 'weak' for view.py flat=1"""
import numpy as np
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]
for w, stem, k, tier in (('Body', 'm294', 2048, 'm294_m294'), ('Head', 'm294_head', 1024, 'm294_head_m294')):
    z = np.load(P / f'work/repaint/paint_{w}.npz'); m = np.load(P / f'work/repaint/own_{w}.npz')['mask'] > .5; n = np.array([str(x) for x in z['names']])[z['part']]; a = np.asarray(Image.open(P / f'work/maps/{stem}_basecolor.png').convert('L').convert('RGB').resize((2048, 2048)), 'f4') * .6 + 90; bad = (z['see'] < .35) & z['own'] & ~m; a[m & z['own']] = a[m & z['own']] * [.75, .85, 1.05]; a[bad] = [230, 20, 20]
    for q in np.unique(n[z['own']]):
        t = (n == q) & z['own']; print(f'{q:22s} own paint {100 * (m & t).sum() / t.sum():5.1f} %, weak {100 * (bad & t).sum() / t.sum():5.1f} %')
    Image.fromarray(a.clip(0, 255).astype('u1')).resize((k, k), Image.BOX).save(P / f'work/maps/tier_{tier}_weak.png')
