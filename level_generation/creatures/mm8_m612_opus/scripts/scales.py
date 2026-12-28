"""Reptile scales in space (28 Dec, "the user's word on the gog"): plates laid out on the fine skin (work/frozen/skin.npz), so they run across every chart border and follow the body from the head outwards.
field() -> per vertex size (metres across), stretch (length / width), strength and running direction; plates(F, K) -> the centres, thrown at random with the wanted spacing, then evened out a few rounds into loose rows;
look(p, n, Q) -> per texel edge distance, place within the plate, plate number. Settings: scales.json."""
import json
import numpy as np
from scipy.spatial import cKDTree
from geo import P, edges, smooth, vnorm
from zones import joints, noise, ss
unit = lambda x: x / (np.linalg.norm(x, axis=-1, keepdims=True) + 1e-12)
def seg(p, a, b):
    d = b - a; t = np.clip((p - a) @ d / (d @ d), 0, 1); return np.linalg.norm(p - a - t[:, None] * d, axis=1), t
def field(v, f, fam, K):
    J = joints(); n = vnorm(v, f); e = edges(f); ax, y, z = np.abs(v[:, 0]), v[:, 1], v[:, 2]; m = v * [np.sign(1), 1, 1]; sx = np.sign(v[:, 0]); w = np.c_[ax, y, z]; nw = np.c_[n[:, 0] * sx, n[:, 1], n[:, 2]]; j = lambda x: np.abs(J['B_L_' + x][0]) * np.array([1, 0, 0]) + J['B_L_' + x] * [0, 1, 1]; S = {k: x / 1000 for k, x in K['size'].items()}
    s = np.full(len(v), S['back']); r = np.full(len(v), K['stretch']); d = np.tile([0., 0, -1], (len(v), 1)); k = np.ones(len(v)); isin = lambda *a: np.isin(fam, a)
    # trunk: large on the back and the shoulders, small to the breastbone, the belly and the flanks under the arm
    t = isin('Torso'); front = ss(-.1, .6, -n[:, 1]); sh = ss(.20, .07, np.linalg.norm(w - j('UpperArm') - [0, 0, .02], axis=1)); inner = ss(.30, .08, ax + .35 * np.abs(z - 1.30))
    st = S['back'] + (S['chest'] - S['back']) * front; bz = ss(1.20, 1.15, z); st = st + (S['belly'] - st) * front * bz * ss(.17, .10, ax); st = st + (S['flank'] - st) * ss(.3, .8, nw[:, 0]) * ss(1.30, 1.22, z) * ss(.95, 1.05, z); st = st + (S['shoulder'] - st) * sh * (1 - .55 * front * ss(1.40, 1.30, z)); st = st + (S['chest'] * .62 - st) * front * ss(.055, .02, ax) * ss(1.18, 1.22, z); st = st + (S['neck'] - st) * ss(1.385, 1.43, z); st = st + (S['inner'] - st) * ss(.90, .83, z) * ss(.09, .03, ax) * ss(-.3, .3, -n[:, 2] - .2 * n[:, 1])
    s = np.where(t, st, s); r = np.where(t, K['stretch'] + (K['belly_stretch'] - K['stretch']) * front * bz * ss(.12, .07, ax) * ss(.93, .97, z), r); d[t] = (np.c_[sx * .75 * ss(1.18, 1.32, z) * ss(.03, .12, ax), 0 * z, -np.ones(len(z))])[t]
    # arms: large outside and behind, small inside; plates on the elbow
    a = isin('Arm'); A, B, C = j('UpperArm'), j('Forearm'), j('Hand'); u = unit(C - A); out = unit(np.array([1, .35, .55]) - u * (np.array([1, .35, .55]) @ u)); o = ss(-.55, .55, nw @ out); sa = S['inner'] + (S['arm'] - S['inner']) * o; wr = ss(.14, .02, np.linalg.norm(w - C, axis=1)); sa = sa + (S['hand'] * 1.25 - sa) * wr; el = ss(.062, .030, np.linalg.norm(w - B - np.array([.02, .035, .0]), axis=1)) * ss(-.1, .5, nw @ unit(np.array([.4, .8, .1]))); sa = sa + (S['plate'] - sa) * el; da = np.where(((w - B) @ u > 0)[:, None], unit(C - B), unit(B - A)); s = np.where(a, sa, s); d[a] = (da * np.c_[sx, sx * 0 + 1, sx * 0 + 1])[a]
    # hands: fine, plates on the knuckles and along the backs of the fingers
    h = isin('Hand'); M = j('Finger31'); back = ss(-.2, .5, nw @ unit(np.array([1., .25, .35]))); sh_ = S['palm'] + (S['hand'] - S['palm']) * back
    for q in range(1, 6):
        for g in (1, 2, 3): kn = ss(.0135, .0060, np.linalg.norm(w - j(f'Finger{q}{g}') - np.array([.009, 0, .004]), axis=1)) * back; sh_ = sh_ + (S['knuckle'] * (1.25 if g == 1 else .9) - sh_) * kn
    s = np.where(h, sh_, s); fd = unit(np.array([.25, -.1, -.95])); d[h] = (np.tile(fd, (len(v), 1)) * np.c_[sx, sx * 0 + 1, sx * 0 + 1])[h]
    # legs: large in front and outside, small inside and in the hollow of the knee; plate on the knee
    l = isin('Leg'); A, B, C = j('Thigh'), j('Calf'), j('Foot'); o = ss(-.75, .45, nw @ unit(np.array([.8, -.45, 0]))); sl = S['inner'] + (np.where(z > .5, S['thigh'], S['shin']) - S['inner']) * o; sl = sl + (S['inner'] - sl) * ss(.10, .04, np.abs(z - B[2])) * ss(.0, .6, n[:, 1]) * .8; kn = ss(.080, .035, np.linalg.norm((w - B - [0, -.055, .015]) * [1, .6, .9], axis=1)) * ss(.1, .6, -n[:, 1]); sl = sl + (S['plate'] * 1.15 - sl) * kn; sl = sl + (S['foot'] - sl) * ss(.18, .08, z); s = np.where(l, sl, s); d[l] = (np.where((z > B[2])[:, None], unit(B - A), unit(C - B)) * np.c_[sx, sx * 0 + 1, sx * 0 + 1])[l]
    q = isin('Foot'); s = np.where(q, S['palm'] + (S['foot'] * (1 + .35 * ss(.06, .02, z) * ss(-.09, -.13, y)) - S['palm']) * ss(-.3, .3, n[:, 2] + .3), s); d[q] = np.where((y < -.02)[:, None], [0, -1, -.35], [0, -.25, -1.])[q]
    # tail: rows of plates, smaller to the tip
    T = np.array([J[f'B_Tail{i}'] for i in range(1, 11)]); T = np.vstack([T, T[-1] * 2 - T[-2]]); D = np.array([seg(v, T[i], T[i + 1])[0] for i in range(10)]); i = D.argmin(0); tl = isin('TailA', 'TailB', 'TailArrow'); at = (i + np.array([seg(v, T[g], T[g + 1])[1] for g in range(10)])[i, np.arange(len(v))]) / 10; s = np.where(tl, S['tail'] * np.interp(at, [0, .3, 1], [1.15, 1., .42]), s); r = np.where(tl, K['stretch'] * 1.1, r); d[tl] = unit(np.diff(T, axis=0))[i][tl]
    # head: very fine round eyes, nose and mouth, larger on the brow and the skull; the ears nearly bare
    hd = isin('Head'); c = np.array([0, -.165, 1.53]); face = ss(.02, -.05, y) * ss(1.60, 1.575, z) * ss(1.43, 1.455, z) * ss(.088, .070, ax); s_h = S['skull'] + (S['face'] - S['skull']) * face; br = np.exp(-((z - np.interp(ax, [.0, .02, .05, .08], [1.588, 1.588, 1.603, 1.606])) / .011) ** 2) * ss(-.05, -.10, y); s_h = s_h + (S['brow'] - s_h) * br; mu = ss(.075, .045, np.linalg.norm((v - [0, -.165, 1.465]) * [1, .6, 1.3], axis=1)); s_h = s_h + (S['lip'] - s_h) * mu; ey = ss(.036, .022, np.linalg.norm((w - [.036, -.15, 1.568]) * [1, .4, 1.3], axis=1)); s_h = s_h + (S['lip'] - s_h) * ey; er = ss(.092, .104, ax); s_h = s_h + (S['ear'] - s_h) * er; s = np.where(hd, s_h, s); k = np.where(hd, 1 - .55 * er, k); dh = unit((v - c) * [1.1, 1, 1.4]); dh = np.where(er[:, None] > .5, unit(np.c_[sx, 0 * z + .1, 0 * z + .9]), dh); d[hd] = dh[hd]
    s = np.exp(smooth(np.log(s)[:, None], e, 30, .6)[:, 0]); r = smooth(r[:, None], e, 30, .6)[:, 0]; k = smooth(k[:, None], e, 20, .6)[:, 0]
    d = smooth(d, e, 60, .6); d = d - (d * n).sum(1)[:, None] * n; return dict(v=v, f=f, n=n, s=s * (1 + .10 * noise(v, 55)), r=r, k=k, d=unit(d))
