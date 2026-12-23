"""Weak-texel map on the model: red = outer surface that no painted picture sees well (weight under .35, filled from its neighbours). weak.py -> work/maps_weak/, then export.py and view.py flat=1."""
import shutil, numpy as np
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; O = P / 'work/maps_weak'; shutil.copytree(P / 'work/maps', O, dirs_exist_ok=True)
for w, stem, k in (('Body', 'm620', 2048), ('Head', 'm620_head', 1024)):
    z = np.load(P / f'work/repaint/paint_{w}.npz'); bad = (z['see'] < .35) & (z['inner'] < .5) & z['own']; a = np.asarray(Image.open(O / f'{stem}_basecolor.png').convert('L').convert('RGB').resize((2048, 2048)), 'f4'); a = a * .6 + 90; a[bad] = [230, 20, 20]; Image.fromarray(a.clip(0, 255).astype('u1')).resize((k, k), Image.BOX).save(O / f'{stem}_basecolor.png')
