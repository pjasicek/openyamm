"""Paint, step 2: the painted pictures (references_repaint/<set>_<view>.png) onto the frozen UVs, seen surface only, and merged per texel.
project_paint.py -> work/repaint/paint_<Head|Body>.npz (col, h = fine relief, see, part, pos, nor, inner), al_*.png (aligned pictures) and an alignment report.
Hand and boot pictures show the right side; the left side reads them mirrored. Only the 'take' parts of a set are painted by it."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.optimize import minimize
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; R = P / 'references_repaint'; N = 2048; S = 1254; info = json.loads((O / 'views.json').read_text()); g = np.load(P / 'work/rig_split.npz'); PT = np.array([str(x) for x in g['parts']]); V = g['v']; F = g['f']; FP = PT[g['part'][F[:, 0]]]; L = np.array([.2126, .7152, .0722])
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); BIAS = dict(shoulder=.004, chest=.004, arm=.003, shin=.004, cloth=.005, face=.0025, hair=.004, hand=.0015, boot=.007); MIR = np.array([-1, 1, 1.])
def tri(p, H, W, grow=.02):
    for i, t in enumerate(p):
        lo = np.maximum(np.floor(t.min(0) - 1).astype(int), 0); hi = np.minimum(np.ceil(t.max(0) + 1).astype(int), [W, H])
        if (hi <= lo).any(): continue
        d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
        if abs(d) < 1e-9: continue
        y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]] + .5; u = ((x - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (y - t[0, 1])) / d; v = ((t[1, 0] - t[0, 0]) * (y - t[0, 1]) - (x - t[0, 0]) * (t[1, 1] - t[0, 1])) / d; m = (u > -grow) & (v > -grow) & (u + v < 1 + grow)
        if m.any(): r, c = np.nonzero(m); yield i, r + lo[1], c + lo[0], np.c_[1 - u[m] - v[m], u[m], v[m]]
def figure(im, side=None):
    a = np.asarray(im, 'f4') / 255; b = np.median(a[:, :8] if side == 'fore' else a[:, -8:], (0, 1)) if side in ('fore', 'aft') else np.median(np.r_[a[:8].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)], 0); return ndimage.binary_opening(np.abs(a - b).max(2) > .06)
def warp(n, x): c = n / 2; return np.diag([1 / x[2], 1 / x[3]]), np.array([c - (c + x[0]) / x[2], c - (c + x[1]) / x[3]])
def frame(v):
    dr, up = np.array(v[0], float), np.array(v[1], float); dr /= np.linalg.norm(dr); y = up - dr * (up @ dr); y /= np.linalg.norm(y); return dr, np.cross(y, dr), y
def picture(s, view):
    """the painted picture moved onto its render; the render's outline"""
    f = R / f'{s}_{view}.png'
    im = Image.open(f).convert('RGB').resize((S, S), Image.LANCZOS)
    if s == 'face': im = Image.fromarray((marked(np.asarray(im, 'f4') / 255, view) * 255).clip(0, 255).astype('u1'))
    fig, sil = figure(im, view), figure(Image.open(O / f'{s}_{view}.png').convert('RGB'), view); sm = lambda m: ndimage.gaussian_filter(m.astype('f4'), 3)[::4, ::4]; A, B = sm(fig), sm(sil)
    def cost(x): M, t = warp(len(B), [x[0] / 4, x[1] / 4, x[2], x[3]]); Mi = np.linalg.inv(M); return ((ndimage.affine_transform(A, Mi, -Mi @ t, order=1) - B) ** 2).mean()
    x = minimize(cost, [0, 0, 1, 1], method='Nelder-Mead', options=dict(initial_simplex=[[0, 0, 1, 1], [12, 0, 1, 1], [0, 12, 1, 1], [0, 0, 1.02, 1], [0, 0, 1, 1.02]], maxiter=220)).x; x = [0, 0, 1, 1] if s == 'face' else x; M, t = warp(S, x); Mi = np.linalg.inv(M); a = np.asarray(im, 'f4') / 255; al = np.stack([ndimage.affine_transform(a[..., c], Mi, -Mi @ t, order=1, mode='nearest') for c in range(3)], -1); mf = ndimage.affine_transform(fig.astype('f4'), Mi, -Mi @ t, order=1) > .5; iou = lambda p, q: (p & q).sum() / (p | q).sum()
    print(f'{s}_{view}: outline overlap {iou(fig, sil):.3f} -> {iou(mf, sil):.3f}, shift {x[0]:.1f},{x[1]:.1f} px, scale {x[2]:.4f},{x[3]:.4f}'); Image.fromarray((al * 255).clip(0, 255).astype('u1')).save(O / f'al_{s}_{view}.png'); return al, sil & (mf | ndimage.binary_erosion(sil, iterations=6))
