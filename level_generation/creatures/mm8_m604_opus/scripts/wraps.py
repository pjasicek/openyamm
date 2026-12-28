"""Step 3: the skin under the gear. One closed surface from body.npz, subdivided; torn leather on the trunk, bandage strips wound round arms, legs and shoulders one after another (every strip is a
tilted, wavering band of its own: s = distance to its plane), bony hands and feet. Out: work/skin.npz 'Skin' (detailed), work/skin_mid.npz (coarser copy with the same relief for low.py), work/skin_w.npz (weights, region 0 bare 1 bandage 2 leather, relief)."""
import sys
from limb import *
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d as gf1
PI = math.pi; m0 = Mesh.load(P / 'work/body.npz'); r_ = np.load(P / 'work/body_rig.npz'); bn = [str(x) for x in r_['bn']]; J = dict(zip(bn, r_['J'])); JT = dict(zip(bn, r_['JT']))
def refine(v, f, at, lim, it=6):
    """splits every edge longer than lim, all triangles stay joined; at: attributes"""
    f = tri(f)
    for _ in range(it):
        e = np.sort(np.stack([f, np.roll(f, -1, 1)], 2).reshape(-1, 2), 1).astype('i8'); k, inv = np.unique(e[:, 0] * len(v) + e[:, 1], return_inverse=True); a, b = k // len(v), k % len(v); L = np.linalg.norm(v[a] - v[b], axis=1); on = L > lim
        if not on.any(): break
        nw = np.full(len(k), -1); nw[on] = len(v) + np.arange(on.sum()); v = np.vstack([v, (v[a[on]] + v[b[on]]) / 2]); at = np.vstack([at, (at[a[on]] + at[b[on]]) / 2]); m = nw[inv].reshape(-1, 3); c = (m >= 0).sum(1); O = [f[c == 0]]
        i = c == 3; q, w = f[i], m[i]; O += [np.stack(z, 1) for z in ((q[:, 0], w[:, 0], w[:, 2]), (w[:, 0], q[:, 1], w[:, 1]), (w[:, 2], w[:, 1], q[:, 2]), (w[:, 0], w[:, 1], w[:, 2]))]
        i = c == 1; q, w = f[i], m[i]; s = (w >= 0).argmax(1); R = np.arange(len(q)); g = lambda j: q[R, (s + j) % 3]; h = w[R, s]; O += [np.stack([g(0), h, g(2)], 1), np.stack([h, g(1), g(2)], 1)]
        i = c == 2; q, w = f[i], m[i]; s = (w < 0).argmax(1); R = np.arange(len(q)); g = lambda j: q[R, (s + j) % 3]; h1, h2 = w[R, (s + 1) % 3], w[R, (s + 2) % 3]; O += [np.stack([g(0), g(1), h1], 1), np.stack([g(0), h1, h2], 1), np.stack([h1, g(2), h2], 1)]
        f = np.vstack(O)
    return v, f, at
