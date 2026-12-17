import sys
import numpy as np
from PIL import Image

# maskov.py master.png mask.png out.png : master on grey with mask pixels tinted magenta outline, side by side with plain
m = np.array(Image.open(sys.argv[1]).convert('RGBA')).astype(float)
k = np.array(Image.open(sys.argv[2]).convert('L')) > 127
al = m[..., 3:4] / 255.0
img = m[..., :3] * al + 150 * (1 - al)
tint = img.copy()
tint[k] = tint[k] * 0.4 + np.array([255, 0, 255]) * 0.6
ys, xs = np.nonzero(k)
print('mask px', k.sum(), 'bbox', (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None)
out = np.concatenate([img, tint], axis=0).astype(np.uint8)
Image.fromarray(out).save(sys.argv[3])
