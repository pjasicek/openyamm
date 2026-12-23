"""Paint, step 2: the painted pictures (references_repaint/<set>_<view>.png) onto the frozen UVs, seen surface only, and merged per texel.
project_paint.py [Body|Head] -> work/repaint/paint_<set>.npz (col, h = fine relief, see, part, piece, pos, nor, own), al_*.png (aligned pictures) and an alignment report.
Views in 'fold' show one side; the other side reads them mirrored. piece: 1 black panel of the jacket, 2 its trim, 3 collar inside, 4 raised strip of the trousers, 0 other."""
import json, sys
from PIL import Image
from scipy import ndimage
from scipy.optimize import minimize
from scipy.spatial import cKDTree
from geo import *
O = P / 'work/repaint'; R = P / 'references_repaint'; N = 2048; S = 1254; info = json.loads((O / 'views.json').read_text()); g = np.load(P / 'work/final.npz'); PT = np.array([str(x) for x in g['parts']]); V = g['v']; F = g['f']; FP = PT[g['part'][F[:, 0]]]; LU = np.array([.2126, .7152, .0722])
BIAS = dict(jacket=.004, top=.004, sleeve=.004, legs=.005, thigh=.005, sash=.003, boot=.004, hand=.0015, face=.0025, hair=.005); POW = dict(face=9); MARK = json.loads((P / 'scripts/face_marks.json').read_text()) if (P / 'scripts/face_marks.json').exists() else {}
def raster(p, H, W, grow=.02):
    for i, t in enumerate(p):
        lo = np.maximum(np.floor(t.min(0) - 1).astype(int), 0); hi = np.minimum(np.ceil(t.max(0) + 1).astype(int), [W, H])
        if (hi <= lo).any(): continue
        d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
        if abs(d) < 1e-9: continue
        y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]] + .5; u = ((x - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (y - t[0, 1])) / d; v = ((t[1, 0] - t[0, 0]) * (y - t[0, 1]) - (x - t[0, 0]) * (t[1, 1] - t[0, 1])) / d; m = (u > -grow) & (v > -grow) & (u + v < 1 + grow)
        if m.any(): r, c = np.nonzero(m); yield i, r + lo[1], c + lo[0], np.c_[1 - u[m] - v[m], u[m], v[m]]
def figure(im):
    a = np.asarray(im, 'f4') / 255; b = np.median(np.r_[a[:8].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)], 0); return ndimage.binary_opening(np.abs(a - b).max(2) > .06)
def warp(n, x): c = n / 2; return np.diag([1 / x[2], 1 / x[3]]), np.array([c - (c + x[0]) / x[2], c - (c + x[1]) / x[3]])
def frame(v): dr, up = un(np.array(v[0], float)), np.array(v[1], float); y = un(up - dr * (up @ dr)); return dr, np.cross(y, dr), y
def picture(s, view):
    """the painted picture moved onto its render; the render's outline"""
    im = Image.open(R / f'{s}_{view}.png').convert('RGB').resize((S, S), Image.LANCZOS)
    if s == 'face' and view in MARK: im = Image.fromarray((marked(np.asarray(im, 'f4') / 255, view) * 255).clip(0, 255).astype('u1'))
    fig, sil = figure(im), figure(Image.open(O / f'{s}_{view}.png').convert('RGB')); sm = lambda m: ndimage.gaussian_filter(m.astype('f4'), 3)[::4, ::4]; A, B = sm(fig), sm(sil)
    def cost(x): M, t = warp(len(B), [x[0] / 4, x[1] / 4, x[2], x[3]]); Mi = np.linalg.inv(M); return ((ndimage.affine_transform(A, Mi, -Mi @ t, order=1) - B) ** 2).mean()
    x = minimize(cost, [0, 0, 1, 1], method='Nelder-Mead', options=dict(initial_simplex=[[0, 0, 1, 1], [12, 0, 1, 1], [0, 12, 1, 1], [0, 0, 1.02, 1], [0, 0, 1, 1.02]], maxiter=220)).x; x = [0, 0, 1, 1] if s == 'face' and view in MARK else x; M, t = warp(S, x); Mi = np.linalg.inv(M); a = np.asarray(im, 'f4') / 255; al = np.stack([ndimage.affine_transform(a[..., c], Mi, -Mi @ t, order=1, mode='nearest') for c in range(3)], -1); mf = ndimage.affine_transform(fig.astype('f4'), Mi, -Mi @ t, order=1) > .5; iou = lambda p, q: (p & q).sum() / (p | q).sum()
    print(f'{s}_{view}: outline overlap {iou(fig, sil):.3f} -> {iou(mf, sil):.3f}, shift {x[0]:.1f},{x[1]:.1f} px, scale {x[2]:.4f},{x[3]:.4f}'); Image.fromarray((al * 255).clip(0, 255).astype('u1')).save(O / f'al_{s}_{view}.png'); return al, sil & (mf | ndimage.binary_erosion(sil, iterations=6))
