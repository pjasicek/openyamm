"""Mean colour of Maestro's frame pixels (opaque only) inside boxes, optionally filtered by an HSV box, printed as sRGB
hex as measured and x1.3 (the T route's allowance for the renders' baked light; ORCHESTRATOR.md 4.5).

    maestro_colours.py <frame.png> [--darkest=F] <name>=x0,y0,x1,y1[:hlo,hhi,slo,shi,vlo,vhi] ...

--darkest=F: the mean of only the darkest fraction F of the selected pixels by luminance (the parts the eye reads
as the colour; the 2026-12-10 rat review: whole-body means came out too light).

Hue in degrees, sat/val 0..1. The mean is taken in linear light, then converted back to sRGB."""
import sys

import numpy as np
from PIL import Image


def to_lin(v):
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def to_srgb(v):
    v = np.clip(v, 0, 1)
    return np.where(v <= 0.0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - 0.055)


def hexs(c):
    return '#' + ''.join(f'{int(round(x * 255)):02x}' for x in np.clip(c, 0, 1))


img = Image.open(sys.argv[1]).convert('RGBA')
rgba = np.asarray(img, np.float64) / 255
hsv = np.asarray(img.convert('RGB').convert('HSV'), np.float64) / 255
DARKEST = 1.0
args = sys.argv[2:]
if args and args[0].startswith("--darkest="):
    DARKEST = float(args.pop(0).split("=")[1])
for arg in args:
    name, spec = arg.split('=', 1)
    box, _, hsvbox = spec.partition(':')
    x0, y0, x1, y1 = (int(v) for v in box.split(','))
    sel = np.zeros(rgba.shape[:2], bool)
    sel[y0:y1, x0:x1] = True
    sel &= rgba[..., 3] > 0.5
    if hsvbox:
        hl, hh, sl, sh, vl, vh = (float(v) for v in hsvbox.split(','))
        h = hsv[..., 0] * 360
        hue_ok = (h >= hl) & (h <= hh) if hl <= hh else (h >= hl) | (h <= hh)
        sel &= hue_ok & (hsv[..., 1] >= sl) & (hsv[..., 1] <= sh) & (hsv[..., 2] >= vl) & (hsv[..., 2] <= vh)
    if not sel.any():
        print(f'{name}: no pixels')
        continue
    px = to_lin(rgba[..., :3][sel])
    if DARKEST < 1:
        lum = px @ np.array([0.2126, 0.7152, 0.0722])
        px = px[lum <= np.quantile(lum, DARKEST)]
    lin = px.mean(0)
    # x1.3 on the sRGB value (the sprites' rule of thumb is about the shown colour)
    srgb = to_srgb(lin)
    print(f'{name}: {sel.sum()} px, mean {hexs(srgb)}, x1.3 {hexs(srgb * 1.3)}')
