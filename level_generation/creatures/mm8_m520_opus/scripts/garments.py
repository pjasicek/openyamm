"""Step 3: hair, brow, necklace, cords, wrist wraps, two ropes, hide, boots. Every piece is described once and built twice: HI (strands, twisted rope, ragged fur; for the bake)
and LO (the game mesh). Out: work/gear_hi.npz, work/gear_lo.npz, work/gear_at.npz (per vertex of LO: anchor xyz, chain u, v) and work/chains.json."""
import os
from limb import *
from scipy.spatial import cKDTree
PI = math.pi; m = Mesh.load(P / 'work/skin.npz'); v, f, _ = m.p['Skin']; t_ = tri(f); r_ = np.load(P / 'work/cage_rig.npz'); J = dict(zip(map(str, r_['bn']), r_['J'])); sw = np.load(P / 'work/skin_w.npz'); bn_ = [str(x) for x in sw['bn']]
aw_ = sw['W'][:, [i for i, n in enumerate(bn_) if any(q in n for q in ('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'))]].sum(1); T = Tree(v, t_); TB = Tree(v, t_[aw_[t_].max(1) < .55])      # TB: without the arms
rng = np.random.default_rng(520); HAIR, HIDE, TIER, CORD, WRAP, SOLE, STRAP, LINE = (.24, .20, .19), (.33, .22, .14), (.55, .30, .17), (.30, .18, .10), (.36, .25, .16), (.30, .20, .12), (.27, .16, .09), (.10, .07, .05)
HI = bool(int(os.environ.get('ARG', '0'))); OUT = {'hi': Mesh(), 'lo': Mesh()}; AT = {}; CH = {}
class Part:
    """one named piece of the mesh; every lo vertex keeps an anchor on the body and its place on a chain"""
    def __init__(s, name, col): s.n, s.c = name, col; s.q = {'hi': ([], [], 0), 'lo': ([], [], 0)}; s.at = []
    def add(s, k, v, f, at=None):
        if k == 'hi' and not HI: return
        V, F, o = s.q[k]; V.append(np.asarray(v, float)); F += [[int(i) + o for i in p] for p in f]; s.q[k] = (V, F, o + len(v))
        if k == 'lo': s.at.append(np.broadcast_to(at, (len(v), 5)).astype(float) if at is not None else np.c_[v, np.zeros((len(v), 2))])
    def done(s):
        for k in s.q:
            V, F, o = s.q[k]
            if o: assert np.isfinite(np.vstack(V)).all(), f'{s.n} {k}: not finite'; OUT[k].add(s.n, np.vstack(V), F, s.c)
        AT[s.n] = np.vstack(s.at)
def ring_tris(a, b, S, flip=False): return [[a + i, a + (i + 1) % S, b + (i + 1) % S, b + i][::-1 if flip else 1] for i in range(S)]
def cord(part, c, r, nlo, Slo, up, closed=False, tw=0, strands=3, at=None, nhi=260, Shi=14, caps=True, sag=0., rough=.10):
    """a rope along the dense path c: lo a plain tube, hi with twisted strands and fibres"""
    c = np.asarray(c, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([c, c[:1]]) if closed else c, axis=0), axis=1))]; cc_ = np.vstack([c, c[:1]]) if closed else c; upp = np.broadcast_to(np.asarray(up, float), c.shape); uu = np.vstack([upp, upp[:1]]) if closed else upp; per = d[-1]; rf = r if callable(r) else (lambda x: np.full(len(x), r))
    def tb(n, S, hi):
        x = np.linspace(0, 1, n, endpoint=not closed); p = np.stack([np.interp(x * per, d, cc_[:, k]) for k in range(3)], 1); u = np.stack([np.interp(x * per, d, uu[:, k]) for k in range(3)], 1); tg = (np.roll(p, -1, 0) - np.roll(p, 1, 0)) if closed else np.gradient(p, axis=0); tg = un(tg); u = un(u - tg * (u * tg).sum(1)[:, None]); b = np.cross(tg, u); a = np.linspace(0, 2 * PI, S, endpoint=False); R = np.repeat(rf(x)[:, None], S, 1)
        if hi: ph = a[None] * strands - 2 * PI * round(tw * per) * x[:, None]; R = R * (.80 + .20 * np.abs(np.cos(ph / 2)) ** .7 * 1.15) * (1 + rough * .7 * noise(ph * .9, x[:, None] * per * 45 + a[None] * .3, seed=44))
        rows = p[:, None] + R[..., None] * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * b[:, None]); vv, ff = grid(rows, close_v=closed, cap0=caps and not closed, cap1=caps and not closed); return vv, outward(vv, ff) if not closed else (ff if (np.cross(vv[tri(ff)[0, 1]] - vv[tri(ff)[0, 0]], vv[tri(ff)[0, 2]] - vv[tri(ff)[0, 0]]) @ (vv[tri(ff)[0]].mean(0) - p[0])) > 0 else [q[::-1] for q in ff])
    vv, ff = tb(nlo, Slo, 0); part.add('lo', vv, ff, at); 
    if HI: vv, ff = tb(nhi, Shi, 1); part.add('hi', vv, ff)
