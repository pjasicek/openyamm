"""Lays the thumb of a finished fist over its first two fingers: thumb.py R|L <in.json> <out.json> [starts=24]. R: the sword hand (grip.json), L: the free fist (fist_free.json). Rewrites only base[0] and hinge[0].
The thumb bows out of the palm, its middle bone crosses the end of the first finger and its end bone lies on the second finger, a little down towards the small finger. Phalanges are capsules."""
import json, sys
from motion import *
from scipy.optimize import least_squares
s, src, dst = sys.argv[1:4]; opt = dict(x.split('=') for x in sys.argv[4:]); D = json.loads(Path(src).read_text()); wr, F, A, N = g['hand' + s]; HL = ix[f'B_{s}_Hand']; K = [[ix[f'B_{s}_Finger{f}{i}'] for i in ('', 1, 2)] for f in range(5)]; TIP = [BR[K[f][2]].T @ (g['tips' + s][f] - Bp[K[f][2]]) for f in range(5)]
RAD = np.array([[12.5, 11.0, 9.8], [10.5, 9.8, 8.6], [10.5, 9.8, 8.8], [10.2, 9.5, 8.4], [9.2, 8.5, 7.4]]) * 1e-3; RG = .0122; np.set_printoptions(suppress=True, precision=1, linewidth=170)
def chain(f, base, h):
    R = BR[HL]; p = Bp[HL]; o = []
    for i in range(3): k = K[f][i]; p = p + R @ loc[k]; R = R @ BR[par[k]].T @ (rv(np.asarray(base)) if i == 0 else np.eye(3)) @ BR[k] @ rv(np.array([0, h[i], 0])); o.append(p)
    return np.array(o + [p + R @ TIP[f]])
seg = lambda a, b, m=8: a + (b - a) * np.linspace(0, 1, m)[:, None]; C = [chain(f, D['base'][f], np.radians(D['hinge'][f])) for f in range(1, 5)]; SG = [np.concatenate([seg(c[i], c[i + 1]) for i in range(3)]) for c in C]; RR = [np.repeat(RAD[j + 1], 8) for j in range(4)]
if 'axes' in D: lift = lambda q: F * q[0] + A * q[1] + N * q[2]; o0 = wr + lift(D['origin']); ax = unit(lift(D['axes'][1])); away = lambda p: np.linalg.norm((p - o0) - np.outer((p - o0) @ ax, ax), axis=1) - RG
else: away = None
topmost = lambda j: SG[j][(SG[j] @ N + RR[j]).argmax()] + N * (RR[j][(SG[j] @ N + RR[j]).argmax()] + RAD[0, 2] * .70)     # where the thumb's middle line passes over finger j
WANT = [unit(F * .62 + N * .45 - A * .30), unit(F * .55 - A * .80 - N * .15)]; T2 = topmost(1) - A * .004
GR = float(opt.get('grip', 0))
def th(x, full=False):
    q = chain(0, x[:3], [0, x[3], x[4]]); t = [seg(q[1], q[2])[2:], seg(q[2], q[3])]; cl = np.array([[(np.linalg.norm(t[i][:, None] - SG[j][None], axis=2) - RR[j][None]).min() - RAD[0, i + 1] for j in range(4)] for i in (0, 1)]); gr = np.array([away(t[i]).min() - RAD[0, i + 1] if away else 0. for i in (0, 1)])
    o = (2.2e3 * np.minimum(0, cl + .0022)).ravel().tolist() + (2.2e3 * np.minimum(0, gr + .0005)).tolist() + [.9e3 * max(0, cl[1][0]), 1.3e3 * max(0, cl[1][1])] + (.55e3 * (q[3] - T2)).tolist(); d = [unit(q[i + 2] - q[i + 1]) for i in (0, 1)]; o += (2.5 * (d[0] - WANT[0])).tolist() + (5 * (d[1] - WANT[1])).tolist()
    if GR: o[-6:] = [.25 * y for y in o[-6:]]; o[-9:-6] = [.15 * y for y in o[-9:-6]]; o += [GR * 1.5e3 * max(0, gr[0]), GR * 2.2e3 * max(0, gr[1])]      # grip=1: the thumb lies on the handle, whatever finger that puts it on
    o += [.5 * np.linalg.norm(x[:3]), 25 * max(0, np.linalg.norm(x[:3]) - 1.25), 25 * max(0, x[3] - 1.15), 25 * max(0, x[4] - 1.35), 25 * max(0, .05 - x[3]), 25 * max(0, .12 - x[4])]; return (q, cl, gr, d) if full else np.array(o)
rng = np.random.default_rng(int(opt.get('seed', 3))); r = sorted((least_squares(th, np.r_[rng.normal(0, .7, 3), rng.uniform(.1, .9), rng.uniform(.2, 1.2)], max_nfev=50, diff_step=1e-4) for _ in range(int(opt.get('starts', 24)))), key=lambda r: r.cost); x = r[0].x; q, cl, gr, d = th(x, True)
print(s, 'thumb costs', [round(z.cost, 1) for z in r[:5]], 'base', np.degrees(x[:3]), 'hinges', np.degrees(x[3:]), '\nclearance mm to the four fingers (middle, end)\n', cl * 1e3, 'to the grip', gr * 1e3, 'tip off its place', np.linalg.norm(q[3] - T2) * 1e3, 'directions reached', [(a @ b).round(2) for a, b in zip(d, WANT)])
D['base'][0] = x[:3].tolist(); D['hinge'][0] = [0., *np.degrees(x[3:]).tolist()]; Path(dst).write_text(json.dumps(D, indent=1))
