"""Gold weave of the robe: short crossing strokes set evenly over the cloth in space (no chart borders, no patches)."""
import numpy as np
from scipy.spatial import cKDTree
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def even(p, d, r):
    """points of p about d apart: darts thrown in random order, a taken place blocks its surroundings"""
    c = p[r.permutation(len(p))[:min(len(p), 400000)]]; c = c[np.unique(np.floor(c / (d * .45)).astype(int), axis=0, return_index=True)[1]]; c = c[r.permutation(len(c))]; nb = cKDTree(c).query_ball_point(c, d, workers=6); ok = np.ones(len(c), bool)
    for i in range(len(c)):
        if ok[i]: n = np.array(nb[i]); ok[n[n > i]] = False
    return c[ok]
def weave(p, nor, K, seed=11):
    """height 0..1 of the thread at each point, and the random number 0..1 of the stroke on top (which decides whether it is a gold one)"""
    r = np.random.default_rng(seed); H = np.zeros(len(p)); G = np.zeros(len(p)); Z = np.full(len(p), -1.); tr = cKDTree(p)
    for sgn in (1, -1):
        c = even(p, K['gap'], r); n = nor[tr.query(c, workers=6)[1]]; t = np.cross([0, 0, 1], n); t /= np.maximum(np.linalg.norm(t, axis=1), 1e-6)[:, None]; up = np.cross(n, t); a = np.radians(sgn * K['angle'] + r.normal(0, K['jitter'], len(c)))[:, None]; d = np.cos(a) * t + np.sin(a) * up; s = np.cross(n, d)
        L = K['long'] / 2 * r.uniform(.75, 1.15, len(c)); w = K['wide'] / 2 * r.uniform(.85, 1.15, len(c)); g = r.random(len(c)); z = r.random(len(c)); kt = cKDTree(c)
        for i in range(0, len(p), 200000):
            q = p[i:i + 200000]; dd, j = kt.query(q, 14, workers=6); e = q[:, None] - c[j]; u = (e * d[j]).sum(2) / L[j]; v = (e * s[j]).sum(2) / w[j] + .35 * (u * u - .4) * np.where(z[j] > .5, 1, -1); h = np.clip(1 - u * u, 0, 1) ** .5 * np.clip(1.15 - v * v, 0, 1) * (np.abs((e * n[j]).sum(2)) < .012) * ((nor[i:i + 200000][:, None] * n[j]).sum(2) > .2)
            on = np.where(h > .30, z[j], -1.); b = on.argmax(1); k = np.arange(len(q)); top = on[k, b]; m = top > Z[i:i + 200000]; ii = np.flatnonzero(m) + i; H[ii] = np.maximum(h[k, b][m], .3); G[ii] = g[j[k, b]][m]; Z[ii] = top[m]
    return H, G