def clump(part, c, up, w, th, anchor=None, uv=None, curl=.25, lean=0., tip=1., rings=3, root=.80, crest=.22):
    """a lock of hair or fur along the path c: thick in the middle, edges bent to the body, ends in a point; three-sided in the game mesh"""
    c = np.asarray(c, float); up = np.broadcast_to(np.asarray(up, float), c.shape); sd = rng.random(6); q = np.linspace(0, 1, rings + 1); q[1:-1] = q[1:-1] ** .92; prof = lambda x: np.interp(x, [0, .25, .55, .8, .93, 1.], [root, 1., .98, .70, .36, .06 * tip])
    def frame(x):
        p = spline(c, 0, x); U = np.stack([np.interp(x, np.linspace(0, 1, len(c)), up[:, j]) for j in range(3)], 1); tg = un(np.gradient(p, axis=0)) if len(p) > 1 else un(c[-1:] - c[:1]); U = un(U - tg * (U * tg).sum(1)[:, None]); return p, np.cross(tg, U), U
    p, S, U = frame(q); v_ = []
    for i in range(rings): k_ = w * prof(q[i]); s_ = S[i] * w * lean * ss(.3, 1, q[i]); v_ += [p[i] - S[i] * k_ - U[i] * k_ * curl + s_, p[i] + U[i] * th * (crest if i == 0 else 1 if i < rings - 1 else .75) + s_, p[i] + S[i] * k_ - U[i] * k_ * curl + s_]
    v_.append(p[-1] + S[-1] * w * lean); v_ = np.array(v_); L = 3 * rings; f_ = [[3 * i + j, 3 * i + j + 3, 3 * i + (j + 1) % 3 + 3, 3 * i + (j + 1) % 3] for i in range(rings - 1) for j in range(3)] + [[L - 3 + j, L, L - 3 + (j + 1) % 3] for j in range(3)]; at = np.zeros((L + 1, 5)); xx = np.r_[np.repeat(q[:rings], 3), 1.]; at[:, :3] = c[0] if anchor is None else anchor; at[:, 3] = 0 if uv is None else uv[0]; at[:, 4] = xx if uv is None else uv[1] + (uv[2] - uv[1]) * xx; part.add('lo', v_, outward(v_, f_), at)
    if not HI: return
    n, mm = 48, 45; cx = np.linspace(-1, 1, mm); fr = .16 * np.sin(6 * cx + 6 * sd[0]) + .13 * np.sin(15 * cx + 6 * sd[1]); g = np.zeros((n, mm, 3)); t = np.linspace(0, 1, n)
    for j, x_ in enumerate(cx):
        tt = np.clip(t * (1.02 - .22 * abs(x_) ** 1.6 + fr[j] * .55 * (1 - .4 * abs(x_))), 0, 1.03); p, S, U = frame(np.clip(tt, 0, 1.)); pr = prof(tt); hh = (1 - np.abs(x_) ** 1.5) * th * np.interp(tt, [0, .22, .8, 1.02], [.22, 1, .8, .2]); r = th * (.32 * np.sin(9 * x_ + 2.4 * tt + 6 * sd[3]) + .22 * np.sin(19 * x_ - 3 * tt + 6 * sd[4]) + .11 * np.sin(37 * x_ + 6 * sd[5]) + .07 * np.sin(71 * x_ + 5 * tt + 9 * sd[1])); k_ = w * pr * x_ * (1 + .10 * np.sin(9 * tt + 6 * sd[2])); g[:, j] = p + S * (k_ + w * lean * ss(.3, 1, tt))[:, None] + U * (hh + r * np.interp(tt, [0, 1], [1, .5]) - w * pr * x_ * x_ * curl)[:, None]
    p, S, U = frame(np.linspace(0, 1, n)); nn = np.repeat(U[:, None], mm, 1); q_ = np.vstack([g.reshape(-1, 3), (g - nn * th * .5).reshape(-1, 3)]); I = np.arange(n * mm).reshape(n, mm); f_ = []
    for a in range(n - 1):
        for j in range(mm - 1): z_ = [I[a, j], I[a, j + 1], I[a + 1, j + 1], I[a + 1, j]]; f_ += [z_, [x + n * mm for x in z_[::-1]]]
    rim = [*I[0, :-1], *I[:-1, -1], *I[-1, :0:-1], *I[:0:-1, 0]]; f_ += [[rim[i], rim[i] + n * mm, rim[(i + 1) % len(rim)] + n * mm, rim[(i + 1) % len(rim)]] for i in range(len(rim))]; part.add('hi', q_, outward(q_, f_))
