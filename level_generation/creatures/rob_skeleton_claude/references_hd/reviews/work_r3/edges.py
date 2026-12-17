import sys
import numpy as np
from PIL import Image
# usage: edges.py out.png scale x0 y0 x1 y1 base.png tier.png
# Left: tier with the base's strong luminance edges in cyan; right: base.
out = sys.argv[1]
s = float(sys.argv[2])
x0, y0, x1, y1 = (int(v) for v in sys.argv[3:7])


def rgb(p):
    a = np.array(Image.open(p).convert('RGBA')).astype(np.float32)
    al = a[..., 3:4] / 255.0
    return a[..., :3] * al + 128 * (1 - al)


b = rgb(sys.argv[7])[y0:y1, x0:x1]
t = rgb(sys.argv[8])[y0:y1, x0:x1]
l = b.mean(axis=2)
gy, gx = np.gradient(l)
g = np.hypot(gx, gy)
thr = np.percentile(g, 92)
ov = t.copy()
m = g > thr
ov[m] = ov[m] * 0.3 + np.array([0, 255, 255]) * 0.7
ims = [Image.fromarray(ov.clip(0, 255).astype(np.uint8)), Image.fromarray(t.astype(np.uint8)),
       Image.fromarray(b.astype(np.uint8))]
ims = [i.resize((int(i.width * s), int(i.height * s)), Image.LANCZOS) for i in ims]
W = sum(i.width for i in ims) + 16
sheet = Image.new('RGB', (W, ims[0].height), (40, 40, 40))
x = 0
for i in ims:
    sheet.paste(i, (x, 0))
    x += i.width + 8
sheet.save(out)
