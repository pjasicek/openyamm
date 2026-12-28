"""All native frames cropped to their pixels, brightened as on the grid sheets -> work/native/<frame>.png (for pose_cmp.py)."""
from pathlib import Path
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[1]; O = P / 'work/native'; O.mkdir(exist_ok=True)
for f in sorted((P.parent / 'mm7_m398/native').glob('m398*.png')):
    im = Image.open(f).convert('RGBA'); a = np.array(im); m = a[..., 3] > 0
    if not m.any(): continue
    y, x = np.nonzero(m); a = a[y.min():y.max() + 1, x.min():x.max() + 1].astype(float); a[..., :3] = 255 * (a[..., :3] / 255) ** .72; Image.fromarray(a.astype('uint8')).save(O / (f.stem[4:] + '.png'))