def out_normal(p, tree=None): return (tree or TB).near(np.atleast_2d(p), 1.)[4]
def push(p, gap, tree=None, it=4):
    """points moved out until they lie at least `gap` over the skin"""
    p = np.array(p, float); T_ = tree or TB
    for _ in range(it): d, i, q, _, n = T_.near(p, 1.); s = np.where(((p - q) * n).sum(1) < 0, -d, d); p = p + n * np.maximum(gap - s, 0)[:, None]
    return p
def pelt(p, bare=.5, tuft=1.):
    """relief of a worn pelt at the points p, metres: single tufts, each wide at its root and pointed below, laid over one another at random; strands down; bald leathery patches. bare: 0 all fur .. 1 mostly leather"""
    p = np.asarray(p, float); x, y, z = p.T; rg = np.random.default_rng(77); C_ = np.array([.0085, .0085, .0170]); k = np.unique(np.floor(p / C_).astype(int), axis=0); S_ = (k + rg.random(k.shape)) * C_; S_ = S_[cKDTree(p).query(S_)[0] < .008]; H_, L_, W_ = rg.uniform(.45, 1., len(S_)), rg.uniform(.050, .095, len(S_)), rg.uniform(.0034, .0072, len(S_)); sw_ = rg.normal(0, .10, (len(S_), 2))
    q = np.array([1, 1, .26]); idx = cKDTree((S_ - [0, 0, .022]) * q).query(p * q, 24)[1]; h = np.zeros(len(p)); bend = np.stack([noise(x * 9, y * 9, z * 14, seed=21), noise(x * 9, y * 9, z * 14, seed=22)], 1) * .010
    for j in range(idx.shape[1]): i = idx[:, j]; v_ = (S_[i, 2] - z) / L_[i]; u = np.linalg.norm(p[:, :2] + bend - S_[i, :2] - sw_[i] * (S_[i, 2] - z)[:, None], axis=1) / (W_[i] * np.clip(1.05 - v_, 0, 1) ** .7 + 1e-6); h = np.maximum(h, H_[i] * np.clip(1 - u ** 2.2, 0, 1) ** .7 * ss(-.05, .75, v_) * (v_ < 1.02))
    w = bend[:, 0]; fur = tuft * (.0046 * h + .0017 * noise((x + w) * 150, (y + w) * 150, z * 15, seed=24) + .0009 * noise((x + w) * 330, (y + w) * 330, z * 26, seed=25)); lea = .0012 * noise(x * 42, y * 42, z * 55, seed=26) + .0006 * noise(x * 150, y * 150, z * 150, seed=27); m_ = ss(.55 - .9 * bare, .80 - .9 * bare, noise(x * 8, y * 8, z * 10, seed=28)); return .0030 + fur * (1 - m_) + lea * m_
def worn(p, deep=.0030):
    """relief of soft wound leather: slack folds across the limb, grain, scuffs"""
    x, y, z = np.asarray(p, float).T; return deep * noise(x * 13, y * 13, z * 52 + 2.0 * noise(x * 9, y * 9, z * 9, seed=31), seed=32) + .0010 * noise(x * 60, y * 60, z * 75, seed=33) + .0005 * noise(x * 170, y * 170, z * 170, seed=34)
import pickle
ONLY = os.environ.get('ONLY', '').split(',') if os.environ.get('ONLY') else None
for i_, s_ in enumerate(('hair', 'clothes', 'boots')):          # ONLY=boots takes the other two from the last run
    ca = P / f'work/tmp/gear_{s_}_{int(HI)}.pkl'
    if ONLY and s_ not in ONLY and ca.exists(): d_ = pickle.loads(ca.read_bytes()); [OUT[k].p.update(d_[k]) for k in OUT]; AT.update(d_['at']); CH.update(d_['ch']); continue
    b_ = {k: set(OUT[k].p) for k in OUT}, set(AT), set(CH); rng = np.random.default_rng(520 + i_); exec((P / f'scripts/{s_}.py').read_text()); ca.parent.mkdir(exist_ok=True)
    ca.write_bytes(pickle.dumps({**{k: {n: x for n, x in OUT[k].p.items() if n not in b_[0][k]} for k in OUT}, 'at': {n: x for n, x in AT.items() if n not in b_[1]}, 'ch': {n: x for n, x in CH.items() if n not in b_[2]}}))
HI and OUT['hi'].save(P / 'work/gear_hi.npz'); OUT['lo'].save(P / 'work/gear_lo.npz'); np.savez(P / 'work/gear_at.npz', **AT); (P / 'work/chains.json').write_text(json.dumps(CH)); cnt = {n: len(tri(x[1])) for n, x in OUT['lo'].p.items()}; print('GEAR lo', sum(cnt.values()), cnt, '; hi points', sum(len(x[0]) for x in OUT['hi'].p.values()))
