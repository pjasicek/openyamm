"""Step 1e2: his hair as far as the hood shows it: a cap under the hood, ragged locks over the forehead and long strands beside both cheeks. Every lock is a tapered
blade with a ridge; hi and low share the path. Two small gold rings in the ears. Writes work/hair.blend."""
exec(open(__file__.replace('hair.py', 'helpers.py')).read())
EZ = J['eye.L'][0][2]; rng = np.random.default_rng(11)
SK = [o for o in [body]]; sv = np.array([v.co[:] for v in body.data.vertices])
def out(p, off):                                           # the skin point outside p seen from the head's middle, lifted
    c = np.array([0, -.045, min(p[2], EZ + .045)]); d = np.asarray(p, float) - c; d /= np.linalg.norm(d); h = BV.ray_cast(Vector(c + d * .22), Vector(-d)); q = np.array(h[0]) if h[0] else np.asarray(p, float); return q + d * off
def lock(name, path, w, th, seed, twist=0.0, S_hi=36):
    """path: control points; w: half width at the root; th: thickness. The cross-section is a flat lens, open below (nobody sees it), the tip thin."""
    p = np.asarray(path, float); c = spline(p, 40); c = c + np.stack([.0012 * np.sin(np.linspace(0, 7, 40) + seed), 0 * c[:, 0], 0 * c[:, 0]], 1); T, _, _ = frames(c, (0, -1, 0)); hub = np.array([0, -.045, 0]); N = c - hub; N[:, 2] = 0; N -= T * (N * T).sum(1)[:, None]; N /= np.linalg.norm(N, axis=1)[:, None]; B_ = np.cross(T, N)
    for tag, R_, S in (('', 40, S_hi), ('_low', 5, 3)):
        t = np.linspace(0, 1, R_); ww = w * np.interp(t, [0, .25, .6, .85, 1], [.80, 1, .86, .50, .04]); hh = th * np.interp(t, [0, .5, 1], [1, .9, .15]) * (1 if S > 3 else .75); C, NN, BB = (np.stack([np.interp(t, np.linspace(0, 1, 40), A[:, i]) for i in range(3)], -1) for A in (c, N, B_)); a = np.linspace(0, 2 * math.pi, S, endpoint=False) + (0 if S > 3 else math.pi / 2); tw = twist * t
        x, y = np.cos(a), np.sin(a); y = np.where(y > 0, y, y * (.35 if S > 3 else 0)); gro = 1 + (S > 3) * (.10 * np.sin(a * 9 + seed) + .10 * np.sin(a * 5 + 2 * seed)); rows = C[:, None] + (ww[:, None] * x[None] * gro)[..., None] * (BB * np.cos(tw)[:, None] + NN * np.sin(tw)[:, None])[:, None] + (hh[:, None] * y[None] * gro)[..., None] * (NN * np.cos(tw)[:, None] - BB * np.sin(tw)[:, None])[:, None]
        v, f = grid(rows, cap1=True); LAST.clear(); fix(obj(name + tag, v, f, 'hair'))
k_ = 0
# over the forehead: clumps falling from a parting right of the middle, some across each other. (root x, tip x, tip height over the eyes, half width, lift)
for x0, x1, z1, w, lf in ((-.050, -.069, -.012, .0120, .001), (-.034, -.047, .034, .0075, .003), (-.018, -.026, .054, .0045, 0), (.004, .013, .014, .0058, .003), (.013, .024, .043, .0100, 0), (.033, .055, .024, .0085, .003), (.049, .071, -.020, .0125, .001)):
    a, b, d = (out([x0, -.12, EZ + .102], .008 + lf), out([x0 * .6 + x1 * .4, -.145, EZ + .072], .0085 + lf), out([x1, -.15, EZ + z1], .0045 + lf)); m_ = out((np.array(b) * .45 + np.array(d) * .55) + [.10 * (x1 - x0), 0, .004], .0085 + lf); lock(f'Fringe.{k_}', [a, b, m_, d], w, .0038, k_ * 1.7, .3 * np.sign(x1 - x0)); k_ += 1
# beside the cheeks, in front of the ears, out of the hood to the jaw
for s, k in (('L', 1), ('R', -1)):
    for i, (y, z1, dx, w) in enumerate(((-.104, -.050, .006, .0085), (-.088, -.082, .010, .0150), (-.066, -.100, .013, .0125), (-.044, -.078, .012, .0165))):
        z1 += .012 * (k < 0) * (1 if i % 2 else -1) + .022 * (k < 0 and i == 2);      # his right one would touch the mantle with the head turned that way in Attack
        w *= 1 + .15 * k * (-1) ** i; r = [out([k * .06, y + .006, EZ + .080], .008), out([k * .08, y + .002, EZ + .038], .008 + .3 * dx), out([k * .08, y, EZ - .008], dx)]; xm = max(abs(r[1][0]), abs(r[2][0])); r += [np.array([k * (xm - .002), y - .003 * (i > 0), EZ + z1 * .55 - .005]), np.array([k * (xm - .010), y - .010 * (i > 0) - .002, EZ + z1])]; lock(f'Strand.{s}{i}', r, w, .0060, 3 * i + (k > 0), .35 * k)
# the cap: skull skin above and behind the hairline, lifted
me = body.data; line_ = lambda x, y: EZ + .086 - 1.1 * np.clip(y + .115, 0, .14) - .35 * np.maximum(0, np.abs(x) - .02)
F = [tuple(p.vertices) for p in me.polygons if len(p.vertices) == 4 and all(sv[i][2] > line_(sv[i][0], sv[i][1]) and sv[i][2] > EZ - .06 for i in p.vertices)]; use = sorted({i for f in F for i in f}); ix = {i: n for n, i in enumerate(use)}; nn = np.array([me.vertices[i].normal[:] for i in use]); o = obj('Cap', sv[use] + nn * .0042, [[ix[i] for i in f] for f in F], 'hair'); LAST.clear()
o2 = o.copy(); o2.data = o.data.copy(); o2.name = 'Cap_low'; sc.collection.objects.link(o2)
for s, k in (('L', 1), ('R', -1)):                         # ear rings
    e = sv[(np.abs(sv[:, 0]) > .070) & (sv[:, 0] * k > 0) & (np.abs(sv[:, 2] - EZ) < .08) & (sv[:, 1] > -.09)]; b = e[e[:, 2].argmin()]; c = b + [k * .001, -.001, -.004]; a = np.linspace(0, 2 * math.pi, 28, endpoint=False); tube(f'Ring.{s}', c + np.stack([0 * a, np.cos(a) * .0068, np.sin(a) * .0068 - .002], 1), .0012, 'gold', up=(k, 0, 0), S=8, closed=True); a = np.linspace(0, 2 * math.pi, 6, endpoint=False); LAST.clear(); tube(f'Ring.{s}_low', c + np.stack([0 * a, np.cos(a) * .0070, np.sin(a) * .0070 - .002], 1), .0016, 'gold', up=(k, 0, 0), S=3, closed=True); LAST.clear()
bpy.data.objects.remove(body); print('HAIR', sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.name.endswith('_low')), len(F)); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/hair.blend'))
