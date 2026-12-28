"""Step 5: everything of bone and hair: horns, tusks, spikes, claws, teeth, goatee, the arrow of the tail, eyeballs; the skin gets a raised fold round each. work/high.npz ('Skin' + parts), work/parts.json (anchor joint per part)"""
from geo import *; from horn import horn; from foot import claws, frame
BONE = (.80, .74, .58); C = json.loads((P / 'scripts/parts.json').read_text())
def build(detail=True):
    """parts as {name: (v, f, colour, anchor)}; detail False: the light game versions"""
    d = np.load(P / 'work/skin.npz'); bn = [str(x) for x in d['bn']]; J, JT = dict(zip(bn, d['J'])), dict(zip(bn, d['JT'])); T = Tree(d['v'], d['f']); O = {}; seat = []
    k = lambda S, n: (S, n) if detail else ({14: 7, 12: 6, 10: 5}[S], {26: 9, 24: 8, 20: 7, 18: 6, 16: 5}[n])
    def add(name, p, r, S, n, ring, nr, anchor, mir=False, fold=True, sq=1., sink=.020):
        p = np.asarray(p, float); r = np.asarray(r, float); S_, n_ = k(S, n)
        for sx, t in ((1, '.L'), (-1, '.R')) if mir else ((1, ''),):
            q = p * [sx, 1, 1]; v, f = horn(q, r, S_, n_, ring if detail else 0, nr, sq, sink=sink, base=detail); O[name + t] = (v, f, BONE, anchor.replace('.L', t) if mir else anchor)
            if fold: seat.append((q[0], un(q[1] - q[0]), r[0]))
    for n, c in C['horn'].items():
        an = 'jaw' if n == 'Tusk' else 'head' if 'Horn' in n else 'shoulder01.L' if 'Shoulder' in n else {'Spine1': 'spine01', 'Spine2': 'spine01', 'Spine3': 'spine02', 'Spine4': 'spine03', 'Spine5': 'spine04', 'Spine6': 'spine05'}[n]; add(n, np.array(c['p']) / 100, np.array(c['r']) / 100, c['S'], c['n'], c['ring'] / 100, c['nr'], an, c['both'])
    for t, sx in (('.L', 1), ('.R', -1)):
        e, s, w = J['lowerarm01' + t], J['upperarm01' + t], J['wrist' + t]; b = un(un(e - s) + un(e - w)) + np.array([0, .9, .15]); b = un(b); q = T.ray([e], b, .3)[0][0]; o = e + b * (q if np.isfinite(q) else .05); c = C['elbow']; g = un(e - w); Lk = c['len'] / 100; pts = [o, o + b * Lk * .36 + g * Lk * .02, o + b * Lk * .70 + g * Lk * .12, o + b * Lk * .97 + g * Lk * .32]; r = np.array(c['r']) / 100; v, f = horn(pts, r, *k(12, 18), c['ring'] / 100 if detail else 0, 5, base=detail); O['ElbowSpike' + t] = (v, f, BONE, 'lowerarm01' + t); seat.append((pts[0], b, r[0]))
        K = {f: J[f'finger{f}-1' + t] for f in range(2, 6)}; al = un(np.mean(list(K.values()), 0) - w); ax = un(K[2] - K[5]); bk = np.cross(al, ax); bk = un(bk * -np.sign(bk @ (J['finger1-3' + t] - w)))
        for f in range(1, 6):
            a, b = J[f'finger{f}-3' + t], JT[f'finger{f}-3' + t]; dr = un(b - a); bb = bk if f > 1 else un(np.cross(dr, np.cross(un(J['finger1-2' + t] - w), dr)) * 1.); bb = un(bb - dr * (bb @ dr)); 
            if f == 1: bb = un(J['finger1-1' + t] - J['finger3-1' + t]); bb = un(bb - dr * (bb @ dr))
            L = C['finger']['len'][f - 1] / 100; o = b - dr * .013 + bb * .0008; pts = [o, o + dr * L * .36 + bb * .0022, o + dr * L * .72 + bb * .0012, o + dr * L - bb * .0045]; r = np.array(C['finger']['r']) / 100; v, f_ = horn(pts, r, *k(10, 16), 0, 0, sink=.004, base=detail); O[f'Claw{f}' + t] = (v, f_, BONE, f'finger{f}-3' + t); seat.append((pts[0] + dr * .011, dr, r[0]))
        for i, (n, p, r) in enumerate(claws(J)): p = p * [sx, 1, 1]; v, f = horn(p, r, *k(12 if n == 'toe' else 10, 18 if n == 'toe' else 16), 0, 0, sink=.010, base=detail); O[f'{"ToeClaw" if n == "toe" else "HeelSpur"}{i if n == "toe" else i - 2}' + t] = (v, f, BONE, 'toe' + t if n == 'toe' else 'foot' + t); seat.append((p[0], un(p[1] - p[0]), r[0]))
    # teeth on an arc behind the lips
    import teeth; O |= teeth.build(T, J, detail)
    # goatee: a tapered lock of twisted strands
    g = C['goatee']; p = np.array(g['p']) / 100; r = np.array(g['r']) / 100; S_, n_ = (40, 90) if detail else (6, 11); c = spline(p, n_); u = np.linspace(0, 1, n_); Lp = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; rr = np.interp(u, Lp / Lp[-1], r); v, f = tube(c, rr, S_, (0, -1, 0))
    if detail: a = np.tile(np.arange(S_) / S_ * 2 * math.pi, n_); un_ = np.repeat(u, S_); c_ = np.repeat(c, S_, 0); q = v[:n_ * S_]; k_ = 1 + .16 * np.cos(5 * a + 9 * un_) + .10 * np.cos(9 * a - 14 * un_) + .05 * np.cos(17 * a + 20 * un_); v[:n_ * S_] = c_ + (q - c_) * k_[:, None]
    O['Goatee'] = (v, f, (.78, .74, .64), 'jaw'); seat.append((p[1] * .5 + p[0] * .5, un(p[1] - p[0]), r[0] * .9))
    # the flat arrow of the tail
    A = C['arrow']; tp = json.loads((P / 'scripts/tune.json').read_text())['tail']['path']; ax = spline(tp, 400); e, dr = ax[-1], un(ax[-1] - ax[-8]); L, hw, th, bb = (A[x] / 100 for x in ('len', 'half', 'thick', 'barb')); X = np.array([1., 0, 0]); N = un(np.cross(X, dr)); st = np.unique(np.r_[np.linspace(0, 1, 44), .15, .215, .26]) if detail else np.array([0, .14, .215, .26, .33, .52, .76, 1.]); rows = []
    for x in st:                       # half width over the length: slim neck, two barbs that point back, long straight blade
        s0 = np.array([0, .14, .215, .26, .52, .76, 1.]); w = np.interp(x, s0, [.0085, .0085, .012, hw, hw * .60, hw * .30, .0012]); t = np.interp(x, s0, [.0085, .0085, .0095, .0095, .0085, .006, .001]); q = np.linspace(0, 2 * math.pi, 24 if detail else 8, endpoint=False); cx = np.sign(np.cos(q)) * np.abs(np.cos(q)) ** 1.0; back = bb * np.exp(-((x - .26) / .05) ** 2) * np.abs(cx) ** 1.6; prof = (1 - np.abs(cx)) ** .8 * .9 + .1 * np.sqrt(np.maximum(1 - cx ** 2, 0)); rows.append(e - dr * .012 + dr * (x * L - back)[:, None] + X * (cx * w)[:, None] + N * (np.sign(np.sin(q)) * prof * t)[:, None])
    v, f = grid(np.array(rows), cap0=True, cap1=True); O['TailArrow'] = (v, outward(v, f), (.52, .56, .52), 'tail')
    b = Mesh.load(P / 'work/body.npz')
    for o in 'LR':                     # plain glowing balls
        v = b.p['Eye.' + o][0]; q = np.c_[2 * v, np.ones(len(v))]; s = np.linalg.lstsq(q, (v ** 2).sum(1), rcond=None)[0]; c = s[:3]; R = np.sqrt(s[3] + c @ c); n = (24, 16) if detail else (8, 6); th_ = np.linspace(.0, math.pi * .62, n[1])[1:]; ph = np.linspace(0, 2 * math.pi, n[0], endpoint=False); rows = c + R * np.stack([np.sin(th_)[:, None] * np.cos(ph), -np.cos(th_)[:, None] * np.ones(n[0]), np.sin(th_)[:, None] * np.sin(ph)], -1); v, f = grid(rows); v = np.vstack([v, c - [0, R, 0]]); f += [[len(v) - 1, i, (i + 1) % n[0]] for i in range(n[0])]; f = [q_ if np.cross(v[q_[1]] - v[q_[0]], v[q_[2]] - v[q_[0]]) @ (v[q_[0]] - c) > 0 else q_[::-1] for q_ in f]; O['Eye.' + o] = (v, f, (.95, .78, .10), 'head')
    return O, seat
