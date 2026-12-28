"""Sprite frame as an array: spr(view 0 front .. 4 back, tier, frame letter) -> rgba 256 x 256 and a crop in metres."""
import numpy as np
from PIL import Image
from nb import P
S = 103.0679
def spr(v, tier='a', let='sa'):
    return np.asarray(Image.open(P / f'review/lead_native/raw/m448{let}{v}_{tier}.png').convert('RGBA'))
def crop(v, x0, x1, z0, z1, h, tier='a', let='sa', bg=(112, 118, 126)):
    """picture axes in metres, x to the right of the picture, feet at z 0"""
    a = spr(v, tier, let).astype(float); al = a[..., 3:] / 255; rgb = (a[..., :3] * al + np.array(bg) * (1 - al)).astype('u1'); w = int(round(h * (x1 - x0) / (z1 - z0)))
    X = (x0 + (np.arange(w) + .5) / w * (x1 - x0)) * S + 128; Z = 256 - (z1 - (np.arange(h) + .5) / h * (z1 - z0)) * S; i, j = np.floor(X).astype(int), np.floor(Z).astype(int)
    out = np.full((h, w, 3), bg, 'u1'); ok = (i >= 0) & (i < 256); jj = (j >= 0) & (j < 256); out[np.ix_(jj, ok)] = rgb[np.ix_(j[jj], i[ok])]; return out
