"""Random search for the draw: tune_shot.py seed n -> best settings by how deep (mm) hand, cuff and forearm of the drawing arm go into head, collar, tunic and plate."""
import io, contextlib, sys
src = (__import__('pathlib').Path(__file__).parent / 'clips.py').read_text().split('t, R, root, foot, frot, act = attack()')[0]
quiet_ = lambda: contextlib.redirect_stdout(io.StringIO())
with quiet_(): exec(src)
from scipy.spatial import cKDTree
def arrow_way(R, p, hs, B, G, dn, qd, k0, k1, grow, **k): return np.repeat(dn[k1][None], k1 - k0 + 1, 0)
Aset = np.nonzero((isp('Hand.R', 'Cuff.R') | isp('Mail.R') & (np.abs(V[:, 0]) > .33)))[0]; Bset = isp('Skin', 'Coif', 'Helmet', 'Gorget', 'Tunic', 'Strap') & ~(isp('Tunic') & (np.abs(V[:, 0]) > .17)) & (V[:, 2] > .95); BF = FC[Bset[FC].all(1)]; PL = isp('Pauldron'); PF = FC[PL[FC].all(1)]
def deep(R, root, fr):
    p = fk(R[fr], root[fr]); S_ = skin(R[fr], p); o = []
    for v in S_:
        best = 0
        for F_, off in ((BF, 0), (PF, 0)):
            t = v[F_]; n = unit(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) + 1e-12); q = np.concatenate([t.mean(1), t[:, 0] * .6 + t[:, 1] * .2 + t[:, 2] * .2, t[:, 1] * .6 + t[:, 0] * .2 + t[:, 2] * .2, t[:, 2] * .6 + t[:, 1] * .2 + t[:, 0] * .2]); d, i = cKDTree(q).query(v[Aset], distance_upper_bound=.05); k = np.isfinite(d); s = ((v[Aset][k] - q[i[k]]) * n[i[k] % len(F_)]).sum(1); a = np.abs(s) > .45 * d[k]; best = max(best, -(s[a].min() if a.any() else 0))
        o.append(best * 1000)
    return np.array(o)
rng = np.random.default_rng(int(sys.argv[1])); best = None; base = dict(a=np.array(ANCHOR), t=math.degrees(TILT), o=math.degrees(OPENING), d=DRAW); X_ = np.array([ANCHOR[0], ANCHOR[1], ANCHOR[2], math.degrees(TILT), math.degrees(OPENING), DRAW]); SC = np.array([.018, .016, .016, 9, 7, .02]); fr = np.r_[5:30]
def ev(x):
    global ANCHOR, TILT, OPENING, DRAW
    ANCHOR = x[:3]; TILT, OPENING = np.radians(x[3:5]); DRAW = x[5]
    try:
        with quiet_() as f: t, R, root, foot, frot, act = attack(); legs_to(R, root, foot, frot); R, root, nock, arrow = shot(t, R, root)
    except Exception as e: return 1e9, None, 0
    rolls(R); plates(R); short = float([l for l in f.getvalue().split('\n') if 'bow arm short' in l][0].split()[-1]); d = deep(R, root, fr); gate_ = d[fr <= 24]; w = bend(R, 'R')[16:25].max(); return (gate_ ** 1.3).mean() + 1.5 * d.max() ** .9 + .02 * max(0, short + 18) ** 2 + .06 * max(0, w - 28) ** 2 + .12 * max(0, x[4] - 38) ** 2 + 2e4 * np.linalg.norm((x[:3] - base['a']) * [1, 1, 1]) ** 2 * .6, d, (short, round(float(w)))
c0 = ev(X_); print('start', round(c0[0], 1), c0[1].round().astype(int).tolist(), c0[2], flush=True); best, bx, bd = c0[0], X_, c0
for i in range(int(sys.argv[2])):
    x = bx + rng.normal(0, 1, 6) * SC * (1.0 if i % 3 else .35); c = ev(x)
    if c[0] < best: best, bx, bd = c[0], x, c; print(i, round(best, 1), x.round(3).tolist(), 'deep', c[1].round().astype(int).tolist(), c[2], flush=True)
