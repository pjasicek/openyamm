"""The line of the vertebrae's centres (the numbers of trunk.py, without its sculpting): at(z), up(z), heights of neck, back and low back."""
import numpy as np
from sdf import spline
COL = np.array([(0, .022, .930), (0, .020, .960), (0, .016, .990), (0, .014, 1.020), (0, .018, 1.060), (0, .030, 1.110), (0, .036, 1.155), (0, .024, 1.205), (0, .001, 1.245), (0, -.022, 1.278), (0, -.034, 1.310), (0, -.0435, 1.350), (0, -.0525, 1.390), (0, -.0610, 1.428), (0, -.0670, 1.456)]); col_ = spline(COL, 600)
def at(z): return np.array([np.interp(z, col_[:, 2], col_[:, i]) for i in range(3)])
def up(z): d = at(z + .004) - at(z - .004); return d / np.linalg.norm(d)
LUM = [.9560, .9765, .9975, 1.0185]; NEC = [1.2765 + .0246 * i for i in range(7)]
