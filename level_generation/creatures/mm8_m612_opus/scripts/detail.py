"""The layer over the graded paint, computed in space so that it runs across chart borders: stipple of the whole skin (dimples of 6 to 12 mm, irregular in size, shape and place), folds at the horn roots, painted lids.
seams(D) -> distance of each skin texel to the next painted part; stipple(...), roots(...), eyes(...) change col, nb, orm, mask, emit of SAVE in place. Settings: paint_tune.json "stipple", "roots", "eye"."""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from zones import noise, ss, joints, quiet
P = Path(__file__).resolve().parents[1]
def seams(pos, fam, skin):
    """metres to the nearest skin texel of another part (at most .08)"""
    d = np.full(len(pos), .08); sub = np.arange(0, len(pos), 7); T = {f: cKDTree(pos[sub][fam[sub] == f]) for f in np.unique(fam)}
    for f in T:
        k = fam == f
        for g in T:
            if g != f: d[k] = np.minimum(d[k], T[g].query(pos[k], distance_upper_bound=.08, workers=6)[0].clip(0, .08))
    return d
def coarse(p, n, fam):
    """size of the grain 0 fine .. 1 coarse, and its strength: none on arms, shoulders, face and ears, even on breast, flanks, back, legs and tail (zones.quiet)"""
    back = ss(-.1, .5, n[:, 1]); q = quiet(p, n, fam); h = fam == 'Head'; s = np.where(h, .30 * ss(.6, 0., q) + .10, np.clip(1 - .96 * q, 0, 1)); s = np.where(h & (np.abs(p[:, 0]) > .095), 0, s); return .35 + .45 * back, s
def points(pos, nor, fam, area, T, seed=612, size=1., count=420000):
    """centres of the dimples: thrown at random, none nearer to another than its own size asks; every seventh place stays empty"""
    r = np.random.default_rng(seed); i = r.choice(len(pos), min(count, len(pos)), replace=False, p=area / area.sum()); p, n, f = pos[i], nor[i], fam[i]; c, s = coarse(p, n, f); rad = size * (T['r0'] + T['r1'] * c) * 1e-3 * np.exp(r.normal(0, .12, len(p))); nb = cKDTree(p).query_ball_point(p, rad * T['gap'], workers=6); state = np.zeros(len(p), 'i1')
    for j in range(len(p)):
        if state[j] == 0:
            state[j] = 1
            for k in nb[j]:
                if k != j and state[k] == 0 and n[k] @ n[j] > 0: state[k] = 2
    k = (state == 1) & (r.random(len(p)) > .03); p, n, rad, s = p[k], n[k], rad[k], s[k]; a = r.normal(size=p.shape); a -= (a * n).sum(1)[:, None] * n; a /= np.linalg.norm(a, axis=1)[:, None]; return dict(p=p, n=n, r=rad, a=a, e=r.uniform(1., 1.7, len(p)), s=s * r.uniform(.6, 1.05, len(p)))
def dimples(p, n, Q):
    """0 = open skin, 1 = bottom of a dimple; and the depth in metres"""
    v = np.zeros(len(p), 'f4'); dep = np.zeros(len(p), 'f4'); T = cKDTree(Q['p'])
    for a in range(0, len(p), 400000):
        q, m = p[a:a + 400000], n[a:a + 400000]; _, i = T.query(q, k=6, workers=6); w = 1 + .28 * noise(q, 3.2)
        for j in range(6):
            k = i[:, j]; d = q - Q['p'][k]; al = (d * Q['a'][k]).sum(1); l2 = (d * d).sum(1); u = np.sqrt((al / Q['e'][k]) ** 2 + np.maximum(l2 - al * al, 0)) / Q['r'][k] * w; f = np.clip(1 - u * u, 0, 1) ** 1.4 * Q['s'][k] * ((m * Q['n'][k]).sum(1) > .1); v[a:a + 400000] = np.maximum(v[a:a + 400000], f); dep[a:a + 400000] = np.maximum(dep[a:a + 400000], f * Q['r'][k])
    return v, dep