def folds(v, f, seat):
    """a fine-meshed ridge and a thin dark crease of skin round every horn"""
    from scipy.spatial import cKDTree
    for lv in range(3):
        nr = np.zeros(len(v), bool); K = cKDTree(v)
        for o, a, r in seat: nr[K.query_ball_point(o, max((3.2 - .5 * lv) * r, .008))] = 1
        if lv: ed = np.linalg.norm(v[f] - v[np.roll(f, 1, 1)], axis=2).max(1); big = np.zeros(len(v), bool); big[f[ed > .0016].ravel()] = 1; nr &= big
        v, f = refine(v, f, nr)
    E = edges(f); K = cKDTree(v); n = vnorm(v, f)
    for o, a, r in seat:
        k = np.array(K.query_ball_point(o, 3.6 * r + .004)); q = v[k] - o; h = q @ a; d_ = np.linalg.norm(q - h[:, None] * a, axis=1); x = d_ / r; w = ((n[k] @ a) > -.35) * ss(3.4 * r + .004, 2.2 * r, np.linalg.norm(q, axis=1)); no = un(n[k][x < 1.6].mean(0)) if (x < 1.6).any() else a
        lump = 1 + .22 * np.sin(5 * np.arctan2(q @ un(np.cross(a, [.3, .5, .8])), q @ np.cross(a, un(np.cross(a, [.3, .5, .8])))) + o[0] * 90); v[k] += (no * .55 + n[k] * .45) * ((.30 * r * np.exp(-((x - 1.55) / .36) ** 2) * lump - .10 * r * np.exp(-((x - 1.08) / .14) ** 2)) * w)[:, None]
    mk = np.zeros(len(v))
    for o, a, r in seat: mk[K.query_ball_point(o, 3 * r)] = .6
    return smooth(v, E, 4, .5, mk), f
if __name__ == '__main__':
    d = np.load(P / 'work/skin.npz'); O, seat = build(); v, f = folds(d['v'], d['f'], seat); m = Mesh(); m.add('Skin', v, f, (.46, .54, .42))
    for n, (a, b, c, k) in O.items(): m.add(n, a, b, c)
    m.save(P / 'work/high.npz'); (P / 'work/parts.json').write_text(json.dumps({n: q[3] for n, q in O.items()}, indent=0)); print('parts', len(O), 'triangles', len(m.tris()[1]), 'top', max(q[0][:, 2].max() for q in m.p.values()).round(4))
