"""Feet of the gaits: gait_fit.py <clip> <most heel rise per frame, mm> tries roll-off, steepest foot, lift and swing and prints the settings whose heel stays under that rise at the height it had (H0) while ball and heel clear the ground and the leg reaches. No file is written."""
import sys, itertools, json, numpy as np, gaits as G
name = sys.argv[1]; c0 = dict(G.C[name]); c0.setdefault('roll', .5); c0.setdefault('peak', [c0['push'] + c0.get('trail', 20), .25]); rng = np.random.default_rng(3); n = c0['n']; ns = round(c0['stance'] * n)
real = (G.M.reach, G.M.arm, G.M.setwrist, G.M.alongarm, G.M.loopeven); idt = lambda O, *a, **k: O
FREE = {'Walking': 13, 'Running': 25, 'Sprint': 30}[name]; TIP = np.array([[.193, -.176, -.036], [.193, -.146, -.036], [.236, -.112, -.036], [.17, -.05, -.036]])      # lowest point of the swinging foot, toes with their bend (mm above the ground)
def low(q):
    j, a = G.IX['LeftToeBase'], G.IX['LeftFoot']; z = np.concatenate([np.einsum('fab,kb->fka', q['R'][:, i], TIP[k] - G.POS[i])[..., 2] + q['p'][:, i, 2:3] for i, k in ((j, [0, 1, 2]), (a, [3]))], 1).min(1); f0 = int(np.argmin(np.abs(np.array([np.abs(np.roll(q['heelraw'], -s) - q['heel']).sum() for s in range(n)])))); return np.roll(z[:n], -f0) * 1000 - G0
def drag(q, c):
    """cm the lowest toe travels over the ground while under 6 mm, as motion_trace/toe_drag.py counts it"""
    j = G.IX['LeftToeBase']; x = np.einsum('fab,kb->fka', q['R'][:, j], TIP[:3] - G.POS[j]) + q['p'][:, j, None]; step = c['stride'] / n; o = 0
    for i in range(n):
        k = x[i, :, 2].argmin(); d = -(x[i + 1, k, 1] - x[i, k, 1]) + step
        if x[i, k, 2] < .006 and d > .4 * step: o += d
    return o * 100
def score(c, full=False):
    G.M.reach = G.M.arm = G.M.setwrist = G.M.alongarm = G.M.loopeven = idt
    try: q, _ = G.gait(name, c)
    finally: G.M.reach, G.M.arm, G.M.setwrist, G.M.alongarm, G.M.loopeven = real
    score.q = q; h, b = q['heel'], q['ball']; r = np.diff(np.r_[h, h[0]]); k = np.arange(n) > ns; m = low(q)[ns + 2:n - 1].min(); e = np.abs(np.diff(np.r_[r, r[0]])).max(); f = 3 * max(0, r.max() - AIM) + 1.0 * max(0, -r.min() - AIM) + .25 * e + 5 * max(0, FREE - m) + 4 * max(0, drag(q, c) - 7) + 3 * q['short'] * 1000 + 1.5 * abs(h.max() - H0) + 40 * max(0, -h.min() - 1) + 60 * abs(c['push'] / c0['push'] - 1); return f, r, h, b, q['short'] * 1000
G0 = 0.; H0 = {'Walking': 190, 'Running': 395, 'Sprint': 490}[name] * float(__import__('os').environ.get('HIGH', 1)); AIM = float(sys.argv[2]); best = (score(c0)[0], c0); s = 1.
lim = dict(roll=(.27, .8), push=(18, 60), lift=(.03, .4), early=(.45, 1.15), follow=(.1, 1.2), retract=(.1, 1.), liftpow=(1., 2.))
for i in range(int(sys.argv[3]) if len(sys.argv) > 3 else 500):
    c = json.loads(json.dumps(best[1])); c.setdefault('liftpow', 1.15)
    for k, (a, b) in lim.items():
        if rng.random() < .5: c[k] = float(np.clip(c[k] + rng.normal() * (b - a) * .16 * s, a, b))
    if rng.random() < .6: c['peak'] = [float(np.clip(c['peak'][0] + rng.normal() * 10 * s, c['push'] + 2, 95)), float(np.clip(c['peak'][1] + rng.normal() * .08 * s, .12, .6))]
    x = score(c)[0]
    if x < best[0]: best = (x, c)
    s = max(.15, s * .994)
f, r, h, b, sh = score(best[1]); print(name, 'was', {k: c0.get(k) for k in (*lim, 'peak')}); print(name, 'now', json.dumps({k: (round(v, 3) if not isinstance(v, list) else [round(x, 3) for x in v]) for k, v in best[1].items() if k in (*lim, 'peak')})); print(name, 'drag cm %.0f' % drag(score.q, best[1])); print(name, 'low', low(score.q).round()); print(name, 'rise', r.round(), 'max %.0f fall %.0f' % (r.max(), r.min()), '\n  heel', h.round(), '\n  ball', b.round(), 'short %.0f' % sh)