def folds_belly(p, be):
    """where the painted ladder goes (0..1), four soft cross folds of uneven length, slant and depth as brightness, and their height in metres"""
    x, _, z = p.T; zone = be * ss(.165, .115, np.abs(x)) * ss(.925, .97, z); br = np.zeros(len(p)); h = np.zeros(len(p))
    for z0, sl, cu, xl, xr, a in ((1.142, .10, .9, .062, .075, .75), (1.108, -.06, .5, .080, .058, 1.), (1.066, .05, .2, .060, .078, .85), (1.018, -.09, -.5, .064, .046, .6)):
        d = z - (z0 + sl * x + cu * x * x * 4 + .0045 * noise(p * [1, .3, .3], 22)); end = ss(1.15, .35, np.abs(x + .006 * noise(p, 15)) / np.where(x < 0, xl, xr)) * (.8 + .3 * noise(p, 17)).clip(.3, 1.2); w = .0075 + .003 * noise(p, 25); v = a * end * (np.exp(-(d / w) ** 2) - .45 * np.exp(-((d - .017) / .012) ** 2)); br -= .30 * v; h -= .0020 * v
    return zone, br * be, h * be
def bump(D, h, k):
    """adds the slope of a height map (metres) to the normals"""
    g0, g1 = np.gradient(h); D['nb'][..., 0] -= g1 * D['px'] * k; D['nb'][..., 1] += g0 * D['px'] * k
def stipple(SAVE, sk, T, L):
    X = np.concatenate([D['pos'][sk[w]] for w, D in SAVE.items()]); N = np.concatenate([D['nor'][sk[w]] for w, D in SAVE.items()]); F = np.concatenate([D['fam'][sk[w]] for w, D in SAVE.items()]); A = np.concatenate([1 / D['px'][sk[w]] ** 2 for w, D in SAVE.items()]); A = A * (coarse(X, N, F)[1] > .05); Q = points(X, N, F, A, T, count=T['count']); print('grain', len(Q['p']), 'radius mm', np.percentile(Q['r'] * 1e3, [5, 50, 95]).round(2))
    for w, D in SAVE.items():
        a = D['mat'] == D['mn'].index('skin'); p, n = D['pos'][a], D['nor'][a]; v, dep = dimples(p, n, Q); q = quiet(p, n, D['fam'][a]); pa = D['mask'][..., 2][a]; core = ss(.6, .95, pa) * (1 - D['belly'][a]); k = T['dark'] * (1 + .4 * np.clip(D['shade'][a], 0, 1)) * (1 - .7 * core) * (1 - .4 * D['belly'][a]); fine = noise(p, 1.7) * (1 - .6 * q)
        s = coarse(p, n, D['fam'][a])[1]; m = (1 - k * v) / (1 - k * s * (v.sum() / s.sum())) * (1 + T['light'] * ss(.35, 0, v) * (1 - q)) * (1 + .018 * noise(p, 60) + .015 * fine); m /= np.average(m); D['col'][a] *= m[:, None]; pn = np.clip(pa * (1 - T['breast'] * v * ss(1., .5, pa) * (1 - D['belly'][a])), 0, 1); D['mask'][..., 2][a] = pn; D['mask'][..., 0][a] += pa - pn; t = ((pa - pn) / np.maximum(pa, .05))[:, None]; D['col'][a] = D['col'][a] * (1 - .6 * t) + D['tone'][a] * .55 * t
        D['orm'][..., 1][a] = np.clip(D['orm'][..., 1][a] + T['rough'] + .06 * v + .02 * fine, .2, 1); h = np.zeros(D['mat'].shape, 'f4'); h[a] = -dep; bump(D, h, T['depth'])