# where the painter moved a feature of the face: (painted x, y, render x, y) in crops of 560 x 500 px enlarged 1.5 times, crop corner first; mirrored for the right side
MARK = {'front': ((350, 330), [(160, 238, 172, 260), (300, 250, 300, 263), (228, 218, 235, 234), (228, 262, 235, 280), (530, 250, 535, 263), (672, 238, 658, 260), (600, 218, 597, 234), (600, 262, 597, 280), (100, 140, 105, 150), (330, 185, 330, 197), (490, 185, 490, 197), (720, 140, 715, 150), (340, 480, 350, 500), (485, 480, 480, 500), (410, 508, 410, 520), (310, 455, 318, 478), (518, 455, 512, 478), (270, 645, 275, 660), (558, 645, 552, 660), (412, 632, 412, 643), (412, 685, 412, 716), (412, 594, 412, 606), (330, 678, 325, 706), (495, 678, 498, 706), (412, 20, 412, 20), (0, 300, 0, 300), (840, 300, 840, 300), (80, 640, 80, 640), (750, 640, 750, 640), (412, 830, 412, 840)]),
    'left': ((200, 330), [(290, 250, 265, 260), (330, 245, 295, 262), (270, 284, 250, 283), (187, 260, 205, 268), (270, 140, 270, 150), (150, 495, 160, 500), (255, 650, 250, 660), (165, 640, 170, 645), (240, 450, 237, 470), (290, 580, 262, 590), (775, 360, 778, 360), (740, 515, 745, 515), (68, 455, 75, 465), (450, 250, 450, 250), (450, 600, 450, 600), (300, 20, 300, 20), (190, 740, 200, 740)]),
    'right': ((200, 330), [(285, 240, 268, 262), (330, 235, 295, 262), (265, 262, 250, 285), (195, 235, 205, 265), (290, 125, 280, 145), (165, 490, 160, 500), (275, 652, 250, 662), (170, 635, 172, 642), (270, 500, 242, 500), (322, 640, 275, 640), (775, 360, 780, 360), (740, 520, 745, 515), (75, 460, 75, 465), (450, 250, 450, 250), (450, 600, 450, 600), (300, 20, 300, 20), (205, 740, 208, 740)])}
def marked(a, view):
    from scipy.interpolate import RBFInterpolator
    (cx, cy), m = MARK[view]; m = np.array(m, float) / 1.5 + [cx, cy, cx, cy]
    if view == 'right': m = np.array([S, 0, S, 0]) + m * [-1, 1, -1, 1]
    e = np.linspace(0, S, 6); b = np.array([(x, y) for x in e for y in e if x in (0, S) or y in (0, S)]); src, dst = np.r_[m[:, :2], b], np.r_[m[:, 2:], b]; k = 209; q = np.linspace(0, S - 1, k); gx, gy = np.meshgrid(q, q); d = RBFInterpolator(dst, src - dst, kernel='thin_plate_spline', smoothing=1.)(np.c_[gx.ravel(), gy.ravel()]).reshape(k, k, 2); d = np.stack([ndimage.zoom(d[..., i], S / k, order=1) for i in (0, 1)], -1); y, x = np.mgrid[:S, :S]; print('face', view, 'features moved by up to', round(float(np.abs(d).max()), 1), 'px'); return np.stack([ndimage.map_coordinates(a[..., c], [y + d[..., 1], x + d[..., 0]], order=1, mode='nearest') for c in range(3)], -1)
