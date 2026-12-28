"""darn.py: the painter drew a darn on the right sleeve in all four pictures; on the model it reads as a fault. The ribs painted just above or below are cloned over it (best fitting offset). rejected/sleeves_<view>_darn.png -> sleeves_<view>.png"""
import numpy as np
from pathlib import Path
from PIL import Image
from scipy import ndimage
R = Path(__file__).resolve().parents[3] / 'references_repaint/claude'; o = []
for v, (x0, x1, y0, y1) in dict(back=(828, 912, 640, 696), right=(180, 272, 638, 698), left=(148, 218, 648, 700), front=(262, 334, 634, 692)).items():
    a = np.asarray(Image.open(R / f'rejected/sleeves_{v}_darn.png').convert('RGB'), 'f4'); r = 10; T = a[y0 - r:y1 + r, x0 - r:x1 + r]; ring = np.ones(T.shape[:2], bool); ring[r:-r, r:-r] = False; best = (1e9,)
    for dy in [*range(-140, -(y1 - y0) - 2), *(range(y1 - y0 + 2, 141) if v == 'right' else ())]:
        for dx in range(-40, 41):
            S = a[y0 - r + dy:y1 + r + dy, x0 - r + dx:x1 + r + dx]; e = ((S - T)[ring] ** 2).mean(); best = min(best, (e, dy, dx))
    e, dy, dx = best; S = a[y0 - r + dy:y1 + r + dy, x0 - r + dx:x1 + r + dx]; w = np.zeros(T.shape[:2], 'f4'); w[5:-5, 5:-5] = 1; w = ndimage.gaussian_filter(w, 2.5)[..., None]
    a = a.copy(); a[y0 - r:y1 + r, x0 - r:x1 + r] = T * (1 - w) + S * w; im = Image.fromarray(a.clip(0, 255).round().astype('u1')); im.save(R / f'sleeves_{v}.png'); print(v, best); c = ((x0 + x1) // 2, (y0 + y1) // 2); o.append(im.crop((c[0] - 150, c[1] - 170, c[0] + 150, c[1] + 170)).resize((600, 680)))
b = Image.new('RGB', (2400, 680)); [b.paste(i, (600 * k, 0)) for k, i in enumerate(o)]; b.save(R.parents[1] / 'work/tmp/darn.jpg', quality=90)
