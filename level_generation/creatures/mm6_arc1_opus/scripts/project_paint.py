"""Paint, step 2: the painted pictures (references_repaint/<set>_<view>.png) onto the frozen UVs, seen surface only, and merged per texel (after mm8_m620_opus/scripts/project_paint.py).
project_paint.py -> work/repaint/paint_<Head|Body>.npz (col, h = fine relief, see, fam, part, pos, nor, inner, own), al_*.png (aligned pictures) and an alignment report.
Arm and hand pictures show the right side; the left side reads them mirrored. Only the 'take' parts of a set are painted by it."""
import json, re, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.optimize import minimize
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; O = P / 'work/repaint'; R = P / 'references_repaint'; N = 2048; S = 1254; info = json.loads((O / 'views.json').read_text()); g = np.load(P / 'work/rig_split.npz'); PT = np.array([str(x) for x in g['parts']]); V = g['v']; F = g['f']; FP = PT[g['part'][F[:, 0]]]; FAM = g['fam'].astype(str); L = np.array([.2126, .7152, .0722])
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); MIR = np.array([-1, 1, 1.]); BIAS = dict(bust=.004, arm=.003, hand=.0015, bodice=.005, sleeve=.005, sleevel=.005, gear=.003, bracer=.0025, boot=.006, bootl=.006, face=.0025, hair=.004)
def tri(p, H, W, grow=.02):
    for i, t in enumerate(p):
        lo = np.maximum(np.floor(t.min(0) - 1).astype(int), 0); hi = np.minimum(np.ceil(t.max(0) + 1).astype(int), [W, H])
        if (hi <= lo).any(): continue
        d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
        if abs(d) < 1e-9: continue
        y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]] + .5; u = ((x - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (y - t[0, 1])) / d; v = ((t[1, 0] - t[0, 0]) * (y - t[0, 1]) - (x - t[0, 0]) * (t[1, 1] - t[0, 1])) / d; m = (u > -grow) & (v > -grow) & (u + v < 1 + grow)
        if m.any(): r, c = np.nonzero(m); yield i, r + lo[1], c + lo[0], np.c_[1 - u[m] - v[m], u[m], v[m]]
def figure(im): a = np.asarray(im, 'f4') / 255; b = np.median(np.r_[a[:8].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)], 0); return ndimage.binary_opening(np.abs(a - b).max(2) > .06)
def warp(n, x): c = n / 2; return np.diag([1 / x[2], 1 / x[3]]), np.array([c - (c + x[0]) / x[2], c - (c + x[1]) / x[3]])
def frame(v):
    dr, up = np.array(v[0], float), np.array(v[1], float); dr /= np.linalg.norm(dr); y = up - dr * (up @ dr); y /= np.linalg.norm(y); return dr, np.cross(y, dr), y
def picture(s, view):
    """the painted picture moved onto its render; the render's outline"""
    im = Image.open(R / f'{s}_{view}.png').convert('RGB').resize((S, S), Image.LANCZOS); fig, sil = figure(im), figure(Image.open(O / f'{s}_{view}.png').convert('RGB')); sm = lambda m: ndimage.gaussian_filter(m.astype('f4'), 3)[::4, ::4]; A, B = sm(fig), sm(sil)
    def cost(x): M, t = warp(len(B), [x[0] / 4, x[1] / 4, x[2], x[3]]); Mi = np.linalg.inv(M); return ((ndimage.affine_transform(A, Mi, -Mi @ t, order=1) - B) ** 2).mean()
    f = O / 'align.json'; mem = json.loads(f.read_text()) if f.exists() else {}; key = f'{s}_{view}'; stamp = round((R / f'{key}.png').stat().st_mtime + (O / f'{key}.png').stat().st_mtime, 1)
    x = mem[key][1] if key in mem and mem[key][0] == stamp else None
    if x is None: x = minimize(cost, [0, 0, 1, 1], method='Nelder-Mead', options=dict(initial_simplex=[[0, 0, 1, 1], [12, 0, 1, 1], [0, 12, 1, 1], [0, 0, 1.02, 1], [0, 0, 1, 1.02]], maxiter=220)).x; mem[key] = [stamp, [float(v) for v in x]]; f.write_text(json.dumps(mem))
    M, t = warp(S, x); Mi = np.linalg.inv(M); a = np.asarray(im, 'f4') / 255; al = np.stack([ndimage.affine_transform(a[..., c], Mi, -Mi @ t, order=1, mode='nearest') for c in range(3)], -1); mf = ndimage.affine_transform(fig.astype('f4'), Mi, -Mi @ t, order=1) > .5; iou = lambda p, q: (p & q).sum() / (p | q).sum()
    if s == 'face' and (P / 'scripts/face_marks.json').exists(): al = marked(al, view)
    print(f'{s}_{view}: outline overlap {iou(fig, sil):.3f} -> {iou(mf, sil):.3f}, shift {x[0]:.1f},{x[1]:.1f} px, scale {x[2]:.4f},{x[3]:.4f}'); Image.fromarray((al * 255).clip(0, 255).astype('u1')).save(O / f'al_{s}_{view}.png'); return al, sil & (mf | ndimage.binary_erosion(sil, iterations=6))
