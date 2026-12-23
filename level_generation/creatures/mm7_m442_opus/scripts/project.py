"""Paint, step 2: project.py [Head|Body|Sickle...]: the painted pictures (references_repaint/<set>_<view>.png) onto the frozen UVs, seen surface only, merged per texel.
-> work/repaint/paint_<set>.npz (col, h = fine relief, see) and al_*.png (aligned pictures). The boot pictures show the right boot; the left one reads them mirrored."""
import json, sys
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.optimize import minimize
from scipy.spatial import cKDTree
from geo import P, G, PT, NAMES, load as geo
import raster
from marks import marked
O = P / 'work/repaint'; R = P / 'references_repaint'; N = 2048; S = 1254; info = json.loads((O / 'views.json').read_text()); L = np.array([.2126, .7152, .0722]); MIR = np.array([-1, 1, 1.]); V, F = G['v'], G['f']; FP = PT[G['part'][F[:, 0]]]
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); fits = lambda n, W: any(n == x or (x[-1] == '*' and n.startswith(x[:-1])) for x in W); BIAS = dict(face=.0025, hair=.005, tail=.005, vest=.005, sash=.006, trousers=.006, sleevel=.004, sleever=.004, handl=.002, handr=.002, boot=.006, sickle=.003); PIC = {}; SR, SP = G['R'][NAMES.index('Sword')], G['pos'][NAMES.index('Sword')]      # the sickle's own frame to the figure
def figure(im):
    """what is not the neutral background that hangs together with the border (linen is as bright as the background, but warm)"""
    a = np.asarray(im, 'f4') / 255; b = np.median(np.r_[a[:6].reshape(-1, 3), a[:300, :6].reshape(-1, 3), a[:300, -6:].reshape(-1, 3)], 0); a = np.stack([ndimage.gaussian_filter(a[..., c], .8) for c in range(3)], -1); d = a - b; chroma = (a.max(2) - a.min(2)) - (b.max() - b.min()); back = (np.abs(d).max(2) < .07) & (np.abs(chroma) < .035); back = ndimage.binary_opening(back, iterations=2); lab, n = ndimage.label(back); rim = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]); big = np.bincount(lab.ravel()) > 1500; keep = [i for i in range(1, n + 1) if i in rim or big[i]]; return ndimage.binary_opening(~ndimage.binary_dilation(np.isin(lab, keep), iterations=1), iterations=2)
def warp(n, x): c = n / 2; return np.diag([1 / x[2], 1 / x[3]]), np.array([c - (c + x[0]) / x[2], c - (c + x[1]) / x[3]])
def frame(v): dr, up = np.array(v[0], float), np.array(v[1], float); dr /= np.linalg.norm(dr); y = up - dr * (up @ dr); y /= np.linalg.norm(y); return dr, np.cross(y, dr), y
def picture(s, view):
    """the painted picture moved onto its render; the render's outline"""
    im = Image.open(R / f'{s}_{view}.png').convert('RGB').resize((S, S), Image.LANCZOS)
    if s == 'face': al = marked(np.asarray(im, 'f4') / 255, view); Image.fromarray((al * 255).clip(0, 255).astype('u1')).save(O / f'al_{s}_{view}.png'); return al, figure(Image.open(O / f'{s}_{view}.png').convert('RGB')) & ndimage.binary_erosion(ndimage.binary_fill_holes(figure(Image.fromarray((al * 255).clip(0, 255).astype('u1')))), iterations=2)
    if s == 'sickle': a = np.asarray(im, 'f4') / 255; Image.fromarray((a * 255).astype('u1')).save(O / f'al_{s}_{view}.png'); return a, None
    fig, sil = figure(im), figure(Image.open(O / f'{s}_{view}.png').convert('RGB')); sm = lambda m: ndimage.gaussian_filter(m.astype('f4'), 3)[::4, ::4]; A, B = sm(fig), sm(sil)
    def cost(x): M, t = warp(len(B), [x[0] / 4, x[1] / 4, x[2], x[3]]); Mi = np.linalg.inv(M); return ((ndimage.affine_transform(A, Mi, -Mi @ t, order=1) - B) ** 2).mean()
    x = minimize(cost, [0, 0, 1, 1], method='Nelder-Mead', options=dict(initial_simplex=[[0, 0, 1, 1], [12, 0, 1, 1], [0, 12, 1, 1], [0, 0, 1.02, 1], [0, 0, 1, 1.02]], maxiter=220)).x; M, t = warp(S, x); Mi = np.linalg.inv(M); a = np.asarray(im, 'f4') / 255; al = np.stack([ndimage.affine_transform(a[..., c], Mi, -Mi @ t, order=1, mode='nearest') for c in range(3)], -1); mf = ndimage.affine_transform(fig.astype('f4'), Mi, -Mi @ t, order=1) > .5; iou = lambda p, q: (p & q).sum() / (p | q).sum()
    print(f'{s}_{view}: outline overlap {iou(fig, sil):.3f} -> {iou(mf, sil):.3f}, shift {x[0]:.1f},{x[1]:.1f} px, scale {x[2]:.4f},{x[3]:.4f}', '  LOOK' if iou(mf, sil) < .97 else ''); Image.fromarray((al * 255).clip(0, 255).astype('u1')).save(O / f'al_{s}_{view}.png'); return al, sil & ndimage.binary_erosion(mf, iterations=2)
