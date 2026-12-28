"""The outline of the cuirass, sprite pixels: half width, front and back depth over the height h above the waist; signed distance of the barrel."""
from geo import *; from sdf import *
def tab(t): t = np.array(t, float); hh = np.linspace(-12, 52, 260); from_ = spline(np.c_[t[:, 0], t[:, 1], 0 * t[:, 0]], 600); return lambda h: np.interp(h, from_[:, 0], from_[:, 1])
W = tab([(-12, 17.0), (-4, 16.4), (3, 15.4), (10, 15.4), (16, 17.6), (22, 19.6), (28, 19.9), (34, 19.3), (40, 17.8), (44, 15.7), (47, 12.4), (49, 8.6), (50.5, 2)])
FR = tab([(-12, 18.4), (-6, 17.4), (0, 16.2), (8, 15.6), (14, 16.2), (22, 17.2), (28, 17.4), (34, 16.2), (39, 13.9), (42.5, 11.4), (46, 8.0), (49, 4.5), (50.5, 1)])
BK = tab([(-12, 17.4), (-4, 15.8), (3, 13.6), (8, 12.8), (16, 13.6), (28, 15.2), (36, 14.7), (42, 13.3), (46, 11.0), (48.5, 7.5), (50.5, 1)])
def body(x, f, h):
    w, a, b = W(h), FR(h), BK(h); r = np.where(f > 0, a, b); n = 2.35; q = (np.abs(x / w) ** n + np.abs(f / r) ** n) ** (1 / n); return (q - 1) * np.minimum(w, r) * .9