def build(levels, lim=0):
    v, f, _ = m0.p['Body']; f = [list(q) for q in f]; v, f, W = cc(v, f, levels, r_['W']); f = np.asarray(f)
    if lim: v, f, W = refine(v, f, W, lim); v = smooth(v, edges(f), 3, .5)
    E = edges(f); N = vnorm(v, tri(f)); grp = lambda *k: W[:, [i for i, n in enumerate(bn) if any(n.startswith(q) or (q + '.') in n for q in k)]].sum(1)
    side = lambda s, *k: W[:, [i for i, n in enumerate(bn) if n.endswith(s) and any(n.startswith(q) for q in k)]].sum(1)
    H = np.zeros(len(v)); reg = np.zeros(len(v))
    hand = grp('wrist', 'finger', 'metacarpal'); foot = grp('foot', 'toe'); arm = grp('upperarm', 'lowerarm') + hand; leg = grp('upperleg', 'lowerleg') + foot
    # ---- bony hands and feet
    D = np.zeros(len(v))
    def ridge(p, w, h, on, up=None):
        nonlocal D
        c = spline(np.asarray(p, float), 60); u = np.linspace(0, 1, 60); wd = np.interp(u, np.linspace(0, 1, np.size(w)), np.atleast_1d(w)); hh = np.interp(u, np.linspace(0, 1, np.size(h)), np.atleast_1d(h)); i = np.flatnonzero(on); d, k = cKDTree(c).query(v[i]); ok = d < 4 * wd.max(); i, d, k = i[ok], d[ok], k[ok]; al = 1. if up is None else ss(.05, .55, N[i] @ up); D[i] += hh[k] * np.exp(-(d / wd[k]) ** 2) * al
    for s, k in (('.L', 1), ('.R', -1)):
        w = J['wrist' + s]; K = {q: J[f'finger{q}-1' + s] for q in range(2, 6)}; F_ = un(np.mean(list(K.values()), 0) - w); T_ = un(K[2] - K[5]); pn = np.cross(F_, T_); pn = pn * (1 if pn @ (JT['finger1-3' + s] - w) > 0 else -1); back = -pn; h = side(s, 'wrist', 'finger', 'metacarpal') > .5; Tr = Tree(v[:], tri(f)) if k == 1 else Tr
        top = lambda p: (lambda t: p + back * (t if np.isfinite(t) else .012))(float(Tr.ray(np.array([p + back * .06]), -back[None], .08)[0][0]) * -1 + .06)
        for q in range(2, 6):
            a = top(w + F_ * .012 + (K[q] - w) @ T_ * .45 * T_); b = top(K[q] - F_ * .004); ridge([a, top((a + b) / 2), b], (.0040, .0036, .0046), (.0008, .0022, .0030), h, back)
            if q < 5: g = (K[q] + K[q + 1]) / 2 - F_ * .012; ridge([top(w + F_ * .035 + (g - w) @ T_ * .7 * T_), top(g)], .0058, (-.0008, -.0026), h, back)
            P0 = [J[f'finger{q}-{i}' + s] for i in (1, 2, 3)] + [JT[f'finger{q}-3' + s]]
            for i in (1, 2): ridge([P0[i] - F_ * .001, P0[i] + F_ * .001], .0125, .0011, h)                  # knuckles thick, the bones between them thin
            for i in range(3): c_ = (P0[i] * .5 + P0[i + 1] * .5); ridge([c_ - (P0[i + 1] - P0[i]) * .12, c_ + (P0[i + 1] - P0[i]) * .12], .0125, -.0014 if i < 2 else -.0004, h)
        ridge([top(w + F_ * .02 + T_ * .018), J['finger1-2' + s] + back * .006, J['finger1-3' + s] + back * .008], (.004, .004), (.0012, .0020), h, None)
        a = J['foot' + s]; ft = side(s, 'foot', 'toe') > .5; up = np.array([0, 0, 1.])
        for q in range(1, 6):
            t = J.get(f'toe{q}-1' + s); 
            if t is None: continue
            e = a * [1, 1, 0] + (t - a) * [.25, .25, 0] + [0, 0, .085]; g = t + [0, 0, .013]; ridge([e, (e + g) / 2 + [0, 0, .010], g], .0046, (.0010, .0028, .0022), ft, up)
        for sg in (1, -1): ridge([a + [sg * .034, .004, .012], a + [sg * .034, .000, .004]], .015, .0045, ft | (side(s, 'lowerleg') > .3))
    v = v + N * smooth(D[:, None], E, 6 if lim else 1, .5); N = vnorm(v, tri(f))
    # ---- leather: from the neck to a ragged edge under the belt, cut out round the arms
    rg = np.random.default_rng(604); P0 = lambda s: J['upperarm01' + s]; x, y, z = v.T
    def wav(p, n, amp, seed, sc=1.):
        """soft random numbers over space"""
        r = np.random.default_rng(seed); o = 0
        for _ in range(n): k = r.normal(size=3) * sc; o = o + np.sin(p @ k + r.uniform(0, 6.28))
        return o * amp / math.sqrt(n)
    ed = np.full(len(v), 9.)
    for s, k in (('.L', 1), ('.R', -1)): c = P0(s) + np.array([k * -.012, 0, -.030]); q = (v - c) / [.105, .16, .150]; ed = np.minimum(ed, (np.linalg.norm(q, axis=1) - 1) * .11 + .35 * np.maximum(.10 - np.abs(x), 0))
    ed = np.where(np.sign(x) * x < .05, .1, ed); low = z - (1.085 + .030 * np.cos(2 * np.arctan2(x, -y)) * -1 + .02 * (np.abs(x) > .09)); ed = np.minimum(ed, low * .9)
    rag = wav(v, 9, .0065, 1, 60) + wav(v, 9, .0040, 2, 170); ed = ed + rag; L = ss(-.0016, .0022, ed); L[arm > .75] = 0
    rh = .0062 * L + .0016 * np.exp(-((ed - .005) / .005) ** 2) * L                                              # thickness, a dried rim
    an = np.arctan2(x, -(y - .02)); ribs = 0
    for i in range(7):                                                                                             # ribs: slanting, uneven, broken at the breast bone and the spine
        zc = 1.330 + i * .0465; sl = -.060 * np.abs(np.sin(an)) - .012 * np.cos(an) + wav(np.c_[an, an * 0, an * 0], 4, .004, 30 + i, 3.); d = (z - zc - sl) / (.0125 + .002 * math.sin(i * 2.1)); ribs = ribs + np.exp(-d * d) * (.65 + .35 * np.sin(an * 3 + i)) * ss(.10, .55, np.abs(np.sin(an)))
    rh = rh + L * (.0120 * ribs * ss(1.28, 1.36, z) * ss(1.70, 1.62, z) - .0030)
    rh = rh + L * (wav(v, 12, .0014, 3, 90) - .0022 * np.maximum(0, wav(v * [1, 1, 2.2], 10, 1., 4, 120) - .9))
    # holes: small, uneven, more of them between the ribs; each with a curled rim
    trunk = np.flatnonzero((L > .95) & (z > 1.30) & (z < 1.66)); hx = []
    for i in rg.permutation(trunk):
        if all(np.linalg.norm(v[i] - q) > .034 for q in hx) and abs(x[i]) > .010: hx.append(v[i])
        if len(hx) >= 84: break
    hole = np.zeros(len(v))
    for i, c in enumerate(hx):
        t1 = un(np.cross([0, 0, 1.], N[np.argmin(np.linalg.norm(v - c, axis=1))])); j = np.flatnonzero(np.linalg.norm(v - c, axis=1) < .035); q = v[j] - c; a_, b_ = q @ t1, q[:, 2]; th = rg.uniform(-.5, .5); a_, b_ = a_ * math.cos(th) + b_ * math.sin(th), -a_ * math.sin(th) + b_ * math.cos(th); R0 = rg.uniform(.0055, .0125); r = np.hypot(a_ / 1.35, b_ / .85) * (1 + .22 * np.sin(3 * np.arctan2(b_, a_) + i) + .12 * np.sin(5 * np.arctan2(b_, a_) + 2 * i)); g = ss(R0 + .0022, R0 - .0012, r); rh[j] = rh[j] * (1 - g) - .0060 * g + .0022 * np.exp(-((r - R0 - .0028) / .0024) ** 2); hole[j] = np.maximum(hole[j], g)
    # ---- bandages
    WR = []
    def strips(p0, p1, n, w, tilt, seed, mask, over=.86, th=.0056, ends=(0, 1)):
        r = np.random.default_rng(seed); ax = un(p1 - p0); L_ = np.linalg.norm(p1 - p0); e1 = un(np.cross(ax, [0, 1, .3])); e2 = np.cross(ax, e1); o_ = list(range(n)); 
        for i in range(0, n - 2, 3): o_[i], o_[i + 1] = o_[i + 1], o_[i]
        for i in o_:
            t = ends[0] + (ends[1] - ends[0]) * (i + .5 + r.uniform(-.22, .22)) / n; g = r.uniform(0, 6.28); ti = math.tan(math.radians(tilt * r.uniform(.25, 1.))); nn = un(ax + (e1 * math.cos(g) + e2 * math.sin(g)) * ti); WR.append((p0 + ax * L_ * t, nn, w * r.uniform(.70, 1.12), th * r.uniform(.8, 1.25), r.integers(1 << 30), mask, (p0, ax)))
    HL = np.zeros(len(v))
    for s, k in (('.L', 1), ('.R', -1)):
        j = lambda b: J[b + s]; a = side(s, 'upperarm', 'lowerarm', 'wrist', 'metacarpal', 'shoulder', 'clavicle'); g = side(s, 'upperleg', 'lowerleg', 'foot'); S_ = 10 if k == 1 else 50; ma = (x * k > .03) & (a > .12); ml = (x * k > -.004) & (g > .10)
        strips(j('lowerleg01'), j('foot') + [0, 0, .010], 13, .037, 13, S_ + 1, ml); strips(j('upperleg01') + [0, 0, .06], j('lowerleg01') + [0, 0, -.03], 16, .040, 15, S_ + 2, ml); strips(j('lowerarm01'), j('wrist') * 1.03 - j('lowerarm01') * .03, 10, .034, 16, S_ + 3, ma, th=.0044); strips(j('upperarm01') * .82 + j('lowerarm01') * .18, j('lowerarm01') * 1.06 - j('upperarm01') * .06, 11, .037, 14, S_ + 4, ma, th=.0048)
        c = j('upperarm01'); r2 = np.random.default_rng(S_ + 5)
        for i, (dx, tz, w_) in enumerate(((-.082, .30, .050), (-.050, .50, .052), (-.022, .15, .050), (.006, .35, .046), (.030, -.05, .044), (.052, .20, .042))): WR.append((c + np.array([k * dx, 0, .0]), un(np.array([k * 1., .12 * (-1) ** i, -.45 - tz * .4])), w_, .0050, r2.integers(1 << 30), (x * k > .06) & ((a > .02) | (z > 1.45)) & (np.linalg.norm(v - c, axis=1) < .20), (c, np.array([0, -1., 0]))))
        for i, (z0, sl) in enumerate(((1.075, .1), (1.045, -.12), (1.110, .05))): WR.append((np.array([k * .1, 0, z0]), un(np.array([k * sl, .06 * (-1) ** i, 1.])), .044, .0050, r2.integers(1 << 30), (x * k > -.002) & (z > .95) & (z < 1.25), (np.zeros(3), np.array([0, 0, 1.]))))
    cov = np.zeros(len(v)); idn = np.zeros(len(v))
    for q, (c, n_, w_, th, sd, mk, (o_, ax)) in enumerate(WR):
        i = np.flatnonzero(mk); s = (v[i] - c) @ n_; ok = np.abs(s) < w_ * .8; i, s = i[ok], s[ok]
        if len(i) == 0: continue
        p = v[i]; s = s + wav(p, 5, .0030, sd % 9999, 26) ; fr = (wav(p, 9, .0007, sd % 7777, 150) + wav(p, 9, .0006, sd % 6666, 420)) * (.35 + .9 * np.clip(wav(p, 5, 1., sd % 3333, 45), 0, 1.5)); hw = w_ / 2; M_ = ss(-hw - .0014 + fr, -hw + .0014 + fr, s) * ss(hw + .0014 + fr, hw - .0014 + fr, s); u = np.clip(s / w_ + .5, 0, 1); ph = np.random.default_rng(sd).uniform(0, 6.28, 3); fold = .00075 * np.sin(17 * u + ph[0] + wav(p, 4, 1.1, sd % 5555, 22)) + .0005 * np.sin(31 * u + ph[1] + wav(p, 4, 1.6, sd % 4444, 30)); pr = th * (.70 + .30 * u) + .0008 * (np.exp(-((u - .04) / .05) ** 2) + np.exp(-((u - .96) / .05) ** 2)) + fold; HL[i] = HL[i] * (1 - M_) + (.50 * HL[i] + pr) * M_; cov[i] = np.maximum(cov[i], M_); idn[i] = np.where(M_ > .5, q + 1, idn[i])
    HL = np.minimum(HL, .0125); un_ = np.clip(arm + leg, 0, 1); bare = np.clip(ss(.45, .8, hand) + ss(.55, .85, foot), 0, 1)
    for s in ('.L', '.R'): w = J['wrist' + s]; e = J['lowerarm01' + s]; t = (v - w) @ un(w - e); q = np.linalg.norm(v - w, axis=1) < .16; bare = np.where(q, ss(-.004 + rag * .5, .001 + rag * .5, t - .004), bare); a_ = J['foot' + s]; q = np.linalg.norm(v - a_, axis=1) < .20; bare = np.where(q, ss(.010, -.004, v[:, 2] - a_[2] - .010 + .10 * np.minimum(0, 0)), bare)
    rb = HL * cov * (1 - bare) - .0040 * (1 - cov) * (1 - bare) * (1 - L)                                         # dark gaps lie deeper
    h = np.where(L > .02, np.maximum(rh, rb * (1 - L)), rb); reg = np.where(L > .5, 2, np.where((cov > .5) & (bare < .5), 1, 0))
    fine = (wav(v, 9, .00011, 77, 260) + wav(v, 7, .00022, 78, 95)) * ss(.3, .7, bare); v2 = v + N * (smooth(h[:, None], E, 2 if lim else 1, .35) + fine[:, None]); v2[:, 2] = np.maximum(v2[:, 2], 0)
    return v2, f, W, reg, h, hole, idn, v