def frames(D, k):
    """unit normal, tangent and bitangent of the texels k, as bump and roots use them"""
    n = D['nor'][k]; tx = D['dx'][k]; tx = tx - (tx * n).sum(1)[:, None] * n; tx /= np.maximum(np.linalg.norm(tx, axis=1), 1e-9)[:, None]; ty = -D['dy'][k]; ty = ty - (ty * n).sum(1)[:, None] * n; ty -= (ty * tx).sum(1)[:, None] * tx; ty /= np.maximum(np.linalg.norm(ty, axis=1), 1e-9)[:, None]; return n, tx, ty
def level_cuts(SAVE, cuts, T):
    """at every cut of the uv both sides get the same colour, relief and roughness: the mean of both sides in space, full at the cut and gone after T['reach'] metres; padding texels too"""
    C = cKDTree(cuts); B = []
    for w, D in SAVE.items():
        a = D['mat'] == D['mn'].index('skin'); i = np.flatnonzero(a.ravel()); d = C.query(D['pos'].reshape(-1, 3)[i], distance_upper_bound=T['reach'] * 2, workers=6)[0]; i = i[d < T['reach'] * 2]; k = np.unravel_index(i, a.shape); d = d[d < T['reach'] * 2]; n, tx, ty = frames(D, k); nb = D['nb'][k]; W = nb[:, :1] * tx + nb[:, 1:2] * ty + nb[:, 2:] * n; own = D['own0'][k]; B.append((D, k, d, n, tx, ty, own, np.c_[D['col'][k], W, D['orm'][k], D['mask'][k][:, :3]]))
    P_ = np.concatenate([x[0]['pos'][x[1]][x[6]] for x in B]); N_ = np.concatenate([x[3][x[6]] for x in B]); V = np.concatenate([x[7][x[6]] for x in B]); key = np.c_[np.round(P_ / (T['mean'] * .4)), np.round(N_)].astype('i4'); _, m, c = np.unique(key, axis=0, return_inverse=True, return_counts=True); m = m.ravel(); av = lambda x: np.stack([np.bincount(m, x[:, i]) / c for i in range(x.shape[1])], -1); P_, N_, V = av(P_), av(N_), av(V).astype('f4'); K = cKDTree(P_); n_ = 0      # one mean per 0.9 mm cell, so that the finer side does not weigh more
    for D, k, d, n, tx, ty, own, val in B:
        for e in np.array_split(np.flatnonzero(d < T['reach']), 24):
            dist, j = K.query(D['pos'][k][e], k=40, distance_upper_bound=T['mean'] * 2.2, workers=6); ok = np.isfinite(dist); j = np.where(ok, j, 0); g = np.exp(-(np.where(ok, dist, 1.) / T['mean']) ** 2) * ok * ((N_[j] * n[e][:, None]).sum(2) > .5); s = g.sum(1); m = (V[j] * g[..., None]).sum(1) / np.maximum(s, 1e-6)[:, None]; w = (ss(T['reach'], T['reach'] * .2, d[e]) * (s > 1e-3))[:, None]; o = val[e] * (1 - w) + m * w; q = tuple(x[e] for x in k); D['col'][q] = o[:, :3]; W = o[:, 3:6]; D['nb'][q] = np.c_[(W * tx[e]).sum(1), (W * ty[e]).sum(1), np.maximum((W * n[e]).sum(1), .2)]; D['orm'][q] = o[:, 6:9]; D['mask'][q[0], q[1], :3] = o[:, 9:12]; n_ += len(e)
    print('texels led together at the cuts', n_)
