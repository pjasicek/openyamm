"""ear.py: real ears for the detailed skin (28 Dec, order "ears and expression"): rolled outer rim, inner fold, deep hollow, flap in front of it, lobe that runs into the cheek. Outline, height and lean are those of the old leaf ears (measured from the sprite).
build(v, f): detailed skin without the leaves, with the new ears. Everything for his left side (+x) and mirrored. All places in metres, (y, z) seen from the side."""
from geo import *
import sdf
from scipy.interpolate import RBFInterpolator, UnivariateSpline
from scipy.ndimage import distance_transform_edt, gaussian_filter
mm = 1e-3; H = .45 * mm
OUT = np.array([[-107, 1726.0], [-113.5, 1729.5], [-116.5, 1738], [-117, 1752], [-116.6, 1770], [-115.6, 1788], [-113.0, 1802], [-109, 1815.5], [-104.2, 1828], [-98.6, 1839.5], [-93.4, 1847.6], [-91.0, 1848.0], [-88.8, 1843], [-86.0, 1831], [-83.3, 1816], [-81.2, 1800], [-80.6, 1784], [-81.6, 1768], [-84.6, 1753], [-90.0, 1739.5], [-98.0, 1729.0]]) * mm
RIM = np.array([[-103.4, 1768, 1.0, -5.0], [-108.5, 1772.0, 2.0, -1.0], [-113.4, 1779, 2.4, 1.2], [-113.0, 1790, 2.4, 2.0], [-110.2, 1802, 2.3, 2.3], [-105.8, 1815, 2.1, 2.3], [-100.7, 1828, 1.8, 2.0], [-95.4, 1839, 1.4, 1.3], [-91.6, 1845.0, 1.05, .6], [-89.8, 1840, 1.35, .9], [-88.0, 1829, 1.8, 1.7], [-85.8, 1815, 2.2, 2.3], [-84.0, 1800, 2.5, 2.6], [-83.4, 1785, 2.6, 2.7], [-84.5, 1770, 2.6, 2.4], [-87.7, 1755.5, 2.5, 1.7], [-92.8, 1743.5, 2.5, .8], [-98.6, 1735, 2.5, .1]])      # y, z, radius, how far it stands out of the plate, all mm
FOLD = np.array([[-107.5, 1743.0, 1.6, .2], [-102.5, 1745.0, 2.5, 1.2], [-97.0, 1751, 2.6, 1.9], [-93.6, 1762, 2.6, 2.1], [-92.6, 1775, 2.6, 2.1], [-93.8, 1787, 2.4, 1.8], [-97.0, 1798, 1.9, .9], [-100.4, 1808, 1.0, -1.2]])      # the inner fold
FORK = np.array([[-93.4, 1786, 2.2, 1.5], [-92.6, 1799, 1.8, .7], [-93.0, 1813, .9, -1.4]])
CROP = np.vstack([OUT[2:-1], np.array([[-104, 1720], [-113, 1717], [-122, 1720], [-126, 1730], [-123, 1743]]) * mm])      # what is built anew
def side(v, s): return np.asarray(v, float) * [s, 1, 1]
def build(v, f, H=H, one=False, soft=0):
    """one: only his left ear with the skin round it (for the game meshes); soft (mm): fine relief rounded off, no pit"""
    f = tri(f); v = np.asarray(v, float); o = []
    # the leaf's middle surface and the skull below it, from his left side
    T = Tree(v, f); g = np.stack(np.meshgrid(np.arange(-.160, -.040, .002), np.arange(1.690, 1.880, .002)), -1).reshape(-1, 2); first = lambda q: .3 - T.ray(np.c_[np.full(len(q), .3), q], (-1, 0, 0))[0]
    from scipy.spatial import cKDTree
    poly = spline(np.vstack([OUT, OUT[:1]]), 400); pa = Poly(poly); cp = Poly(CROP); kt = cKDTree(np.concatenate([np.linspace(a, b, 60) for a, b in zip(CROP, np.roll(CROP, -1, 0))])); lim = lambda q, r: cp.has(q) | (kt.query(q)[0] < r); ins = pa.has(g); near = lim(g, .006); x = first(g)
    A = lambda q: np.c_[np.ones(len(q)), (q - [-.1, 1.785]) * 20, ((q - [-.1, 1.785]) * 20) ** 2, ((q - [-.1, 1.785]) * 20).prod(1)]; k = ins & (x > .078); c = np.linalg.lstsq(A(g[k]), x[k], rcond=None)[0]
    for _ in range(6): r = x[k] - A(g[k]) @ c; w = 1 / (1 + (r / .002) ** 2); c = np.linalg.lstsq(A(g[k]) * w[:, None], x[k] * w, rcond=None)[0]
    print('leaf, rest mm', (np.abs(r).mean() * 1e3).round(2)); far = ~near & (np.minimum(np.abs(g[:, 0] + .1), 1) < .06); sk = RBFInterpolator(g[far][::2], x[far][::2], smoothing=1e-9, kernel='thin_plate_spline')
    F = sdf.Field((.055, -.140, 1.700), (.130, -.060, 1.862), H); X, Y, Z = F.ax; yz = np.stack(np.meshgrid(Y, Z, indexing='ij'), -1).reshape(-1, 2).astype(float); sh = (len(Y), len(Z)); m = (A(yz) @ c).reshape(sh); gs = sk(yz).reshape(sh)
    inn = pa.has(yz).reshape(sh); d2 = np.where(inn, -distance_transform_edt(inn), distance_transform_edt(~inn)) * H; d2 = gaussian_filter(d2, 1.2)
    def lines(P_, n=160):      # distance in the side view to a drawn line, and what the line says there (radius, height)
        q = np.array([UnivariateSpline(np.linspace(0, 1, len(P_)), P_[:, j], k=min(3, len(P_) - 1), s=0)(np.linspace(0, 1, n)) for j in range(4)]).T * mm; d, i = cKDTree(q[:, :2]).query(yz); return d.reshape(sh), q[i, 2].reshape(sh), q[i, 3].reshape(sh), q
    bump = lambda y, z, ry, rz, p=1.: np.exp(-(((yz[:, 0] / mm - y) / ry) ** 2 + ((yz[:, 1] / mm - z) / rz) ** 2) ** p).reshape(sh)
    dr = lines(RIM)[0]; edge = ss(0, -.0045, d2)
    hollow = 9.0 * bump(-104.4, 1757, 7.6, 11.0, 1.7) + 5.2 * bump(-105.6, 1783, 5.4, 9.5, 1.5) + 2.6 * bump(-99.5, 1816, 6.0, 19, 1.3) + 3.0 * bump(-88.0, 1778, 2.7, 25, 1.5)      # shell, small upper shell, trough to the tip, trough inside the back rim
    a = (.6 - hollow * edge) * mm; b = np.minimum(-1.5 * mm * np.ones(sh), a - 1.9 * mm); lob = bump(-105, 1734, 10, 8); a = a + 1.9 * mm * lob; b = b - 1.6 * mm * lob
    sl = np.sqrt(1 + np.sum(np.array(np.gradient(m, H)) ** 2, 0)); X3 = X[:, None, None].astype(float); smax = lambda p, q, k: -sdf.smin(-p, -q, k)
    d = smax(smax((X3 - (m + a)) / sl, ((m + b) - X3) / sl, 1.2 * mm), np.broadcast_to(d2, X3.shape[:1] + sh), 1.8 * mm)
    def rope(P_, k):
        nonlocal d
        q = lines(P_)[3]; mx = (A(q[:, :2]) @ c); pts = np.c_[mx + q[:, 3], q[:, :2]]; t = sdf.tube(pts, q[:, 2]); s_ = F.sl(t, .008); e = t.fn(X[s_[0]][:, None, None], Y[s_[1]][None, :, None], Z[s_[2]][None, None, :]); d[s_] = sdf.smin(d[s_], e, k)
    rope(RIM, 1.5 * mm); rope(FOLD, 2.4 * mm); rope(FORK, 2.4 * mm)
    at = lambda y, z, h_: (float((A(np.array([[y, z]]) * mm) @ c)[0]) + h_ * mm, y * mm, z * mm)
    def blob(p, r, k, rot=None):
        nonlocal d
        t = sdf.ell(p, np.array(r) * mm, rot); s_ = F.sl(t, .008); e = t.fn(X[s_[0]][:, None, None], Y[s_[1]][None, :, None], Z[s_[2]][None, None, :]); d[s_] = sdf.smin(d[s_], e, k)
    blob(at(-113.2, 1759, .2), (3.4, 4.8, 7.2), 2.6 * mm, (0, 0, -20)); blob(at(-101, 1746.5, 1.0), (2.2, 3.4, 2.8), 2.5 * mm); blob(at(-106, 1734.5, .0), (3.6, 7.0, 7.0), 4 * mm); blob((.0775, -.1130, 1.7360), (5.0, 7.0, 7.5), 7 * mm); blob(at(-115.5, 1746.5, -1.6), (3.0, 4.6, 7.5), 4 * mm)      # flap in front, the small knob opposite, lobe, the bridge from flap to lobe that closes the notch towards the cheek
    gsl = np.sqrt(1 + np.sum(np.array(np.gradient(gs, H)) ** 2, 0)); head = (X3 - gs) / gsl; F.d = sdf.smin(d, head, 5.5 * mm).astype('f4')
    # the way into the head: a dark pit behind the flap
    t = sdf.tube(np.array([at(-108.5, 1757, -4.0), (.076, -.1085, 1.757)]), np.array([2.4, 1.9]) * mm); soft or F.cut(t, k=2.5 * mm)
    F.d = gaussian_filter(F.d, (soft or .36) * mm / H); V_, Q = F.mesh(); Q = tri(Q); ce = V_[Q].mean(1); open_ = (ce[:, 0] > .0565) & (ce[:, 1] > -.1392) & (ce[:, 1] < -.0608) & (ce[:, 2] > 1.7008) & (ce[:, 2] < 1.8612); k = lim(ce[:, 1:], .0075) & open_; Q = Q[k]
    oc = v[f].mean(1); gone = lim(oc[:, 1:], .0055) & (np.abs(oc[:, 0]) > .058)
    V_, Q = V_[np.unique(Q)], np.unique(Q, return_inverse=True)[1].reshape(-1, 3)
    if one: return V_, Q
    print('ear', len(Q), 'triangles, height', np.ptp(V_[:, 2]).round(4), 'x', V_[:, 0].max().round(4)); n = len(v); mv = V_ * [-1, 1, 1]
    return np.vstack([v, V_, mv]), np.vstack([f[~gone], Q + n, Q[:, ::-1] + n + len(V_)]), n, dict(poly=poly, c=c, skull=sk, plate=A)
if __name__ == '__main__':
    z = np.load(P / 'work/frozen/skinlid.npz'); v, f, n, _ = build(z['Skin|v'], z['Skin|f']); np.savez(P / 'work/tmp/r4/skin_ear.npz', **{'Skin|v': v, 'Skin|f': f}); print(len(f))