def blockers(s):
    if s == 'sickle': q = geo('Sickle'); return (q['v'] @ SR.T + SP)[q['f']]
    d = info[s]; return V[F[np.array([fits(n, d['take'] + d['show']) for n in FP])]]
def project(s, X, Nn):
    """colour and weight of every picture of a set at the points X with normals Nn"""
    d = info[s]; ctr, size = np.array(d['centre']), d['size']; T = blockers(s); C, W = [], []
    for view, fr in d['views'].items():
        dr, rt, up = frame(fr); px = lambda p: np.stack([(.5 + (p - ctr) @ rt / size) * S, (.5 - (p - ctr) @ up / size) * S], -1); z = np.full((S, S), -9., 'f4'); dep = (T - ctr) @ dr
        for i, r, c, b in raster.tri(px(T), S, S, 0): z[r, c] = np.maximum(z[r, c], b @ dep[i])
        z = ndimage.grey_closing(z, (5, 5)); key = (s, view); PIC.setdefault(key, None); PIC[key] = PIC[key] or picture(s, view); al, ok = PIC[key]; ok = ndimage.binary_erosion(z > -8, iterations=2) if ok is None else ok; e = ndimage.distance_transform_edt(np.pad(ok, 1)[1:-1, 1:-1]); jump = ndimage.distance_transform_edt(np.abs(z - ndimage.minimum_filter(ndimage.median_filter(z, 3), 3)) < .02 * size); u = px(X); co = [u[:, 1] - .5, u[:, 0] - .5]; smp = lambda m: ndimage.map_coordinates(m, co, order=1, mode='constant'); inside = np.minimum(u.min(1), S - u.max(1)) > 2
        vis = ((X - ctr) @ dr > smp(z) - BIAS[s]) & inside; C.append(np.stack([smp(al[..., c]) for c in range(3)], -1)); W.append(vis * ss(.12, .6, Nn @ dr) * ss(1.5, 6, np.minimum(smp(e), smp(jump) + 1.5)))
    return np.stack(C, 1), np.stack(W, 1)
def main(which):
    q = raster.load(which, N); own = q['part'] >= 0; X, Nn = q['pos'][own], q['nor'][own]; X, Nn = (X @ SR.T + SP, Nn @ SR.T) if which == 'Sickle' else (X, Nn); pn = PT[q['part'][own]] if which != 'Sickle' else np.full(own.sum(), 'Sickle'); out = np.zeros((len(X), 3)); best = np.zeros(len(X))
    for s, d in info.items():
        take = d['take'] + ([n.replace('.R', '.L') for n in d['take']] if d['mirror'] else []); m = np.array([fits(n, take) for n in PT])[q['part'][own]] if which != 'Sickle' else np.full(len(X), s == 'sickle')
        if not m.any() or (which == 'Sickle') != (s == 'sickle'): continue
        if not all((R / f'{s}_{v}.png').exists() for v in d['views']): print('no pictures yet:', s); continue
        Y, M = X[m].copy(), Nn[m].copy()
        if d['mirror']: a = Y[:, 0] > 0; Y[a] *= MIR; M[a] *= MIR
        C, W = project(s, Y, M); w = W ** (9 if s == 'face' else 5); out[m] = (C * w[..., None]).sum(1) / np.maximum(w.sum(1), 1e-12)[:, None]; best[m] = W.max(1); print(f'{which} {s}: texels {m.sum()}, seen well {(best[m] > .5).mean():.2f}, at all {(best[m] > .05).mean():.2f}')
    fam = np.array([n.split('0')[0].split('1')[0] for n in pn])
    for n in np.unique(fam):                                # what no picture sees: near colour of the same part, with the part's own grain
        m = fam == n; ok = m & (best > .35)
        if ok.sum() < 40: print('  unseen', n, int(m.sum())); continue
        bad = m & ~ok; src = np.nonzero(ok)[0]; src = src[::max(1, len(src) // 150000)]; dd, i = cKDTree(X[src]).query(X[bad], k=24); w = 1 / (dd + .004) ** 2; base = (out[src][i] * w[..., None]).sum(1) / w.sum(1)[:, None]; gr = out[src] @ L; gr = gr / np.median(gr); base = base * (.35 + .65 * np.clip(gr[i[:, 0]], .6, 1.4))[:, None]; t = ss(.1, .35, best[bad])[:, None]; out[bad] = base * (1 - t) + out[bad] * t; print(f'  {n:12s} filled {bad.sum() / m.sum():.2f} colour {np.median(out[ok], 0).round(3)}')
    img = np.zeros((N, N, 3), 'f4'); img[own] = out; see = np.zeros((N, N), 'f4'); see[own] = best; i = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); img = img[tuple(i)]; lum = img @ L; h = lum / np.maximum(ndimage.gaussian_filter(lum, 5), .03) - 1; np.savez(O / f'paint_{which}.npz', col=img, h=h.clip(-.4, .4), see=see, own=own); Image.fromarray((img * 255).clip(0, 255).astype('u1')).save(O / f'paint_{which}.png')
if __name__ == '__main__': [main(w) for w in (sys.argv[1:] or ('Head', 'Body', 'Sickle'))]
