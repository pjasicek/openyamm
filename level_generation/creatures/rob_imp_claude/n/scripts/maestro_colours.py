"""Maestro's Imp colours from the native standing views (white background dropped): median RGB and linear luminance
of all body pixels, of the darker half and of the brighter half, and of the wing-like saturated reds.
Args: <standing_views.png>"""
import sys
import numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert('RGBA')).astype(float) / 255
px = a.reshape(-1, 4); px = px[px[:, 3] > 0.8][:, :3]
px = px[px.min(1) < 0.9]
lin = np.where(px <= 0.04045, px / 12.92, ((px + 0.055) / 1.055) ** 2.4)
lum = lin @ np.array([0.2126, 0.7152, 0.0722])
med = np.median(lum)
for name, m in (('all', lum >= 0), ('dark half', lum < med), ('bright half', lum >= med)):
    print('MAESTRO %-11s n %6d rgb %s lum %.4f' % (name, m.sum(), (np.median(px[m], 0) * 255).round().astype(int), np.median(lum[m])))