def dist(q, m, Q, i, off=.4):
    """q (n,3), normals m, candidates i (n,k) -> size-free distance and place along the plate"""
    x = q[:, None] - Q['p'][i]; al = (x * Q['d'][i]).sum(2); nz = (x * Q['n'][i]).sum(2); pe = np.maximum((x * x).sum(2) - al * al - nz * nz, 0); r = Q['r'][i]; e = Q['e'][i]; a_ = al / np.sqrt(e) / r; u = np.sqrt(a_ * a_ + pe * e / r ** 2 * (1 + Q.get('taper', 0) * np.clip(a_, -1, 1.2)) ** 2 + off * nz * nz / r ** 2); u = u + 9 * ((Q['n'][i] * m[:, None]).sum(2) < -.1); return u, al / np.sqrt(e) / r
def plates(F, K, seed=7):
    g = np.random.default_rng(seed); v, f = F['v'], F['f']; c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); A = np.linalg.norm(c, axis=1) / 2; sz = F['s'][f].mean(1); w = A / sz ** 2; N = int(w.sum() * 34); t = g.choice(len(f), N, p=w / w.sum()); b = g.dirichlet((1, 1, 1), N)[..., None]; pick = lambda x: (x[f[t]] * b).sum(1); p, n, d = pick(v), unit(pick(F['n'])), pick(F['d']); d = unit(d - (d * n).sum(1)[:, None] * n); s, e, k = ((F[x][f[t]] * b[..., 0]).sum(1) for x in 'srk')
    big = np.exp(np.clip(g.normal(0, K['vary'], N), -2 * K['vary'], 2.2 * K['vary'])); big = np.where(g.random(N) < K['lone'], big * K['lone_size'], big); C = dict(p=p, n=n, d=d, r=s / 2 * big, e=e); ta = K.get('taper', 0); o = np.argsort(-(big > 1.3 * np.exp(K['vary'])).astype(int), kind='stable'); T = cKDTree(p); state = np.zeros(N, 'i1'); rk = C['r']
    for a in range(0, N, 20000):
        nb = T.query_ball_point(p[o[a:a + 20000]], rk[o[a:a + 20000]] * 1.75, workers=8)
        for h, i in enumerate(o[a:a + 20000]):
            if state[i]: continue
            j = np.array(nb[h]); taken = j[state[j] == 1]
            if len(taken) and (np.linalg.norm(p[taken] - p[i], axis=1) < K['pack'] * (rk[taken] + rk[i])).any(): state[i] = 2; continue
            state[i] = 1
    ch = np.flatnonzero(state == 1); Q = {x: C[x][ch].copy() for x in C}; Q['taper'] = ta; print('plates', len(ch), 'of', N, 'size mm', np.percentile(Q['r'] * 2e3, [2, 25, 50, 75, 98]).round(1))
    for _ in range(K['even']):      # every plate moves to the middle of what belongs to it
        i = cKDTree(Q['p']).query(p, k=9, workers=8)[1]; u, _a = dist(p, n, Q, i); j = i[np.arange(N), u.argmin(1)]; wt = 1 / s ** 2 * s ** 2; cn = np.bincount(j, wt, len(ch)); q = np.stack([np.bincount(j, wt * p[:, x], len(ch)) / np.maximum(cn, 1e-9) for x in range(3)], 1); q = np.where(cn[:, None] > 0, q, Q['p']); near = T.query(q, workers=8)[1]; Q['p'], Q['n'], Q['d'], Q['e'] = p[near], n[near], d[near], e[near]; Q['r'] = Q['r'] * .5 + .5 * (s[near] / 2 * big[ch])
    Q['k'] = k[T.query(Q['p'])[1]]; Q['round'] = K['round']; Q['over'] = K['over'] * ss(1.455, 1.40, Q['p'][:, 2]); Q['tone'] = g.normal(0, 1, len(ch)).clip(-2, 2); Q['tilt'] = g.normal(0, 1, (len(ch), 2)).clip(-2, 2); Q['s'] = s[T.query(Q['p'])[1]]; return Q
