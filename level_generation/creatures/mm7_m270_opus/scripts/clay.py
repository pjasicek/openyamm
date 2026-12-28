"""Quick clay picture without Blender (z-buffer of surface points, soft key light, cavity shading): clay.py <out.png> <s_a.npz,...> views=front,tq,left zoom=face|body|... size= at=x,y,z res= only=A,B persp=<m>"""
import sys, math
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter, median_filter
from PIL import Image
P = Path(__file__).resolve().parents[1]; src = (P / 'scripts/look.py').read_text()
def grab(a, b): i = src.index(a); return src[i:src.index(b, i)]
exec(grab('COL = {', '\nif src.endswith')); exec(grab('ZO = {', '\nc, size'))
a = sys.argv[1:]; out, files = a[:2]; kw = dict(x.split('=', 1) for x in a[2:]); c, size = ZO[kw.get('zoom', 'body')]; c = np.array([float(x) for x in kw['at'].split(',')]) if 'at' in kw else np.array(c, float); size = float(kw.get('size', size)); res = int(kw.get('res', 700)); per = float(kw.get('persp', 0))
VIEW = {'front': (0, 0), 'back': (180, 0), 'left': (90, 0), 'right': (-90, 0), 'tq': (35, 5), 'tqr': (-35, 5), 'top': (20, 40), 'btq': (145, 5), 'btqr': (-145, 5), 'low': (-25, -20), 'eye': (15, 12)}
PT, NR, CL = [], [], []; px = size / res
for f in files.split(','):
    z = np.load(P / 'work' / f)
    for n in map(str, z['names']):
        if 'only' in kw and n.split('.')[0] not in kw['only'].split(','): continue
        v, q = z[n + '_v'], z[n + '_f']; q = np.where(q < 0, q[:, :1], q) if q.shape[1] == 4 else np.c_[q, q[:, :1]]; A, B, C_, D = (v[q[:, i]] for i in range(4)); nr = np.cross(C_ - A, D - B); big = np.maximum(np.linalg.norm(C_ - A, axis=1), np.linalg.norm(D - B, axis=1)); vn = np.zeros_like(v)
        for i in range(4): np.add.at(vn, q[:, i], nr)
        vn /= np.linalg.norm(vn, axis=1)[:, None] + 1e-12; S = np.clip(np.ceil(big / (px * 1.35)).astype(int), 1, 60); keep = [], []
        for s in np.unique(S):                             # enough points per quad for this picture
            k = np.nonzero(S == s)[0]; t = (np.arange(s) + .5) / s
            for u in t:
                for w in t: g = [(1 - u) * (1 - w), u * (1 - w), u * w, (1 - u) * w]; keep[0].append(sum(g[i] * v[q[k, i]] for i in range(4))); keep[1].append(sum(g[i] * vn[q[k, i]] for i in range(4)))
        if n.endswith('.wood'): rg = np.random.default_rng(1); ar = np.linalg.norm(nr, axis=1); k = rg.choice(len(q), 500000, p=ar / ar.sum()); u, w = rg.random((2, len(k), 1)); m_ = (u + w > 1); u, w = np.where(m_, 1 - u, u), np.where(m_, 1 - w, w); keep[0].append((1 - u - w) * v[q[k, 0]] + u * v[q[k, 1]] + w * v[q[k, 2]]); keep[1].append((1 - u - w) * vn[q[k, 0]] + u * vn[q[k, 1]] + w * vn[q[k, 2]])          # the shaft's faces are 1.2 m long: 60 steps left stripes
        p, m = np.concatenate(keep[0]), np.concatenate(keep[1]); cullme = 'cull' in kw
        if n.startswith('Staff'): p = p + [.4665, -.2413, 1.045]
        for k in ((1, -1) if n.endswith('.L') and kw.get('mirror', '1') == '1' else (1,)): PT.append(p * [k, 1, 1]); NR.append(m * [k, 1, 1]); CL.append(np.tile({'Stave.crystal': (.6, .01, .02), 'Stave.wood': (.10, .055, .03), 'Staff.crystal': (.6, .01, .02), 'Staff.wood': (.10, .055, .03)}.get(n, COL.get(n.split('.')[0], (.5, .5, .5))), (len(p), 1)))
PT, NR, CL = map(np.concatenate, (PT, NR, CL)); ims = []; print('points', len(PT))
for vw in kw.get('views', 'front,tq,left,back').split(','):
    az, el = VIEW[vw] if vw in VIEW else map(float, vw.split('/')); az, el = math.radians(az), math.radians(el); d = np.array([math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)]); r = np.array([math.cos(az), math.sin(az), 0]); u = np.cross(d, r); q = PT - c; x, y, w = q @ r, q @ u, q @ d
    if per: s = per / np.maximum(per - w, .05); x, y = x * s, y * s
    if 'cull' in kw: k0 = np.nonzero(NR @ d > -.02)[0]
    else: k0 = np.arange(len(PT))
    x, y, w = x[k0], y[k0], w[k0]
    X = np.floor(x / px + res / 2).astype(int); Y = np.floor(res / 2 - y / px).astype(int); Z = np.full((res, res), -9.); W = np.full((res, res), -1, np.int64); dep = w
    for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        k = np.nonzero((X + dx >= 0) & (X + dx < res) & (Y + dy >= 0) & (Y + dy < res))[0]; i = (Y[k] + dy) * res + X[k] + dx; o = np.lexsort((dep[k], i)); last = np.r_[i[o][1:] != i[o][:-1], True]; ii, kk = i[o][last], k[o][last]; e = dep[kk] - (.0004 if dx or dy else 0); m = e > Z.ravel()[ii]; Z.ravel()[ii[m]] = e[m]; W.ravel()[ii[m]] = kk[m]
    hit = W >= 0; N = np.zeros((res, res, 3)); N[hit] = NR[k0[W[hit]]]; bk = (N @ d) < 0; N[bk] *= -1; N = np.stack([gaussian_filter(N[..., i], .6) for i in range(3)], -1); N /= np.linalg.norm(N, axis=-1)[..., None] + 1e-9; col = np.zeros((res, res, 3)); col[hit] = CL[k0[W[hit]]]
    Lk = -.45 * r + .62 * u + .64 * d; Lf = .8 * r + .1 * u + .5 * d; key = np.clip(N @ (Lk / np.linalg.norm(Lk)), 0, 1); fill = np.clip(N @ (Lf / np.linalg.norm(Lf)), 0, 1); hv = N @ np.array([0, 0, 1.]) * .5 + .5; occ = 0
    for s in (res / 160, res / 50, res / 18): Zz = np.where(hit, Z, Z[hit].min() if hit.any() else 0); wt = gaussian_filter(hit.astype(float), s); bl = gaussian_filter(np.where(hit, Zz, 0), s) / np.maximum(wt, 1e-6); occ = occ + np.clip((bl - Zz) / (s * px * 1.1), 0, 1.0) * .33
    sh = (.78 * key + .20 * fill + .30 * hv) * (1 - .85 * occ); im = np.clip(col * sh[..., None] * float(kw.get('gain', 1.6)), 0, 1) ** (1 / 2.2); im[~hit] = (.42, .44, .46); ims.append(im)
n = int(kw.get('cols', len(ims))); ims += [np.zeros_like(ims[0])] * (-len(ims) % n); g = np.concatenate([np.concatenate(ims[i:i + n], 1) for i in range(0, len(ims), n)], 0); Image.fromarray((g * 255).astype('u1')).save(out); print('CLAY', out, g.shape)