PIC = {}
def project(s, X, Nn):
    """colour and weight of every picture of a set at the points X with normals Nn"""
    d = info[s]; ctr, size = np.array(d['centre']), d['size']; k = np.isin(np.where(FP == 'Face', 'Skin', FP), d['show']); T = F[k]
    if d['cut']: c0, ax, lim, xm = d['cut'][:4]; rad = d['cut'][4] if len(d['cut']) > 4 else 9; q = V[T].mean(1); T = T[((q - c0) @ np.array(ax) > lim) & (q[:, 0] < xm) & (np.linalg.norm(np.cross(q - c0, ax), axis=1) < rad)]
    if d.get('torso'): T = T[np.abs(V[T].mean(1)[:, 0]) < d['torso']]
    C, W = [], []
    for view, fr in d['views'].items():
        dr, rt, up = frame(fr); px = lambda p: np.stack([(.5 + (p - ctr) @ rt / size) * S, (.5 - (p - ctr) @ up / size) * S], -1); z = np.full((S, S), -9., 'f4'); dep = (V[T] - ctr) @ dr
        for i, r, c, b in tri(px(V[T]), S, S, 0): z[r, c] = np.maximum(z[r, c], b @ dep[i])
        z = ndimage.grey_closing(z, (5, 5)); key = (s, view); PIC.setdefault(key, picture(s, view)); al, ok = PIC[key]; e = ndimage.distance_transform_edt(ok); jump = ndimage.distance_transform_edt(np.abs(z - ndimage.minimum_filter(ndimage.median_filter(z, 3), 3)) < .02 * size); u = px(X); co = [u[:, 1] - .5, u[:, 0] - .5]; smp = lambda m: ndimage.map_coordinates(m, co, order=1, mode='constant'); inside = (np.minimum(u.min(1), S - u.max(1)) > 2)
        vis = ((X - ctr) @ dr > smp(z) - BIAS[s]) & inside; C.append(np.stack([smp(al[..., c]) for c in range(3)], -1)); W.append(vis * ss(.12, .6, Nn @ dr) * ss(1.5, 6, np.minimum(smp(e), smp(jump) + 1.5)))
    return np.stack(C, 1), np.stack(W, 1)