if __name__ == '__main__':
    v, f, W, reg, h, hole, idn, base = build(2, .0045 if 'quick' in sys.argv else .0030); m = Mesh(); m.add('Skin', v, f, (.55, .57, .50)); m.save(P / 'work/skin.npz'); C_ = np.array([(.50, .49, .44), (.62, .63, .53), (.24, .17, .13)]); t = tri(f); col = C_[reg.astype(int)][t[:, 0]]; col[hole[t].min(1) > .6] = (.07, .05, .04); gap = (reg == 0) & (np.abs(h) > .001); col[gap[t].all(1)] = (.16, .16, .13); np.savez_compressed(P / 'work/skin_w.npz', W=W.astype('f4'), bn=np.array(bn), reg=reg, h=h, hole=hole, idn=idn, col=col, base=base)
    v1, f1, W1, r1, h1, *_ = build(1); np.savez_compressed(P / 'work/skin_mid.npz', v=v1, f=f1, W=W1.astype('f4'), bn=np.array(bn), reg=r1, h=h1); print(len(v), 'points', len(v1), 'mid')
    S = [view(v, t, col, a, 0, at=(0, 0, .9), size=1.95, res=1100, wh=.75) for a in (0, 90, 180)]; sheet(S, 3, P / 'work/tmp/skin.png'); c = J['wrist.L'] + [.05, -.02, -.07]
    sheet([view(v, t, col, a, e, at=q, size=s_, res=700) for a, e, q, s_ in ((60, 10, c, .30), (-60, 10, c, .30), (0, 0, (0, 0, 1.5), .55), (180, 0, (0, 0, 1.5), .55), (25, 25, J['foot.L'] + [0, -.05, 0], .34), (0, 0, J['lowerleg01.L'], .5))], 3, P / 'work/tmp/skin2.png')