def look(p, n, Q):
    """Overlapping plates: each reaches over the root of the next one, the upper one (nearer the head) hides the lower. Where Q["over"] is 0 (the head) or no plate reaches, the border lies half way between neighbours.
    -> E distance inside the own border (m), U 0 centre .. 1 border, A -1 root .. 1 free end, W across, I plate, C distance from the border of the plate that lies above (m; .05 = none), V 1 where a plate overlaps, 0 at half-way borders"""
    T = cKDTree(Q['p']); N = len(p); E, U, L, W, C, V = (np.zeros(N, 'f4') for _ in range(6)); I = np.zeros(N, 'i4')
    for a in range(0, N, 200000):
        c = slice(a, a + 200000); i = T.query(p[c], k=16, workers=8)[1]; u, al = dist(p[c], n[c], Q, i, .02); r = np.arange(len(u)); ov = Q['over'][i]; ins = u < ov
        # the way it was: half-way borders, corners rounded
        o = np.argsort(u, 1)[:, :4]; u1, u2 = u[r, o[:, 0]], u[r, o[:, 1]]; k = i[r, o[:, 0]]; k2 = i[r, o[:, 1]]; Z = np.stack([u[r, o[:, h]] - u1 for h in (1, 2, 3)], 1) / 2; Z = -Q['round'] * np.log(np.exp(-Z / Q['round']).sum(1)); sep = np.linalg.norm(Q['p'][k] - Q['p'][k2], axis=1) / ((Q['r'][k] + Q['r'][k2]) / 2); e0 = Z * Q['r'][k] * np.clip(2 / np.maximum(sep, .8), .5, 1.6); u0 = u1 / np.maximum(u2, 1e-6)
        # the uppermost plate over this point: the one whose free end is nearest
        hi = np.where(ins, al + .15 * (Q['tone'][i] > 0), -9); b = hi.argmax(1); on = ins.any(1); kb = i[r, b]; ub, ob = u[r, b], ov[r, b]; e1 = (ob - ub) * Q['r'][kb]; up = (hi.max(1)[:, None] < al + .15 * (Q['tone'][i] > 0)) & ~ins & (ov > .5); cs = np.where(up, (u - ov) * Q['r'][i], .05).min(1)
        k = np.where(on, kb, k); E[c] = np.where(on, e1, e0); U[c] = np.where(on, ub / np.maximum(ob, .1), u0); L[c] = np.where(on, al[r, b] / np.maximum(ob, .1), al[r, o[:, 0]]); I[c] = k; C[c] = np.where(on, cs, .05); V[c] = on; x = p[c] - Q['p'][k]; W[c] = (np.cross(Q['n'][k], Q['d'][k]) * x).sum(1) / Q['r'][k]
    return E, U, L, W, I, C, V
