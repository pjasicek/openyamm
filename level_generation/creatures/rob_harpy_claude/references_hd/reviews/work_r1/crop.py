"""crop.py base tier x0 y0 x1 y1 out [scale]: base | tier | 50 % blend, on grey."""
import sys
import numpy as np
from PIL import Image


def comp(p, box):
    x = np.array(Image.open(p).convert('RGBA').crop(box)).astype(float)
    a = x[..., 3:4] / 255
    return x[..., :3] * a + 128 * (1 - a)


b, t = sys.argv[1], sys.argv[2]
box = tuple(int(v) for v in sys.argv[3:7])
out = sys.argv[7]
scale = float(sys.argv[8]) if len(sys.argv) > 8 else 1.0
cb = comp(b, box)
ct = comp(t, box)
bl = 0.5 * cb + 0.5 * ct
img = Image.fromarray(np.concatenate([cb, ct, bl], axis=1).astype(np.uint8))
if scale != 1.0:
    img = img.resize((int(img.width * scale), int(img.height * scale)), Image.LANCZOS)
img.save(out)
