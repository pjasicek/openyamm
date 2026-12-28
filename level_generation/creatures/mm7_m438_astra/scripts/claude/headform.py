"""Claude round, step 2b: the head remodelled as one volume after the enlarged sprite (review pass 1, points 1 and 2). Astra's detailed head becomes a signed distance field; the second hollow in the cheek and the old dent
in the scalp are closed, the right socket is opened, nose, gums, jaw, bone patch and cheek wound are modelled in it. Run with claude_shared/partuv_venv/bin/python. Writes work/c/head_raw.npz (mm, bind, already warped; mat per point)."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from common import *
try: import igl                    # only the volume itself needs it; the shapes below are also used by skin.py and assemble.py
except ImportError: igl = None
def sdist(q, v, f): return igl.signed_distance(q, v, f.astype('i4'), sign_type=igl.SIGNED_DISTANCE_TYPE_FAST_WINDING_NUMBER)[0]
def grid(lo, hi, h): n = np.ceil((np.array(hi) - lo) / h).astype(int) + 1; ax = [lo[i] + np.arange(n[i]) * h for i in range(3)]; z, y, x = np.meshgrid(ax[2], ax[1], ax[0], indexing='ij'); return n, np.c_[x.ravel(), y.ravel(), z.ravel()], ax
def field(v, f, lo, hi, h, band=14.):
    """Signed distance on a fine grid: exact near the surface, coarse far from it."""
    from scipy.interpolate import RegularGridInterpolator as I
    n0, g0, ax = grid(lo, np.array(hi) + 5, 5.); s0 = sdist(g0, v, f).reshape(n0[2], n0[1], n0[0]); n, g, _ = grid(lo, hi, h); s = I((ax[2], ax[1], ax[0]), s0)(g[:, ::-1]); k = np.abs(s) < band; s[k] = sdist(g[k], v, f); return n, g, s
def surface(n, g, s, name=''):
    v, t, _ = igl.marching_cubes(np.ascontiguousarray(s), np.ascontiguousarray(g), int(n[0]), int(n[1]), int(n[2]), 0.0); t = t if np.einsum('ij,ij->', v[t[:, 0]], np.cross(v[t[:, 1]], v[t[:, 2]])) > 0 else t[:, ::-1]; print(name, 'grid', n, len(v), 'points', len(t), 'triangles'); return v, t.astype(int)
def su(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def sm(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.maximum(a, b) + h * h * k * .25
def ell(g, c, r, R=None):
    """About the distance to an ellipsoid (centre, half axes, optional rows of axes)."""
    q = (g - c) if R is None else (g - c) @ np.asarray(R, float).T; r = np.asarray(r, float); k0 = np.linalg.norm(q / r, axis=1); k1 = np.linalg.norm(q / r ** 2, axis=1); return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
def chain(g, pts, k=4):
    s = np.full(len(g), 1e3); q = np.asarray(pts, float)
    for a, b in zip(q[:-1], q[1:]): d = b[:3] - a[:3]; t = np.clip((g - a[:3]) @ d / max(d @ d, 1e-9), 0, 1); s = su(s, np.linalg.norm(g - a[:3] - t[:, None] * d, axis=1) - a[3] - (b[3] - a[3]) * t, k)
    return s
SOCK = np.array([-33., -98, 1634]); PATCH = np.array([-80., -52, 1696]); CHEEK = np.array([-66., -66, 1584])
SROT = [[.985, 0, .17], [0, 1, 0], [-.17, 0, .985]]; NOSE = np.array([0., -110, 1599]); RIM = [(-54, -86, 1624, 3.5), (-44, -99, 1618, 5), (-31, -105, 1616.5, 5.5), (-19, -106, 1620, 4)]
def patch(q, wob, w2): a, b = q[:, 1] - PATCH[1], q[:, 2] - PATCH[2]; e = np.hypot((a * .97 - b * .24) / 42, (b * .97 + a * .24) / 17) + .13 * wob + .03 * w2; return np.where(q[:, 0] < -20, e, 9)
def cheek(q, wob, w2): a, b = q[:, 1] - CHEEK[1], q[:, 2] - CHEEK[2]; e = np.hypot((a + .25 * b) / 15, b / 20) + .15 * wob + .04 * w2; return np.where(q[:, 0] < -25, e, 9)
def teeth(q):
    """Three back teeth and the edge of the jaw in the cheek wound (distance)."""
    x0 = -64.; return np.min([ell(q, (x0 - .22 * (dy + 8), CHEEK[1] + dy, CHEEK[2] + dz), (9, 4.3, 6.5)) for dy, dz in ((-9.5, 6), (-.5, 5), (8, 3.5))] + [chain(q, [(-60, CHEEK[1] - 11, CHEEK[2] - 8, 5), (-65, CHEEK[1] + 9, CHEEK[2] - 11, 5.5)], 3)], 0)
def lip(v):
    """The upper lip stood out like a beak in profile (12 mm before the nose stub): it goes back, thickness and folds stay. A cut through the volume opened the cheeks, because the lip is a thin sheet."""
    v = np.array(v, float); x, y, z = v.T; v[:, 1] += 9.5 * ss(40, 12, np.abs(x)) * bell(z, 1570, 9) * ss(-98, -124, y); return v
def main():
    d = np.load(W / 'astra/skin_high.npz'); v = d['v'] * 1000; f = d['f'].astype(int); v = warp(v, 'body'); f = f[(v[f][:, :, 2] > 1440).all(1)]; u, f = np.unique(f, return_inverse=True); f = f.reshape(-1, 3); v = jaw(v[u])
    lo, hi = np.array([-112., -150, 1478]), np.array([112., 104, 1762]); h = .9; ca = N / 'head_sdf.npy'; n, g, _ = grid(lo, hi, h); s = np.load(ca).astype(float) if ca.exists() else field(v, f, lo, hi, h)[2]; np.save(ca, s.astype('f4')); s = np.where(g[:, 2] < 1482, 5., s); x, y, z = g.T; near = np.abs(s) < 45
    # the old dent in the scalp goes: the same place of the other half of the head
    m = ss(.05, .3, np.exp(-(((y + 50) / 52) ** 4 + ((z - 1694) / 40) ** 4))) * (x < -22) * near; k = np.flatnonzero(m > 0); mi = sdist(g[k] * [-1, 1, 1], v, f); s[k] = s[k] * (1 - m[k]) + mi * m[k]
    wob = noise(g[near], 1 / 15, 501, 2); w2 = noise(g[near], 1 / 5, 502, 2); q = g[near]; t = s[near]; mat = np.full(len(q), 3)
    # ---- cheeks: the hollow under his right cheekbone read as a second eye socket; both cheeks are filled to a gaunt but whole surface
    for c in ([(-40, -89, 1601, 9), (-52, -78, 1602, 11), (-63, -60, 1601, 11)], [(-42, -85, 1588, 9), (-53, -72, 1588, 12), (-61, -56, 1586, 11)], [(-46, -74, 1574, 10), (-55, -58, 1568, 12)], [(48, -78, 1594, 10), (57, -64, 1592, 11), (62, -52, 1590, 10)], [(48, -72, 1578, 9), (56, -58, 1574, 11)]): t = su(t, chain(q, c, 8), 16.)
    # ---- right eye: one deep empty hole under the band; torn lower rim of flesh
    sock = ell(q, SOCK, (22, 46, 14.5), SROT) + 1.6 * wob + .8 * w2; t = sm(t, -sock, 5.)
    rim = chain(q, RIM, 3) + 1.5 * w2; t = su(t, rim, 5.)
    # ---- nose: a stub of bridge and septum, torn flesh round two uneven openings instead of a clean skull hole
    t = su(t, chain(q, [(0, -104, 1632, 7), (1, -114, 1616, 7.5), (2, -117, 1606, 5.5)], 4) + 1.2 * w2, 6.); t = su(t, chain(q, [(2, -112, 1606, 3.2), (1, -110, 1592, 3.4), (0, -112, 1582, 4.5)], 3) + .8 * w2, 4.)
    t = su(t, chain(q, [(-14, -100, 1606, 5.5), (-17, -103, 1594, 6), (-12, -108, 1583, 5.5), (0, -112, 1579, 4.5), (12, -109, 1584, 6), (16, -104, 1597, 6.5), (12, -103, 1609, 6)], 4) + 1.7 * w2 + 1.0 * wob, 6.)
    t = su(t, ell(q, (0, -54, 1590), (34, 45, 58)), 2.)          # the hollow behind nose and mouth is closed, or one looks through the nostrils at the inside of the neck
    t = sm(t, -(ell(q, (-6.5, -112, 1595), (5.6, 16, 8.5)) + .9 * w2), 2.); t = sm(t, -(ell(q, (7.5, -113, 1593), (3.6, 13, 5.5)) + .7 * w2), 2.)
    # ---- gums behind the teeth
    t = su(t, chain(q, [(-26, -100, 1572, 5), (-10, -112, 1574, 6), (0, -114, 1574, 6), (12, -112, 1574, 6), (26, -101, 1573, 5)], 4) + .5 * w2, 3.); t = su(t, chain(q, [(-22, -100, 1536, 5), (-8, -111, 1534.5, 6), (8, -111, 1534.5, 6), (22, -100, 1536, 5)], 4) + .5 * w2, 3.)
    # ---- bare bone in the scalp above the band, a torn rim round it
    e = patch(q, wob, w2); t = t + 2.4 * ss(1.02, .90, e) - 1.1 * bell(e, 1.12, .09) * (.8 + .4 * wob)
    # ---- cheek: shallow wound, jaw bone and three back teeth seated in it
    e2 = cheek(q, wob, w2); t = t + 5.0 * ss(1.02, .72, e2) - 1.2 * bell(e2, 1.14, .12) * (.8 + .4 * wob); t = su(t, np.where(e2 < 1.1, teeth(q), 99), 1.5); s[near] = t
    v, f = surface(n, g, s, 'head'); keep = (v[f][:, :, 2] > 1484).all(1); f = f[keep]; u, f = np.unique(f, return_inverse=True); f = f.reshape(-1, 3); v = v[u]
    import scipy.sparse as sp
    lab = sp.csgraph.connected_components(sp.coo_matrix((np.ones(3 * len(f)), (f.ravel(), f[:, [1, 2, 0]].ravel())), (len(v),) * 2), directed=False)[1]; k = lab == np.bincount(lab).argmax(); f = f[k[f].all(1)]; u, f = np.unique(f, return_inverse=True); f = f.reshape(-1, 3); v = v[u]
    from meshops import taubin
    v = lip(taubin(v, f, 4)); np.savez(N / 'head_raw.npz', v=v, f=f.astype('i4')); print('head', len(v), len(f), v.min(0).round(), v.max(0).round())
if __name__ == '__main__': main()
