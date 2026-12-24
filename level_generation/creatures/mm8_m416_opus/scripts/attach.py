"""The carried things in the model's axes (z up, metres): crossbow with its handle lengthened so that a whole hand holds it, bolt, two string halves, quiver. Read by rig_mesh.py, grip.py and the exports."""
from geo import *
from glb import Glb, UP, A_
HC, HA = np.array([0, -.0052, -.0019]), un(np.array([0, .937, .350])); LONG = .066                     # the handle: a point on its axis, its direction away from the stock, what is added
TIP = {'L': np.array([-.242, -.079, .225]), 'R': np.array([.242, -.079, .225])}; NUT = np.array([0, -.081, .0905])      # ends of the bow, the nut
def crossbow():
    g = Glb(A_ / 'mm8_m416_crossbow.glb'); v, f, u, _, _ = g.mesh(); v = v @ UP.T; w, inv = np.unique(np.round(v, 5), axis=0, return_inverse=True); inv = inv.ravel(); import scipy.sparse as sp
    e = edges([list(inv[x]) for x in f]); _, l = sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(e)), e.T), (len(w),) * 2)); q = v - HC; s = q @ HA; r = np.linalg.norm(q - np.outer(s, HA), axis=1); lb = l[inv]; k = [i for i in range(lb.max() + 1) if r[lb == i].max() < .0195 and np.ptp(s[lb == i]) > .09][0]; m = (lb == k) & (s > .02); v = v.copy(); ax_ = HC + np.outer(s, HA); g = (1 - .33 * ss(.016, .030, s))[:, None]; v[m] = (ax_ + (v - ax_) * g)[m]; v[m] += HA * (LONG * ss(.02, .045, s[m]))[:, None]; return v, np.asarray(f), u, g
def simple(n): g = Glb(A_ / f'mm8_m416_{n}.glb'); v, f, u, _, _ = g.mesh(); return v @ UP.T, np.asarray(f), u, g
def strand(k, to=NUT):
    """matrix of a string half: y runs from the bow's end to `to`, y scaled to the length"""
    a = TIP[k]; y = np.asarray(to, float) - a; l = np.linalg.norm(y); y = y / l; x = un(np.cross(y, [0, 1., 0])); return np.c_[x, y * l, np.cross(x, y)], a

_S = {}
def carried(r, X, R, p, bolt=None, pull=None):
    """puts the bolt (scale 0..1 about its nock) and the string halves (pull 1 = on the nut, 0 = snapped straight) where they belong; X (n, verts, 3) from r.skin"""
    if bolt is None: return X
    pt = r.g['parts'][r.g['part']]; H = r.ix['Crossbow']
    if not _S: _S.update({k: simple(k)[0] for k in ('bolt', 'string_l', 'string_r')}); _S['bolt'] = np.unique(np.round(_S['bolt'], 6), axis=0)
    for i in range(len(X)):
        w = lambda q: q @ R[i, H].T + p[i, H]; b = NOCK + (_S['bolt'] - NOCK) * bolt[i]; X[i, pt == 'X.Bolt'] = w(b)
        for k in 'LR': M, a = strand(k, STRAIGHT + (NUT - STRAIGHT) * pull[i]); X[i, pt == 'X.String' + k] = w(_S['string_' + k.lower()] @ UP @ M.T + a)
    return X
NOCK = np.array([0, -.088, .0905]); STRAIGHT = np.array([0, -.079, .225])