def marked(a, view):
    """where the painter moved a feature of the face: face_marks.json holds (painted x, y, render x, y) on the aligned 1254 px picture"""
    from scipy.interpolate import RBFInterpolator
    m = np.array(json.loads((P / 'scripts/face_marks.json').read_text())[view], float); e = np.linspace(0, S, 6); b = np.array([(x, y) for x in e for y in e if x in (0, S) or y in (0, S)]); src, dst = np.r_[m[:, :2], b], np.r_[m[:, 2:], b]; k = 209; q = np.linspace(0, S - 1, k); gx, gy = np.meshgrid(q, q); d = RBFInterpolator(dst, src - dst, kernel='thin_plate_spline', smoothing=1.)(np.c_[gx.ravel(), gy.ravel()]).reshape(k, k, 2); d = np.stack([ndimage.zoom(d[..., i], S / k, order=1) for i in (0, 1)], -1); y, x = np.mgrid[:S, :S]; print('face', view, 'features moved by up to', round(float(np.abs(d).max()), 1), 'px'); return np.stack([ndimage.map_coordinates(a[..., c], [y + d[..., 1], x + d[..., 0]], order=1, mode='nearest') for c in range(3)], -1)
PIC = {}
def shown(n, show): return any(re.fullmatch(x, 'Skin' if n == 'Face' else 'Bodice' if n.startswith('Trim') else n) for x in show)
def project(s, X, Nn):
    """colour and weight of every picture of a set at the points X with normals Nn"""
    d = info[s]; ctr, size = np.array(d['centre']), d['size']; k = np.array([shown(n, d['show']) for n in PT])[g['part'][F[:, 0]]]; T = F[k]; C, W = [], []
    for view, fr in d['views'].items():
        dr, rt, up = frame(fr); px = lambda p: np.stack([(.5 + (p - ctr) @ rt / size) * S, (.5 - (p - ctr) @ up / size) * S], -1); z = np.full((S, S), -9., 'f4'); dep = (V[T] - ctr) @ dr
        for i, r, c, b in tri(px(V[T]), S, S, 0): z[r, c] = np.maximum(z[r, c], b @ dep[i])
        z = ndimage.grey_closing(z, (5, 5)); key = (s, view)
        if key not in PIC: PIC[key] = picture(s, view)
        al, ok = PIC[key]; e = ndimage.distance_transform_edt(ok); jump = ndimage.distance_transform_edt(np.abs(z - ndimage.minimum_filter(ndimage.median_filter(z, 3), 3)) < .02 * size); u = px(X); co = [u[:, 1] - .5, u[:, 0] - .5]; smp = lambda m: ndimage.map_coordinates(m, co, order=1, mode='constant'); inside = (np.minimum(u.min(1), S - u.max(1)) > 2)
        vis = ((X - ctr) @ dr > smp(z) - BIAS[s]) & inside; C.append(np.stack([smp(al[..., c]) for c in range(3)], -1)); W.append(vis * ss(.12, .6, Nn @ dr) * ss(1.5, 6, np.minimum(smp(e), smp(jump) + 1.5)))
    return np.stack(C, 1), np.stack(W, 1)
