"""Preview colours per pixel from rest positions; the textures are not made yet. Tiers differ only in cloth, belts and bands."""
from geo import *
def paint(kinds):
    kinds = np.asarray(kinds).astype(str); is_ = lambda n: np.char.startswith(kinds, n); sk, ey, lo, ca, fu, ab = is_('Skin'), is_('Eye.'), is_('Loin'), is_('Cape') | is_('Collar'), is_('HipFur') | is_('Legging'), is_('ArmBand'); H = 1.07
    def f(p, i, c):
        c = np.array(c, float); ax = np.abs(p[:, 0]); x, y, z = p.T; k = sk[i]
        hd = k & (y < -.03) & (z > 1.45); sl = 1.5190 - .13 * np.maximum(ax - .010, 0); top = .0112 - .0018 * np.exp(-(ax / .0022) ** 2); r = (ax / .0228) ** 2.0 + (np.abs(z - sl) / np.where(z > sl, top, .0142)) ** 1.9; w = (hd * ss(1.12, .72, r))[:, None] * .62; c = c * (1 - w) + c * np.array([1.06, .95, 1.0]) * w; ln = (hd * ss(.0011, .0002, np.abs(z - sl)) * (ax < .0215))[:, None] * .55; c = c * (1 - ln)
        bz = np.interp(ax, [.012, .020, .036, .044, .052], [1.5915, 1.5945, 1.5990, 1.5990, 1.5955]); bw = np.interp(ax, [.012, .018, .036, .052], [.0040, .0050, .0043, .0018]); hair = .86 + .14 * np.sin(2600 * (z - .5 * ax) + 900 * ax); w = (hd * ss(1.3, .25, np.abs(z - bz) / bw) * ss(.0105, .0155, ax) * ss(.053, .046, ax) * hair)[:, None] * .55; c = c * (1 - w) + np.array([.075, .045, .035]) * w
        un_ = k & (z < np.where(y < 0, .887, .93)) & (z > .72) & (ax < .075 - .0 * z) & (z > .80 - .0 * ax); c[un_ & (ax < .030 + .55 * np.maximum(z - .80, 0))] = (.09, .10, .08)
        e = ey[i]; r = np.hypot(ax - .0302, z - 1.5825); c[e] = (.80, .76, .70); c[e & (r < .0054)] = (.17, .09, .05); c[e & (r < .0023)] = (.02, .02, .02)
        l = lo[i]; w = (ax > .074 + .02 * ss(.9, .3, z)) | ((y < 0) & (x > .050 - .03 * np.sin(5 * z))) | (z < .325 + .012 * np.sin(40 * x)); c[l] = (.075, .085, .065); c[l & w] = (.22, .33, .10); g = l & (((x / .055) ** 2 + ((z - .40) / .055) ** 2) < 1) & (y > 0); c[g] = (.24, .36, .11)
        n = np.sin(311 * x + 97 * z) * np.sin(173 * y - 61 * z) * .5 + np.sin(77 * x + 41 * y - 53 * z) * .5; q = ca[i] | fu[i]; c[q] *= (1 + .10 * n[q])[:, None]; a = ab[i]; c[a & (np.sin(150 * z + 60 * x) > .55)] = (.55, .47, .12); return np.clip(c, 0, 1)
    return f