def marked(a, view):
    """features of the face the painter moved: MARK[view] = [[painted x, y, render x, y], ..] in picture pixels"""
    from scipy.interpolate import RBFInterpolator
    m = np.array(MARK[view], float); e = np.linspace(0, S, 6); b = np.array([(x, y) for x in e for y in e if x in (0, S) or y in (0, S)]); src, dst = np.r_[m[:, :2], b], np.r_[m[:, 2:], b]; k = 209; q = np.linspace(0, S - 1, k); gx, gy = np.meshgrid(q, q); d = RBFInterpolator(dst, src - dst, kernel='thin_plate_spline', smoothing=1.)(np.c_[gx.ravel(), gy.ravel()]).reshape(k, k, 2); d = np.stack([ndimage.zoom(d[..., i], S / k, order=1) for i in (0, 1)], -1); y, x = np.mgrid[:S, :S]; print('face', view, 'features moved by up to', round(float(np.abs(d).max()), 1), 'px'); return np.stack([ndimage.map_coordinates(a[..., c], [y + d[..., 1], x + d[..., 0]], order=1, mode='nearest') for c in range(3)], -1)
PIC = {}
def project(s, X, Nn, pc=None):
    """colour and weight of every picture of a set at the points X with normals Nn"""
    d = info[s]; ctr, size = np.array(d['centre']), d['size']; T = F[np.isin(FP, d['show'])]
    if d.get('cut'): T = T[V[T].mean(1)[:, 0] > d['cut']]
    C, W = [], []
    for view, fr_ in d['views'].items():
        if not (R / f'{s}_{view}.png').exists(): print('missing', s, view); continue
        Y, M = X.copy(), Nn.copy(); side = d['fold'].get(view)
        if side: a = Y[:, 0] * (1 if side == 'L' else -1) < 0; Y[a, 0] *= -1; M[a, 0] *= -1
        dr, rt, up = frame(fr_); px = lambda p: np.stack([(.5 + (p - ctr) @ rt / size) * S, (.5 - (p - ctr) @ up / size) * S], -1); z = np.full((S, S), -9., 'f4'); dep = (V[T] - ctr) @ dr
        for i, r, c, b in raster(px(V[T]), S, S, 0): z[r, c] = np.maximum(z[r, c], b @ dep[i])
        z = ndimage.grey_closing(z, (5, 5)); key = (s, view); PIC.setdefault(key, picture(s, view)); al, ok = PIC[key]; e = ndimage.distance_transform_edt(ok); jump = ndimage.distance_transform_edt(np.abs(z - ndimage.minimum_filter(ndimage.median_filter(z, 3), 3)) < .02 * size); u = px(Y); co = [u[:, 1] - .5, u[:, 0] - .5]; smp = lambda m: ndimage.map_coordinates(m, co, order=1, mode='constant'); inside = (np.minimum(u.min(1), S - u.max(1)) > 2)
        vis = ((Y - ctr) @ dr > smp(z) - BIAS[s]) & inside; C.append(np.stack([smp(al[..., c]) for c in range(3)], -1)); W.append(d['pri'].get(view, 1.) * vis * ss(.12, .6, M @ dr) * ss(1.5, 6, np.minimum(smp(e), smp(jump) + 1.5)))
        if s == 'jacket' and view in ('side', 'up'):         # the vines of a panel come from one picture only, a second one would double them
            q = C[-1]; W[-1] = W[-1] * ~((pc == 1) & ((q @ LU > .36) | (q[:, 1] > q[:, 0] * 1.25)))
    return np.stack(C, 1), np.stack(W, 1)
def pieces(X, pn):
    """which piece of the detailed clothes lies under a texel"""
    H = Mesh.load(P / 'work/garments.npz').p; out = np.zeros(len(X), 'i1')
    for part, names in (('Jacket', {'Jacket.panel': 1, 'Jacket.trim': 2}), ('Collar', {'Collar': 0, 'Collar.in': 3}), ('Trousers', {'Trousers': 0, 'Stripe': 4})):
        m = np.flatnonzero(pn == part); D_ = np.stack([Tree(H[n][0], tri(H[n][1] if isinstance(H[n][1], np.ndarray) else H[n][1])).near(X[m])[0] for n in names], 1)
        if part == 'Trousers': D_[:, 1] -= .0025
        out[m] = np.array(list(names.values()))[D_.argmin(1)]
    return out