def main():
    have = lambda s: all((R / f'{s}_{v}.png').exists() for v in info[s]['views']); FN = np.array(sorted(set(FAM)))
    for which in ('Body', 'Head'):
        q = np.load(P / f'work/geo_{which}.npz'); qf = np.searchsorted(FN, q['fam'].astype(str)); pos, nor = np.zeros((N, N, 3), 'f4'), np.zeros((N, N, 3), 'f4'); part = np.full((N, N), -1); fam = np.full((N, N), -1); inn = np.zeros((N, N), 'f4')
        for i, r, c, b in tri((q['uv'] * [1, -1] + [0, 1]) * N, N, N): f = q['f'][i]; pos[r, c] = b @ V[f]; nor[r, c] = b @ q['n'][i]; part[r, c] = q['part'][i]; fam[r, c] = qf[i]; inn[r, c] = q['inner'][i]
        own = part >= 0; X, Nn = pos[own], nor[own]; Nn = Nn / np.maximum(np.linalg.norm(Nn, axis=1), 1e-6)[:, None]; pn = PT[part[own]]; fn = FN[fam[own]]; inner = inn[own] > 0; out = np.zeros((len(X), 3)); best = np.zeros(len(X))
        for s in ('bust', 'arm', 'hand', 'bodice', 'sleeve', 'sleevel', 'gear', 'bracer', 'boot', 'bootl', 'face', 'hair'):
            m = np.isin(pn, info[s]['take']) & ~inner & ~((pn == 'Skin') & (fn == 'Sleeve'))
            if not m.any(): continue
            if not have(s): print('no pictures yet:', s); continue
            Y, M = X[m].copy(), Nn[m].copy()
            if info[s]['mirror']: a = Y[:, 0] > 0; Y[a] *= MIR; M[a] *= MIR
            if s == 'hand':        # the wrist: from the arm's picture into the hand's
                from_ = np.array(info['hand']['centre']); al_ = -np.array(info['hand']['views']['back'][1]); h = (Y - from_) @ al_ + .075; near = h > -.045; k = np.nonzero(m)[0][near]; m = np.zeros(len(m), bool); m[k] = True; Y, M, h = Y[near], M[near], h[near]; mix = ss(-.040, -.005, h)
            C, W = project(s, Y, M); w = W ** (9 if s == 'face' else 5); b = W.max(1); col = (C * w[..., None]).sum(1) / np.maximum(w.sum(1), 1e-12)[:, None]; seen = b > .02
            if s == 'bust':        # the picture model paints every set in its own light: the bust takes the face's tone below the choker, the arm the bust's
                lo = np.nonzero((pn[m] == 'Skin') & (Y[:, 2] > 1.44) & (Y[:, 1] < -.02))[0]; C2, W2 = project('face', Y[lo], M[lo]); w2 = W2 ** 5; c2 = (C2 * w2[..., None]).sum(1) / np.maximum(w2.sum(1), 1e-12)[:, None]; j = (W2.max(1) > .5) & (b[lo] > .5); BUST = np.clip(np.median(c2[j], 0) / np.median(col[lo][j], 0), .75, 1.33); print('bust tone to the face', BUST.round(3), int(j.sum())); k = pn[m] == 'Skin'; col[k] = col[k] * BUST; TONE = np.median(col[k & (b > .5)], 0)
            if s == 'arm': ga = TONE / np.median(col[b > .5], 0); print('arm tone to the bust', ga.round(3)); col = col * (1 + .75 * (np.clip(ga, .75, 1.33) - 1))
            if s == 'hand':
                j = (mix > .1) & (mix < .9) & (b > .5) & (best[m] > .5); gain = np.clip(np.median(out[m][j], 0) / np.median(col[j], 0), .75, 1.33) if j.sum() > 50 else np.ones(3); print('hand tone to the arm', gain.round(3)); col = col * (1 + (gain - 1) * (1 - .6 * ss(0, .12, h))[:, None]); mix = np.where(seen, np.where(best[m] < .1, 1, mix), 0); keep = best[m]; out[m] = out[m] * (1 - mix)[:, None] + col * mix[:, None]; best[m] = np.where(mix > .5, b, keep * (mix < .98))
            else: out[m] = col; best[m] = b
            print(f'{which} {s}: texels {m.sum()}, seen well {(b > .5).mean():.2f}, at all {(b > .05).mean():.2f}')
        for n in np.unique(fn):                           # what no picture sees: near colour of the same family, with the family's own grain
            m = fn == n; ok = m & (best > .35) & ~inner
            if ok.sum() < 40: print('unseen', n); continue
            med = np.median(out[ok], 0); bad = m & ~(best > .35); src = np.nonzero(ok)[0]; keep = np.abs(out[src] - med).max(1) < .3; src = src[keep]; src = src[::max(1, len(src) // 150000)]; dd, i = cKDTree(X[src]).query(X[bad], k=min(24, len(src))); w = 1 / (dd + .004) ** 2; base = (out[src][i] * w[..., None]).sum(1) / w.sum(1)[:, None]; gr = out[src] @ L; gr = gr / np.median(gr); base = base * (.35 + .65 * np.clip(gr[i[:, 0]], .6, 1.4))[:, None]
            t = np.where(inner[bad], 0, ss(.1, .35, best[bad]))[:, None]; out[bad] = base * (1 - t) + out[bad] * t; print(f'  {n:9s} filled {bad.sum() / m.sum():.2f} colour {med.round(3)}; outside, weight under .35: {(m & ~inner & (best < .35)).sum() / max((m & ~inner).sum(), 1):.3f}')
        img = np.zeros((N, N, 3), 'f4'); img[own] = out; see = np.zeros((N, N), 'f4'); see[own] = best; i = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); img = img[tuple(i)]; lum = img @ L; h = lum / np.maximum(ndimage.gaussian_filter(lum, 5), .03) - 1
        np.savez(O / f'paint_{which}.npz', col=img, h=h.clip(-.4, .4), see=see, part=part, fam=fam, fams=FN, pos=pos, nor=nor, inner=inn, own=own); Image.fromarray((img * 255).clip(0, 255).astype('u1')).save(O / f'paint_{which}.png')
if __name__ == '__main__': main()
