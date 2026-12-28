"""softplaces.py [test]: after the UV freeze. Two places of the game mesh are smoothed in the bind shape: the knob at both sides of the neck (an angular collar from the front) and the crook of the left elbow (a corner in the outline when the arm bends);
the weights round the elbow get a wider band. Topology, UVs and the baked tangent normals stay: the detailed skin moves with the game triangles, so its slope against them does not change.
Reads work/f2/body_paint.npz (the shape the pictures were painted on, made at the first run), writes work/f2/body.npz and work/body.npz."""
from tx import *
import scipy.sparse as sp, shutil
from scipy.sparse.linalg import splu
src = F2 / 'body_paint.npz'
if not src.exists(): shutil.copyfile(F2 / 'body.npz', src)
g = dict(np.load(src)); v = g['v'].astype(float) * 1000; f = g['f'].astype(int); pt = g['part']; u, inv = np.unique(np.round(v, 2), axis=0, return_inverse=True); inv = inv.ravel(); n = len(u); pos = np.zeros((n, 3)); pos[inv] = v
def lap(sel):
    t = inv[f[sel]]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; L_ = sp.lil_matrix((n, n)).tocsr(); ar = np.zeros(n)
    for a, b, c in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
        p, q = pos[t[:, a]] - pos[t[:, c]], pos[t[:, b]] - pos[t[:, c]]; cr = np.linalg.norm(np.cross(p, q), axis=1); w = np.clip((p * q).sum(1) / np.maximum(cr, 1e-6), .02, 5) / 2; L_ = L_ + sp.coo_matrix((np.r_[w, w], (np.r_[t[:, a], t[:, b]], np.r_[t[:, b], t[:, a]])), (n, n)); np.add.at(ar, t[:, a], cr / 6)
    return sp.diags(np.asarray(L_.sum(1)).ravel()) - L_, sp.diags(np.maximum(ar, 1e-3))
def calm(p, L_, M_, lam, keep): lu = splu((M_ + lam * L_).tocsc()); a = lu.solve(M_ @ p); b = lu.solve(M_ @ a); return (1 + keep) * a - keep * b
D = np.zeros((len(v), len(NAMES))); [np.add.at(D, (np.arange(len(v)), g['j'][:, b].astype(int)), g['w'][:, b]) for b in range(4)]
new = pos.copy(); rep = np.zeros(n, int); rep[inv[::-1]] = np.arange(len(v))[::-1]; Dw = D[rep]; part = np.isin(pt, ['Torso', 'Skull', 'L arm', 'Palm']); Ls, Ms_ = lap(part[f].all(1)); used = np.zeros(n, bool); used[inv[part]] = True
# neck: sides and back, between the jaw and the slope of the shoulders
x, y, z = pos.T; mk = ss(1462, 1484, z) * ss(1572, 1535, z) * ss(-62, -30, y) * ss(125, 105, np.abs(x)) * used; mk = np.maximum(mk, ss(1420, 1440, z) * ss(1505, 1488, z) * ss(-20, -45, y) * ss(88, 60, np.abs(x)) * used); nn0 = vnormals(pos, inv[f]); flat = lambda d: nn0 * (d * nn0).sum(1)[:, None] + .2 * (d - nn0 * (d * nn0).sum(1)[:, None])          # and the ledge at the root of the throat
new += flat(calm(pos, Ls, Ms_, 600., .6) - pos) * mk[:, None]
new[:, 0] *= 1 + .045 * mk * ss(-20, 0, y)          # as broad as before the smoothing
# elbow
o, a_, b_ = JP('L_Forearm', 'L_UpperArm', 'L_Hand'); ax = unit((b_ - a_)[None])[0]; t = (pos - o) @ ax; me = ss(-105, -45, t) * ss(100, 45, t) * (np.linalg.norm(np.cross(pos - o, ax), axis=1) < 95) * used
new += flat(calm(pos, Ls, Ms_, 700., .8) - pos) * me[:, None]
A = (abs(Ls) > 1e-9).astype(float); A.setdiag(0); dg = np.maximum(np.asarray(A.sum(1)).ravel(), 1); 
for _ in range(9): Dw = Dw + .6 * me[:, None] * ((A @ Dw) / dg[:, None] - Dw)
fo = vnormals(pos, inv[f]); fn_ = vnormals(new, inv[f]); mv = np.linalg.norm(new - pos, axis=1); k = mv > .02; print('neck: moved', (k & (mk > 0)).sum(), 'at most', mv[mk > 0].max().round(1), 'mm; elbow:', (k & (me > 0)).sum(), 'at most', mv[me > 0].max().round(1), 'mm')
def turn(a, b, w):
    """turns w by the smallest turn that takes a to b"""
    c = np.cross(a, b); d = (a * b).sum(1)[:, None]; return unit(w * d + np.cross(c, w) + c * (c * w).sum(1)[:, None] / (1 + d))
kv = np.isin(inv, np.flatnonzero(k)) | np.isin(inv, np.unique(inv[f][np.isin(inv[f], np.flatnonzero(k)).any(1)])); kv &= part; g['n'] = g['n'].astype(float); g['n'][kv] = turn(fo[inv[kv]], fn_[inv[kv]], unit(g['n'][kv])); g['n'] = g['n'].astype('f4')
h = part & (me[inv] > .01); D[h] = Dw[inv[h]]; j, w = four(D[h]); g['j'] = g['j'].copy(); g['w'] = g['w'].copy(); g['j'][h] = j; g['w'][h] = w; h2 = part & k[inv]; g['v'] = g['v'].copy(); g['v'][h2] = (new[inv[h2]] / 1000).astype(g['v'].dtype)
for c_ in ([139, -52, 1034], [144, -34, 1030], [129, -68, 1034]):      # the waist came half a millimetre through the waistband there and showed as a black notch
    k = np.flatnonzero((np.abs(g['v'] * 1000 - c_).max(1) < 1.2) & (g['part'] == 'Torso')); assert len(k), c_; r = g['v'][k] * [1, 1, 0]; g['v'][k] -= (r / np.linalg.norm(r, axis=1)[:, None] * .003).astype(g['v'].dtype)
mv_ = lambda x, y, z, part, d: (lambda k: (len(k) or 1 / 0) and g['v'].__setitem__(k, g['v'][k] + np.array(d, g['v'].dtype) / 1000))(np.flatnonzero((np.abs(g['v'] * 1000 - [x, y, z]).max(1) < 1.2) & (g['part'] == part)))
[mv_(x_, y_, z_, 'Shins', (9, 0, 0)) for x_, y_, z_ in ((-120.4, -3.9, 85.9), (-119.5, 9.1, 86.3))]          # the hidden lower end of the shin bone came one millimetre through the skin of the ankle: a red triangle
[mv_(x_, y_, z_, 'Wounds', (0, d_, 0)) for x_, y_, z_, d_ in ((-37.7, -40.8, 876., -26), (-42., -36.9, 905., -42), (-42.9, -35.8, 940., -42))]      # the skin behind the hole at the right hip reaches round to the inside: from above one looked past it, through him
for path in (F2 / 'body.npz', W / 'body.npz'): np.savez(path, **g)
