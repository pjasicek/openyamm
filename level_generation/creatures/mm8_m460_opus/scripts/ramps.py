"""ramp(lum, points): a region ramp (region_variants.py) through three native sRGB tones: the 10th, 50th and 90th percentile of the region's painted brightness get the sprite's dark, middle and light tone."""
import numpy as np
lin_ = lambda v: np.where(np.asarray(v, float) <= .04045, np.asarray(v, float) / 12.92, ((np.asarray(v, float) + .055) / 1.055) ** 2.4)
def ramp(lum, points):
    lo, hi = np.percentile(lum, [.5, 99.5]); hi = max(hi, lo + 1e-3); x = np.linspace(lo, hi, 16); a = np.percentile(lum, [10, 50, 90]); a = np.maximum.accumulate(a + np.arange(3) * 1e-5); C = np.log(np.maximum(lin_(np.array(points) / 255.), 1e-4)); X = np.log(np.maximum(x, 1e-4)); A = np.log(np.maximum(a, 1e-4))
    o = np.stack([np.interp(X, A, C[:, j]) + np.where(X < A[0], (X - A[0]) * .8, 0) + np.where(X > A[2], (X - A[2]) * .7, 0) for j in range(3)], 1); return dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(np.exp(o), 0, .92), 6).tolist())
