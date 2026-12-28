"""Fast look at the grey body in any pose, bone groups in colour, no Blender: quick.py <out.png> cols=6 px=300 [only=Right,Cutlass] spec...
spec = clip:frame[,frame-frame,...]:azimuth:elevation:at:size; azimuth 0 = from the front, 90 = from his left; at = x,y,z or a joint name (+dx,dy,dz); EYE=1: from the victim's eyes.
Splats of surface points, thin things may show pin holes when size is small."""
import os, sys
import numpy as np, export, clips, cutlass
from PIL import Image, ImageDraw
from rig import *
opt = dict(a.split('=', 1) for a in sys.argv[2:] if '=' in a); specs = [a for a in sys.argv[2:] if '=' not in a]; PXL = int(opt.get('px', 300)); cols = int(opt.get('cols', 6)); only = opt.get('only', '').split(',') if 'only' in opt else None
COL = dict(RightUpLeg=(230, 95, 45), RightKneecap=(250, 200, 40), RightLeg=(235, 150, 50), LeftArm=(60, 180, 215), LeftForeArm=(110, 205, 230), LeftRadius=(40, 130, 190), RightArm=(90, 170, 90), RightForeArm=(225, 220, 195), RightRadius=(70, 200, 225), Jaw=(180, 130, 215), RightScapula=(80, 200, 130), LeftScapula=(170, 175, 180), LeftUpLeg=(170, 150, 210), LeftLeg=(150, 130, 190), Sword=(200, 110, 60), RightShoulder=(220, 170, 60))
parts, names = body(); it = [(v, f, j, 1 if m == 0 else 2) for (v, f, m, j, a) in parts]; it += [(v @ T.SW0.T + JX[JI['Sword']], f, JI['Sword'], 1) for v, f, *_ in cutlass.parts]
if only: it = [q for q in it if np.ndim(q[2]) == 0 and any(J[q[2]].startswith(o) or (o == 'Cutlass' and J[q[2]] == 'Sword') for o in only)]
cs = {s.split(':')[0] for s in specs}; C = clips.clips(cs); F_ = {k: export.full(k, C[k]) for k in cs}; tiles = []
def frames(s): return [x for q in s.split(',') for x in (range(int(q.split('-')[0]), int(q.split('-')[1]) + 1) if '-' in q else [int(q)])]
def sample(d):
    P_, N_, C_, W_ = [], [], [], []; g = np.random.default_rng(0)
    for v, f, j, m in it:
        f = np.asarray(f); a, b, c = (v[f[:, i]] for i in range(3)); n = np.cross(b - a, c - a); A = np.linalg.norm(n, axis=1) / 2; k = int(A.sum() / d ** 2 * 3) + 30; t = g.choice(len(f), k, p=A / A.sum()); r = g.random((k, 2)); s = np.sqrt(r[:, :1]); P_.append(a[t] * (1 - s) + b[t] * s * (1 - r[:, 1:]) + c[t] * s * r[:, 1:]); N_.append(n[t] / (2 * A[t][:, None] + 1e-15)); w = np.eye(len(J))[j] if np.ndim(j) == 0 else None; W_.append(np.repeat(w[None], k, 0) if w is not None else (np.asarray(j)[f[t, 0]])); col = np.array(COL.get(J[j], (205, 205, 200)) if np.ndim(j) == 0 else (205, 205, 200)); C_.append(np.repeat(col[None] * (1 if m == 1 else .25), k, 0))
    return map(np.vstack, (P_, N_, C_, W_))
cache = {}
for s in specs:
    k, fr, az, el, at, size = s.split(':'); size = float(size); d = round(size / PXL * 1.0, 5)
    if d not in cache: x, n, c, w = sample(d); cache[d] = (x, n, c, [np.flatnonzero(w[:, j]) for j in range(len(J))], w)
    x, n, c, ix, w = cache[d]; R, p = F_[k]
    for i in frames(fr):
        y, m = np.zeros_like(x), np.zeros_like(n)
        for j in range(len(J)):
            if len(ix[j]): q = ix[j]; y[q] += w[q, j][:, None] * ((x[q] - JX[j]) @ (R[i, j] @ (bindR()[j].T if j == JI['Sword'] else np.eye(3))).T + p[i, j]); m[q] += w[q, j][:, None] * (n[q] @ (R[i, j] @ (bindR()[j].T if j == JI['Sword'] else np.eye(3))).T)
        if at[0].isalpha(): a, *o = at.split('+'); a = p[i, JI[a]] + (np.array([float(q) for q in o[0].split(',')]) if o else 0)
        else: a = np.array([float(q) for q in at.split(',')])
        if os.environ.get('EYE'): e = np.array([0, -1.3, 1.6]); fw = u([0, 1.3, -.45]); r_ = np.array([1., 0, 0]); up = np.cross(r_, fw); up = up if up[2] > 0 else -up; q = y - e; z = q @ fw; ok = z > .05; sx, sy, dp = q @ r_ / np.maximum(z, .05) / np.tan(np.radians(40)) * PXL / 2, q @ up / np.maximum(z, .05) / np.tan(np.radians(40)) * PXL / 2, z; back = (m * (e - y)).sum(1) > 0; L = u([-.3, -1, .8])
        else: A_, E_ = np.radians(float(az)), np.radians(float(el)); d_ = np.array([np.sin(A_) * np.cos(E_), -np.cos(A_) * np.cos(E_), np.sin(E_)]); r_ = np.array([np.cos(A_), np.sin(A_), 0]); up = np.cross(d_, r_); q = y - a; sx, sy, dp = q @ r_ / size * PXL, q @ up / size * PXL, -q @ d_; back = m @ d_ > 0; ok = np.ones(len(y), bool); L = u(d_ * .8 + up * .7 - r_ * .5)
        px, py = np.round(PXL / 2 + sx).astype(int), np.round(PXL / 2 - sy).astype(int); g = ok & back & (px >= 0) & (px < PXL) & (py >= 0) & (py < PXL); o = np.flatnonzero(g); o = o[np.argsort(-dp[o])]; im = np.full((PXL, PXL, 3), (72, 80, 92), np.uint8); sh = np.clip(.38 + .62 * np.clip(m[o] @ L, 0, 1), 0, 1)[:, None]; im[py[o], px[o]] = (c[o] * sh).astype(np.uint8); I = Image.fromarray(im)
        if not os.environ.get('EYE') and float(el) < 20: yf = PXL / 2 - (0 - a[2]) * np.cos(np.radians(float(el))) / size * PXL; 0 < yf < PXL and ImageDraw.Draw(I).line([(0, yf), (PXL, yf)], fill=(120, 130, 140))
        ImageDraw.Draw(I).text((4, 2), f'{k} {i} az{az}', fill=(255, 255, 255)); tiles.append(I)
rows = -(-len(tiles) // cols); O = Image.new('RGB', (cols * PXL, rows * PXL)); [O.paste(t, (i % cols * PXL, i // cols * PXL)) for i, t in enumerate(tiles)]; O.save(sys.argv[1]); print(sys.argv[1], O.size)
