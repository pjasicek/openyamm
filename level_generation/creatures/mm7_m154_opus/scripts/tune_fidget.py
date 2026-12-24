"""Random search for the idle: tune_fidget.py seed n -> bow place and hand way with the string clear of the bow arm and the drawing hand clear of the body."""
import io, contextlib, sys
T_ = (__import__('pathlib').Path(__file__).parent / 'tune_shot.py').read_text().split('rng = np.random')[0]
exec(T_.replace("split('t, R, root, foot, frot, act = attack()')", "split('fidget()\\n')").replace("sys.argv[1]", "'0'"))
import types
GOT = {}
def put(name, R, root, *a, **k): GOT['R'], GOT['root'] = R, root
AF = FC[(isp('Mail.L') | isp('Hand.L') & (W[:, HL] > .5))[FC].all(1)]; LF = isp('Tunic', 'Thighs', 'Boot', 'Belt') & (V[:, 2] < 1.15)
def ev(x):
    global FZ, FY, FG, FP
    FZ, FY, FG, FP = x[:2], x[2:4], x[4:7], x[7:13]
    with quiet_() as f:
        try: fidget(zq=x[13])
        except Exception: return 1e9, None, None
    R, root = GOT['R'], GOT['root']; fr = np.arange(8, 72, 3); p = fk(R[fr], root[fr]); S_ = skin(R[fr], p); B = R[fr][:, HL] @ bow_in_hand; G = p[:, HL] + ein(R[fr][:, HL], bow_off); gap = []; low = []; bw = np.load(P / 'work/bow.npz')['v'][::4]
    for v, b, g_ in zip(S_, B, G):
        t = v[AF]; q = np.concatenate([t.mean(1), t[:, 0], t[:, 1], t[:, 2]]); s = g_ + np.array([[0, BRC, z] for z in np.linspace(-TIE, TIE, 120)]) @ b.T; gap.append(cKDTree(q).query(s)[0].min()); low.append(cKDTree(v[LF]).query(bw @ b.T + g_)[0].min())
    d = deep(R, root, fr); gap, low = np.array(gap) * 1000, np.array(low) * 1000; err = float(f.getvalue().split('mm')[-1]) if 'mm' in f.getvalue() else 99; w = max(bend(R, 'L').max(), 0), bend(R, 'R').max()
    c = (np.maximum(0, 10 - gap) ** 1.5).mean() * 2 + (np.maximum(0, 14 - low) ** 1.5).mean() + (d ** 1.3).mean() * 1.5 + d.max() + 3 * max(0, err - 1) + .15 * max(0, w[0] - 32) ** 2 + .1 * max(0, w[1] - 38) ** 2 + 60 * np.linalg.norm((x - X0) / SC / 14 ** .5) ** 2 / 100
    return c, d, (gap.round().astype(int).tolist(), int(low.min()), err, [round(float(y)) for y in w])
X0 = np.array([-.74, -.42, -.10, .25, .20, -.325, .925, -.07, .05, .01, -.13, .05, -.06, .19]); SC = np.array([.12, .15, .25, .25, .04, .04, .05, .05, .06, .04, .06, .06, .06, .03]); rng = np.random.default_rng(int(sys.argv[1])); best, bd = ev(X0)[0], None; bx = X0; print('start', ev(X0), flush=True)
for i in range(int(sys.argv[2])):
    x = bx + rng.normal(0, 1, 14) * SC * (1.0 if i % 3 else .35) * (rng.random(14) < .6); c = ev(x)
    if c[0] < best: best, bx = c[0], x; print(i, round(best, 1), x.round(3).tolist(), 'deep', c[1].round().astype(int).tolist(), c[2], flush=True)