def main(which):
    q = np.load(P / f'work/geo_{which}.npz'); pos, nor = np.zeros((N, N, 3), 'f4'), np.zeros((N, N, 3), 'f4'); part = np.full((N, N), -1)
    for i, r, c, b in raster((q['uv'] * [1, -1] + [0, 1]) * N, N, N): f = q['f'][i]; pos[r, c] = b @ V[f]; nor[r, c] = b @ g['nrm'][f]; part[r, c] = g['part'][f[0]]
    own = part >= 0; X, Nn = pos[own], un(nor[own]); pn = PT[part[own]]; out = np.zeros((len(X), 3)); best = np.zeros(len(X)); pc = pieces(X, pn) if which == 'Body' else np.zeros(len(X), 'i1')
    if which == 'Body':        # inside of collar and doubled edges: nearest detailed piece looks the other way
        pass
    done = {}
    for s in ('jacket', 'top', 'sleeve', 'legs', 'thigh', 'sash', 'boot', 'hand', 'face', 'hair'):
        take = info[s]['take'] if s in info else []; take = sorted(set(take) | {n[:-2] + x for n in take if n[-2:] in ('.R', '.L') for x in ('.L', '.R')}); m = np.isin(pn, take)
        if not m.any() or not any((R / f'{s}_{v}.png').exists() for v in info[s]['views']): continue
        C, W = project(s, X[m], Nn[m], pc[m] * np.isin(pn[m], ('Jacket',))); w = W ** POW.get(s, 5); b = W.max(1); col = (C * w[..., None]).sum(1) / np.maximum(w.sum(1), 1e-12)[:, None]
        if s in ('top', 'thigh'):                              # over what the big picture already painted well: only the rest
            j = (b > .5) & (best[m] > .5); gain = np.clip(np.median(out[m][j], 0) / np.maximum(np.median(col[j], 0), .01), .75, 1.33) if j.sum() > 200 else np.ones(3); print(s, 'tone to its neighbour', gain.round(3)); t = ss(.25, .6, best[m]) * (best[m] > .05); t = np.where(b < .05, 1, t)[:, None]; out[m] = out[m] * t + col * gain * (1 - t); best[m] = np.maximum(best[m] * t[:, 0], b * (1 - t[:, 0]))
        else: out[m] = col; best[m] = b
        print(f'{which} {s}: texels {m.sum()}, seen well {(b > .5).mean():.2f}, at all {(b > .05).mean():.2f}')
    fam = np.array([n if n in ('Jacket.lining', 'Sash.lower') else n.split('.')[0] for n in PT])[part[own]]; key = np.char.add(fam.astype('U24'), np.where(np.isin(fam, ('Jacket', 'Collar')), np.char.add('/', pc.astype('U2')), '')); report = {}
    for n in np.unique(key):                              # what no picture sees: near colour of the same piece, with its own grain
        m = key == n; ok = m & (best > .35); good = ok
        if n.startswith('Jacket/1') or n.startswith('Trousers'): lu = out @ LU; good = ok & (lu < np.percentile(lu[ok], 60)) if ok.sum() > 40 else ok      # never smear thread over the plain leather
        if n == 'Jacket.lining': good = (key == 'Jacket/1') & (best > .35); lu = out @ LU; good &= lu < np.percentile(lu[good], 50) if good.sum() > 40 else good; 
        if good.sum() < 40: print('unseen', n); continue
        med = np.median(out[good], 0); bad = m & ~(best > .35); src = np.nonzero(good)[0]; keep = np.abs(out[src] - med).max(1) < .3; src = src[keep]; src = src[::max(1, len(src) // 150000)]
        if bad.any(): dd, i = cKDTree(X[src]).query(X[bad], k=24); w = 1 / (dd + .004) ** 2; base = (out[src][i] * w[..., None]).sum(1) / w.sum(1)[:, None]; gr = out[src] @ LU; gr = gr / np.median(gr); base = base * (.35 + .65 * np.clip(gr[i[:, 0]], .6, 1.4))[:, None]; t = ss(.1, .35, best[bad])[:, None]; out[bad] = base * (1 - t) + out[bad] * t
        print(f'  {n:14s} texels {m.sum():7d}  weight under .35: {bad.sum() / m.sum():.3f}  colour {med.round(3)}')
    img = np.zeros((N, N, 3), 'f4'); img[own] = out; see = np.zeros((N, N), 'f4'); see[own] = best; piece = np.zeros((N, N), 'i1'); piece[own] = pc; i = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); img = img[tuple(i)]; lum = img @ LU; h = lum / np.maximum(ndimage.gaussian_filter(lum, 5), .03) - 1
    np.savez(O / f'paint_{which}.npz', col=img, h=h.clip(-.5, .5), see=see, part=part, piece=piece, pos=pos, nor=nor, own=own); Image.fromarray((img * 255).clip(0, 255).astype('u1')).save(O / f'paint_{which}.png')
if __name__ == '__main__': [main(w) for w in (sys.argv[1:] or ('Body', 'Head'))]