def main():
    RAMP = dict(arm=(-.004, .06), hand=(-.075, -.03), shin=(.0, .06)); have = lambda s: all((R / f'{s}_{v}.png').exists() for v in info[s]['views'])
    for which in ('Body', 'Head'):
        q = np.load(P / f'work/geo_{which}.npz'); pos, nor = np.zeros((N, N, 3), 'f4'), np.zeros((N, N, 3), 'f4'); part = np.full((N, N), -1); inn = np.zeros((N, N), 'f4')
        for i, r, c, b in tri((q['uv'] * [1, -1] + [0, 1]) * N, N, N): f = q['f'][i]; pos[r, c] = b @ V[f]; nor[r, c] = b @ q['n'][i]; part[r, c] = q['part'][f[0]]; inn[r, c] = q['inner'][f].min() > 0
        own = part >= 0; r, c = np.nonzero(own); X, Nn = pos[own], nor[own]; Nn = Nn / np.maximum(np.linalg.norm(Nn, axis=1), 1e-6)[:, None]; pn = PT[part[own]]; inner = inn[own] > 0; out = np.zeros((len(X), 3)); best = np.zeros(len(X)); SRC = np.zeros((len(X), 3))
        for s in ('chest', 'shin', 'arm', 'shoulder', 'hand', 'cloth', 'boot', 'face', 'hair'):
            take = info[s]['take']; take = take + [n.replace('.R', '.L') for n in take] if s == 'boot' else take; m = np.isin(pn, take) & ~inner; mix = np.ones(m.sum())
            if not m.any(): continue
            if not have(s): print('no pictures yet:', s); continue
            Y, M = X[m].copy(), Nn[m].copy()
            if info[s]['mirror']: a = Y[:, 0] > 0; Y[a] *= MIR; M[a] *= MIR
            if s in RAMP: J = info[s]['cut']; ra, rb = RAMP[s]; h = (Y - J[0]) @ np.array(J[1]); near = (h > ra) & (Y[:, 0] < J[3]) & (np.linalg.norm(np.cross(Y - J[0], J[1]), axis=1) < (J[4] if len(J) > 4 else 9)); k = np.nonzero(m)[0][near]; m = np.zeros(len(m), bool); m[k] = True; Y, M, mix = Y[near], M[near], ss(ra, rb, h[near]); h = h[near]
            C, W = project(s, Y, M); W = W * ss(.222, .200, np.abs(Y[:, 0]))[:, None] if s == 'chest' else W; w = W ** (9 if s == 'face' else 5); b = W.max(1); col = (C * w[..., None]).sum(1) / np.maximum(w.sum(1), 1e-12)[:, None]; seen = b > .02
            if s == 'cloth':     # green fringe of the vest painted onto the trousers beside it: not theirs
                gr = np.isin(pn[m], ('Trousers',)) & (col[:, 1] > col[:, 0] * 1.0); gr = cKDTree(Y[gr]).query(Y, distance_upper_bound=.006)[0] < .006 if gr.any() else gr; gr &= pn[m] == 'Trousers'; print('green on the trousers: texels', int(gr.sum())); b = np.where(gr, 0, b)
            if s == 'shoulder':  # the round of the shoulder lies between the chest's and the arm's pictures: its own picture over the gap, toned to both ends
                J = info['arm']['cut']; h = (Y - J[0]) @ np.array(J[1]); r = np.linalg.norm(np.cross(Y - J[0], J[1]), axis=1); far = np.where(h > 0, h / .16, np.linalg.norm(Y - J[0], axis=1) / .15); old = best[m]; t = ss(1., .45, far) * (b > .05) * ss(.05, .3, b); t = np.where((old < .35) & (far < 1.1), np.maximum(t, ss(.05, .3, b)), t); ok = (b > .5) & (old > .6)
                ends = [np.clip(np.median(out[m][j], 0) / np.median(col[j], 0), .7, 1.4) for j in (ok & (h < -.05) & (far < 1.1), ok & (h > .06) & (far < 1.1))]; u = ss(-.07, .09, h)[:, None]; print('shoulder tone to chest, arm', *[e.round(3) for e in ends]); col = col * (ends[0] * (1 - u) + ends[1] * u); out[m] = out[m] * (1 - t)[:, None] + col * t[:, None]; best[m] = np.maximum(old * (1 - t), b * t)
                z = np.abs(X[:, 0]); band = m & (z > .19) & (z < .25) & (X[:, 2] > 1.36) & (X[:, 2] < 1.48); print('shoulder band: weak share before', round(float((old[band[m]] < .35).mean()), 2), 'after', round(float((best[band] < .35).mean()), 2)); continue
            if s in RAMP:      # bring the hand's tone to the arm's where they meet
                j = (mix > .1) & (mix < .9) & (b > .5) & (best[m] > .5); gain = np.median(out[m][j], 0) / np.median(col[j], 0) if j.sum() > 50 else np.ones(3); gain = np.clip(gain, .75, 1.33); print(s, 'tone to its neighbour', gain.round(3)); col = col * (1 + (gain - 1) * (1 - .6 * ss(rb, rb + .12, h))[:, None]); mix = np.where(seen, np.where(best[m] < .1, 1, mix), 0); keep = best[m]; out[m] = out[m] * (1 - mix)[:, None] + col * mix[:, None]; best[m] = np.where(mix > .5, b, keep * (mix < .98))
            else: out[m] = col; best[m] = b
            if s == 'face':      # the throat carries on the chest's paint, so the cut between the two texture sets does not show
                cut = Y[:, 2] - (1.530 - .10 * np.clip(Y[:, 1] + .05, -.12, .12)); lo = np.nonzero(cut < .06)[0]; C, W = project('chest', Y[lo], M[lo]); w = W ** 5; c2 = (C * w[..., None]).sum(1) / np.maximum(w.sum(1), 1e-12)[:, None]; b2 = W.max(1); j = (cut[lo] < .02) & (b2 > .5) & (b[lo] > .5); gain = np.clip(np.median(c2[j], 0) / np.median(col[lo][j], 0), .75, 1.33); print('face to neck tone', gain.round(3)); col = col * (1 + (gain - 1) * ss(.075, .01, cut)[:, None]); t = (ss(.030, .008, cut[lo]) * (b2 > .1))[:, None]; col[lo] = col[lo] * (1 - t) + c2 * t
                nape = np.nonzero((Y[:, 1] > .0) & (Y[:, 2] < 1.62) & (np.maximum(b, 0) < .5))[0]; good = np.nonzero((b2 > .5) & (Y[lo, 1] > -.03))[0]; dd, i = cKDTree(Y[lo[good]]).query(Y[nape], k=60); w = 1 / (dd + .01) ** 2; f = (c2[good][i] * w[..., None]).sum(1) / w.sum(1)[:, None]; k_ = ss(.5, .2, b[nape])[:, None]; col[nape] = col[nape] * (1 - k_) + f * k_; b[nape] = np.maximum(b[nape], .4 * k_[:, 0]); print('nape under the hair: texels', len(nape), 'before', np.median(out[m][nape], 0).round(3), 'now', np.median(f, 0).round(3)); out[m] = col; b[lo] = np.maximum(b[lo], b2 * t[:, 0]); best[m] = b
            print(f'{which} {s}: texels {m.sum()}, seen well {(b > .5).mean():.2f}, at all {(b > .05).mean():.2f}')
        fam = np.array([n.split('.')[0].split('_')[0] for n in PT])[part[own]]; fam = np.where(np.isin(fam, ('Cord', 'Knot', 'Loop', 'End')), 'Cord', fam); lumT = {}
        for n in np.unique(fam):                          # what no picture sees: near colour of the same part, with the part's own grain
            m = fam == n; ok = m & (best > .35) & ~inner
            if ok.sum() < 40: print('unseen', n); continue
            med = np.median(out[ok], 0); bad = m & ~(best > .35); src = np.nonzero(ok)[0]; keep = np.abs(out[src] - med).max(1) < .3; src = src[keep]; src = src[::max(1, len(src) // 150000)]; dd, i = cKDTree(X[src]).query(X[bad], k=24); w = 1 / (dd + .004) ** 2; base = (out[src][i] * w[..., None]).sum(1) / w.sum(1)[:, None]; gr = out[src] @ L; gr = gr / np.median(gr); base = base * (.35 + .65 * np.clip(gr[i[:, 0]], .6, 1.4))[:, None]
            t = np.where(inner[bad], 0, ss(.1, .35, best[bad]))[:, None]; out[bad] = base * (1 - t) + out[bad] * t; print(f'  {n:9s} filled {bad.sum() / m.sum():.2f} colour {med.round(3)}; outside, weight under .35: {(m & ~inner & (best < .35)).sum() / max((m & ~inner).sum(), 1):.3f}')
        img = np.zeros((N, N, 3), 'f4'); img[own] = out; see = np.zeros((N, N), 'f4'); see[own] = best; i = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); img = img[tuple(i)]; lum = img @ L; h = lum / np.maximum(ndimage.gaussian_filter(lum, 5), .03) - 1
        np.savez(O / f'paint_{which}.npz', col=img, h=h.clip(-.4, .4), see=see, part=part, pos=pos, nor=nor, inner=inn, own=own); Image.fromarray((img * 255).clip(0, 255).astype('u1')).save(O / f'paint_{which}.png')
if __name__ == '__main__': main()
