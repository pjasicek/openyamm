"""Horn, claw, tooth and spike as a closed tapered tube along a spline, with rings where asked."""
from geo import *
def horn(p, r, S=12, n=14, ring=0., nr=7, sq=1., up=(0, 0, 1), sink=.012, base=True):
    """p control points, r radii; ring: depth of the growth rings in metres, nr rings on the lower two thirds; the base goes `sink` into the skin"""
    p = np.asarray(p, float); p = np.vstack([p[0] - un(p[1] - p[0]) * sink, p]); r = np.r_[r[0], r]; c = spline(p, n); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; u = np.linspace(0, 1, n); rr = np.interp(u, L / L[-1], r); rr = rr * 1.
    if ring: x = (u - .12) / .62; rr = rr - ring * np.clip(1 - x, 0, 1) * (x > 0) * (.5 - .5 * np.cos(2 * math.pi * x * nr)) ** 2 * (rr / rr.max())
    v, f = tube(c, rr, S, un(np.cross(np.cross(c[-1] - c[0], up), c[-1] - c[0])) if abs(un(c[-1] - c[0]) @ un(up)) < .98 else (0, 1, 0), sq=sq)
    if not base: c0 = n * S; f = [[i - (i > c0) for i in q] for q in f if c0 not in q]; v = np.delete(v, c0, 0)      # the sunk end is never seen
    return v, f