def roots(SAVE, sk, ST, T, L):
    """skin gathered round each horn and spike in folds of uneven length and width, partly up on the horn; the turned ring of the bake goes"""
    for w, D in SAVE.items():
        bone = D['mat'] == D['mn'].index('bone'); skin = D['mat'] == D['mn'].index('skin'); names = [x for x in np.unique(D['pn'][bone]) if not x.startswith(('Claw', 'ToeClaw'))]; H = np.zeros(D['mat'].shape, 'f4')
        for x in names:
            r = np.random.default_rng(sum(map(ord, x)) * 7); b = bone & (D['pn'] == x); o = b & D['own0']; p = D['pos'][o]; ds = ST.signed(p, .5); low = np.abs(ds) < max(.003, np.percentile(np.abs(ds), 6)); c = p[low].mean(0); up = (ds > .004) & (ds < max(.4 * ds.max(), .02)); ax = p[up].mean(0) - c; ax /= np.linalg.norm(ax); q = p[low] - c; rr = np.median(np.linalg.norm(q - (q @ ax)[:, None] * ax, axis=1)); reach = np.clip(T['reach'] * rr, .009, .024); e1 = np.cross(ax, [.3, .1, .9]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
            K = r.integers(8, 13); th = np.sort((np.arange(K) + r.uniform(-.38, .38, K)) / K * 2 * np.pi); wd = r.uniform(.10, .26, K); ln = r.uniform(.45, 1.15, K); am = r.uniform(.45, 1., K); tw = r.uniform(-.5, .5, K)
            def polar(p): q = p - c; h = q @ ax; u, v = q @ e1, q @ e2; return h, np.hypot(u, v), np.arctan2(v, u)
            def folds(t, e):      # e: 0 at the horn, 1 at the end of the folds
                f = np.zeros(len(t))
                for i in range(K): d = (t - th[i] - tw[i] * e + np.pi) % (2 * np.pi) - np.pi; f = np.maximum(f, am[i] * np.exp(-(d / wd[i] / (1 + .5 * e)) ** 2) * ss(ln[i], .25 * ln[i], e))
                return f
            near = skin & (np.linalg.norm(D['pos'] - c, axis=2) < rr + 2.2 * reach); p = D['pos'][near]; h, ro, t = polar(p); e = (ro - rr) / reach; ok = (D['nor'][near] @ ax > -.2) & (np.abs(h) < rr + reach); W = ss(1.45, .55, e + .26 * noise(p, 9)) * ok; ring = ok & (e > 1.1) & (e < 1.9)
            if ring.sum() < 50: print('no ring', x, near.sum(), round(rr, 4), ax.round(2)); continue
            tone = np.median(D['col'][near][ring], 0); mk = np.median(D['mask'][near][ring], 0); f = folds(t, np.maximum(e, 0)); env = ss(1.25, .3, e); g = np.ones(len(p)) * (1 + .62 * (f - .40) * env); cr = np.clip(.30 - f, 0, 1) / .30 * env; g *= 1 - .42 * cr * ss(1., .1, e); g *= 1 - T['shadow'] * ss(.42, -.05, e + .10 * noise(p, 4)); g *= 1 + .06 * noise(p, 3)
            col = D['col'][near]; keep = col / np.maximum((col @ L)[:, None], .02) * (tone @ L); D['col'][near] = col * (1 - W)[:, None] + (.4 * keep + .6 * tone) * g[:, None] * W[:, None]; nl = D['nor'][near]; A = np.c_[np.ones(ring.sum()), p[ring] - c]; fit, *_ = np.linalg.lstsq(A, nl[ring], rcond=None); wn = np.c_[np.ones(len(p)), p - c] @ fit; wn /= np.linalg.norm(wn, axis=1)[:, None]      # the smooth skin as if the collar of the mesh were not there
            tx = D['dx'][near]; tx = tx - (tx * nl).sum(1)[:, None] * nl; tx /= np.maximum(np.linalg.norm(tx, axis=1), 1e-9)[:, None]; ty = -D['dy'][near]; ty = ty - (ty * nl).sum(1)[:, None] * nl; ty -= (ty * tx).sum(1)[:, None] * tx; ty /= np.maximum(np.linalg.norm(ty, axis=1), 1e-9)[:, None]; want = np.c_[(wn * tx).sum(1), (wn * ty).sum(1), np.maximum((wn * nl).sum(1), .3)]; want /= np.linalg.norm(want, axis=1)[:, None]; W2 = (W * .92)[:, None]; D['nb'][near] = D['nb'][near] * (1 - W2) + want * W2; H[near] += (f * env * W * T['height'] * rr * (.6 + .4 * noise(p, 5).clip(-1, 1))).astype('f4'); D['orm'][..., 1][near] = D['orm'][..., 1][near] * (1 - W) + (.62 + .1 * cr) * W
            p = D['pos'][b]; h, ro, t = polar(p); ds = ST.signed(p, .5); f = folds(t, np.zeros(len(p))); lip = .0012 + T['lip'] * rr * (f * .8 + .16 + .10 * noise(p, 4)); on = ss(.0007, -.0007, ds - lip); c0 = D['col'][b]; sh = 1 - .5 * ss(.0055, 0., ds - lip); s_ = tone * (.62 + .45 * f)[:, None] * (1 + .06 * noise(p, 3))[:, None]; D['col'][b] = c0 * sh[:, None] * (1 - on)[:, None] + s_ * on[:, None]; D['mask'][b] = np.where((on > .5)[:, None], mk, D['mask'][b]); H[b] += (on * (.3 + f) * .10 * rr).astype('f4'); D['orm'][..., 1][b] = D['orm'][..., 1][b] * (1 - on) + .64 * on
        bump(D, H, 1.)
def eyes(D, T, L):
    """the lids are painted on the ball: a slanted slit stays open, its outer corner up; the rest is dark creased skin in the colour of the tier"""
    a = D['mat'] == D['mn'].index('eye'); p = D['pos'][a]; s = np.sign(p[:, 0]); E = T['eye']; O = E['open']; x = np.abs(p[:, 0]); u = (x - O['x0']) / (O['x1'] - O['x0']); uc = np.clip(u, 0, 1); mid = O['z0'] + (O['z1'] - O['z0']) * uc + O['bow'] * np.sin(np.pi * uc); hh = O['h'] * np.clip(np.sin(np.pi * uc ** .85), 0, 1) ** .7 * ((u > 0) & (u < 1)); v = p[:, 2] - mid; edge = np.abs(v) - hh; op = ss(.0007, -.0004, edge + .0003 * noise(p, 2.2)); up = v > 0
    crease = np.zeros(len(p))
    for d, wd, k in ((.0022, .0006, .5), (.0046, .0007, .35)): crease = np.maximum(crease, k * np.exp(-((edge - d - .0005 * noise(p, 5)) / wd) ** 2))
    skin = D['mat'] == D['mn'].index('skin'); q = D['pos']; near = skin & D['own0'] & (np.linalg.norm((np.abs(q[..., 0:1]) - (O['x0'] + O['x1']) / 2), axis=2) < .03) & (np.abs(q[..., 2] - (O['z0'] + O['z1']) / 2) < .018) & (q[..., 1] < D['pos'][a][:, 1].max()); t = np.percentile(D["col"][near], 75, axis=0); lid = t * E['lid_tone']; c = lid * (1 - .45 * crease)[:, None] * (1 + .25 * ss(.0015, .004, edge) * np.where(up, 1, .6))[:, None] * (1 - .55 * ss(.0016, 0, edge))[:, None] * (1 + .08 * noise(p, 1.6))[:, None]
    y = np.array(E['mid']) / 255; rim = np.array(E['rim']) / 255; k = ss(-.0004, -.0026, edge)[:, None]; ball = (rim * (1 - k) + y * k) * (1 - .45 * ss(.55, 1., v / np.maximum(hh, 1e-4)))[:, None]; D['col'][a] = c * (1 - op)[:, None] + ball * op[:, None]; D['emit'][a] = ball * E['emit'] * op[:, None]; D['orm'][a] = np.where((op > .5)[:, None], [.6, .3, 0], [.3, .62, 0]); D['mask'][a] = np.where((op > .5)[:, None], 0, [1, 0, 0, 0]); h = np.zeros(D['mat'].shape, 'f4'); h[a] = (1 - op) * .0008 - crease * .0006; bump(D, h, 1.); print('eye open share', round(float(op.mean()), 3), 'lid tone', (t * 255).round())
