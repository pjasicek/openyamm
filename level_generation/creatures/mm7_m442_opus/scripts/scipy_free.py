"""Gaussian blur of a grid without scipy (Blender's Python has numpy only)."""
import numpy as np
def gauss2(a, s):
    r = int(4 * s + 1); k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum()
    for ax in (0, 1): p = np.pad(a, [(r, r) if i == ax else (0, 0) for i in (0, 1)], mode='edge'); a = np.apply_along_axis(lambda x: np.convolve(x, k, 'valid'), ax, p)
    return a
