"""Cross-sections of head and neck, measured on the native sprite; used by head.py, hair.py and the collar."""
from nb import *
YC = -.032
# ---- sections: z, half width, front, back (metres; front only below the chin, above it the fitted face stays)
SEC = np.array([(1.760, .058, -.108, .040), (1.735, .078, -.126, .050), (1.700, .0845, -.135, .0560), (1.660, .0850, -.136, .0570), (1.638, .0860, -.136, .0555), (1.610, .0925, -.134, .0510), (1.585, .0990, -.134, .0450), (1.565, .1000, -.135, .0420), (1.545, .0975, -.135, .0430),
                (1.528, .0920, -.1325, .0465), (1.512, .0862, -.1265, .0500), (1.495, .0818, -.1185, .0530), (1.480, .0800, -.1095, .0555), (1.465, .0798, -.1000, .0570), (1.450, .0800, -.0910, .0580), (1.430, .0795, -.085, .0590), (1.400, .0795, -.080, .0600), (1.360, .0795, -.080, .0600)])[::-1]      # stop A2: an egg, widest at the jowls, that narrows into the collar; nape 13 mm further forward. Final review 1: the jowls as wide against the cap as on the sprite (.97, it was .88), one full curve from the chin to the collar
from scipy.interpolate import PchipInterpolator
SI = PchipInterpolator(SEC[:, 0], SEC[:, 1:])
def target_r(a, z):                                         # radius of the section at angle a (0 front): one soft closed curve, fuller than an ellipse at the cheeks, rounder at the throat
    w, fr, bk = SI(np.clip(z, 1.36, 1.76)).T; s, c = np.abs(np.sin(a)), np.cos(a); D = np.where(c > 0, YC - fr, bk - YC); n = np.where(c > 0, np.interp(z, [1.44, 1.49, 1.53, 1.60, 1.70], [2.0, 2.10, 2.22, 2.12, 2.25]), 2.15); return ((s / w) ** n + (np.abs(c) / D) ** n) ** (-1 / n)
