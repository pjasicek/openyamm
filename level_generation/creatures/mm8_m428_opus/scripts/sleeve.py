"""Step 1d: puffed chemise sleeves: tubes round the arms, pleated into the shoulder and the band below the elbow, ballooning and
hanging a little in between. Writes work/sleeve.blend (Sleeve.L, Sleeve.R)."""
exec(open(__file__.replace('sleeve.py', 'helpers.py')).read()); exec(open(__file__.replace('sleeve.py', 'trunk.py')).read())
T = json.loads((P / 'scripts/tune.json').read_text())['sleeve']; out = []
def arm(s):
    a, e, w = (J[n + s][0] for n in ('upperarm01', 'lowerarm01', 'wrist')); L1, L2 = np.linalg.norm(e - a), np.linalg.norm(w - e); d1, d2 = (e - a) / L1, (w - e) / L2; k = np.sign(a[0])
    def at(d):                                             # centre and section normal at arc length d (0 = shoulder joint)
        t = float(ss(L1 - .05, L1 + .05, d)); c = a + d1 * min(d, L1) + d2 * max(d - L1, 0); n = d1 * (1 - t) + d2 * t; q = float(ss(.10, -.045, d)); n = n * (1 - q) + np.array([k * .93, 0, .05]) * q; c = c + np.array([-k * .004, 0, .010]) * q; return c, n / np.linalg.norm(n)
    return at, L1, L2, k
for s in ('.L', '.R'):
    at, L1, L2, k = arm(s); END = L1 + T['end']; R, S = 84, 120; d = np.linspace(-.045, END, R); u = np.linspace(0, 2 * math.pi, S, endpoint=False); rows = []; rng = 3 if k > 0 else 8
    for i, x in enumerate(d):
        c, n = at(x); f = np.array([0, -1., 0]); f -= n * (f @ n); f /= np.linalg.norm(f); b = np.cross(n, f); dr = np.outer(np.cos(u), f) + np.outer(np.sin(u), b); r = np.array([(lambda h: h[3] if h[0] else .08)(BV.ray_cast(Vector(c), Vector(q), .2)) for q in dr])
        F_ = np.fft.rfft(np.minimum(r, .074 if x > .02 else .080)); F_[5:] = 0; r = np.fft.irfft(F_, S); q = (x + .045) / (END + .045)
        puff = np.interp(q, *zip(*T['puff'])); bal = float(np.exp(-((q - .80) / .12) ** 2)); ga = float(ss(.60, .95, q)); gs = float(ss(.16, .02, q))      # balloon, gathers at the band, gathers at the shoulder
        ph = T['gathers'] * u + 1.1 * np.sin(2 * u + rng); dp = 1 - .30 * np.sin(3 * u + 1.7 * rng); pl = T['pleat'] * dp * (2 * np.abs(np.cos(ph / 2 + .10 * np.sin(5 * q + u))) ** .75 - 1.25) * np.interp(q, *zip(*T['gather']))      # round ridges, sharp valleys, from band to cuff
        pl = pl + .0016 * np.sin(3 * ph + 4 * q) * max(ga, gs)
        fold = .0035 * bal * np.sin(11 * q * 2 + 2.5 * np.cos(u + rng)) ; rows.append(c + dr * (r + .004 + puff + pl + fold)[:, None] + np.array([0, 0, -T['sag'] * bal]))
    X = np.array(rows)
    X = gaussian_filter1d(X, 1.0, axis=0); nw = T['gathers']; ph = nw * u + 1.1 * np.sin(2 * u + rng); LO_ = sorted({int(np.argmin(np.abs((ph - math.pi * (m + .5) + math.pi * nw) % (2 * math.pi * nw) - math.pi * nw))) for m in range(2 * nw)}); c, n = at(d[0]); X = np.concatenate([[c + (X[0] - c) * .55 - n * .004], X]);      # closed towards the shoulder
    v, f = grid(X); o = fix(obj('Sleeve' + s, v, f, 'chemise')); o['lo'] = LO_; print(o.name, 'columns', len(LO_), X.min((0, 1)).round(3), X.max((0, 1)).round(3))
for o in list(bpy.data.objects):
    if not o.name.startswith('Sleeve'): bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/sleeve.blend'))
