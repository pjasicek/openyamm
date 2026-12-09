"""kr_satsolve.py KEY=REF[+REF]...: solve tone.saturation per face, so the finished master's mean HSV saturation
meets its reference crops' (stint 4's method for Heartwood and Comb). Prints the factor; the operation is the tone's (linear, about each texel's luma)."""
import sys
import numpy as np
from PIL import Image
ART = '/home/pjasicek/github/OpenYAMM/level_generation/projects/web_world2/kore/art/textures/'

def lin(a):
    a = a / 255.0
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)

def srgb(l):
    l = np.clip(l, 0, 1)
    return np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055) * 255

def hsv_sat(rgb, mask=None):
    mx = rgb.max(-1); mn = rgb.min(-1)
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    return float(s[mask].mean() if mask is not None else s.mean())

def apply(rgb, f):
    l = lin(rgb)
    grey = (l * [0.2126, 0.7152, 0.0722]).sum(-1, keepdims=True)
    return srgb(grey + (l - grey) * f)

for pair in sys.argv[1:]:
    key, ref = pair.split('=')
    img = Image.open(ART + 'finished/' + key + '.png')
    a = np.asarray(img.convert('RGBA'), float)
    mask = a[..., 3] > 0 if img.mode == 'RGBA' else None
    rgb = a[..., :3]
    # Magenta-keyed raws (before the key) are judged on their non-magenta texels.
    if mask is None:
        magenta = (rgb[..., 0] > 200) & (rgb[..., 2] > 200) & (rgb[..., 1] < 80)
        if magenta.mean() > 0.05:
            mask = ~magenta
    # Several references (a+b): the target is their mean saturation.
    target = float(np.mean([hsv_sat(np.asarray(Image.open(ART + 'pics/' + one + '.png').convert('RGB'), float))
                            for one in ref.split('+')]))
    now = hsv_sat(rgb, mask)
    lo, hi = 0.3, 1.6
    for _ in range(30):
        mid = (lo + hi) / 2
        if hsv_sat(apply(rgb, mid), mask) < target:
            lo = mid
        else:
            hi = mid
    print(f'{key}: now {now:.3f} ref {ref} {target:.3f} -> factor {mid:.2f}')
