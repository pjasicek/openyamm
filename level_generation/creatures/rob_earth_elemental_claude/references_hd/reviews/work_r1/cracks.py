"""How well a master's dark crack network matches the base's. Usage: cracks.py <master> <base> [out.png]
Crack = pixel darker than 0.55 x its 31 px local mean luminance, inside alpha. Reports the fraction of base crack
pixels that have a master crack pixel within 4 px (recall) and the reverse (precision)."""
import sys
import numpy as np
from PIL import Image, ImageFilter


def crack(path):
    im = Image.open(path).convert("RGBA")
    a = np.asarray(im.getchannel("A")) > 200
    lum = im.convert("RGB").convert("L")
    loc = np.asarray(lum.filter(ImageFilter.BoxBlur(15))).astype(float)
    l = np.asarray(lum).astype(float)
    return a & (l < 0.55 * loc), a


def dilate(m, r):
    img = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * r + 1))
    return np.asarray(img) > 0


m, am = crack(sys.argv[1])
b, ab = crack(sys.argv[2])
inner = np.asarray(Image.fromarray((am & ab).astype(np.uint8) * 255).filter(ImageFilter.MinFilter(21))) > 0
m &= inner
b &= inner
rec = (b & dilate(m, 4)).sum() / max(b.sum(), 1)
prec = (m & dilate(b, 4)).sum() / max(m.sum(), 1)
# chance level: shift the master by 40 px
ms = np.roll(m, 40, axis=1)
rec0 = (b & dilate(ms, 4)).sum() / max(b.sum(), 1)
print(sys.argv[1].split("/")[-2:], "crack px", int(m.sum()), "base", int(b.sum()), "recall", round(rec, 3),
      "precision", round(prec, 3), "chance recall (40px shift)", round(rec0, 3))
if len(sys.argv) > 3:
    out = np.zeros(m.shape + (3,), np.uint8)
    out[b] = (0, 255, 0)
    out[m] = (255, 0, 255)
    out[m & b] = (255, 255, 255)
    Image.fromarray(out).save(sys.argv[3])
