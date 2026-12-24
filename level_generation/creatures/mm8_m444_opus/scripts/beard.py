"""Step 1d: beard and moustache. A closed mass over jaw and chin that runs from ear to ear, seven broad overlapping locks that
wave together and part only near their points, clear of the chest, a moustache of three flat strands per side. Every piece is one surface function sampled finely ('X') and coarsely ('X_low').
Writes work/beard.blend and work/beard.npz (centre lines for the rig)."""
exec(open(__file__.replace('beard.py', 'helpers.py')).read())
from math import pi, sin, cos
EZ, un = J['eye.L'][0][2], lambda v: np.asarray(v, float) / np.linalg.norm(v); R_ = lambda n: np.linspace(0, 1, n); A_ = lambda n, o=0: np.linspace(0, 1, n, endpoint=False) + o / n
z_ = np.load(P / 'work/skin_cage.npz'); FB = BVHTree.FromPolygons(z_['X'].tolist(), [tuple(int(i) for i in f if i >= 0) for f in z_['F']])      # the sculpted face
d_ = np.load(P / 'work/folds.npz'); V_ = d_['jumper_v'].tolist(); F_ = [tuple(int(i) for i in f if i >= 0) for f in d_['jumper_f']]
with bpy.data.libraries.load(str(P / 'work/parts.blend')) as (a, b): b.objects = [n for n in a.objects if n in ('Shirt', 'Collar', 'Bandolier', 'NeckBand')]
for o in b.objects: F_ += [tuple(i + len(V_) for i in p.vertices) for p in o.data.polygons]; V_ += [v.co[:] for v in o.data.vertices]
CH = BVHTree.FromPolygons(V_, F_); C0 = np.array([0, -.040])
def chest(x, z): h = CH.ray_cast(Vector((x, -.6, z)), Vector((0, 1, 0))); return h[0].y if h[0] else 0.0
def hit(th, z): d = Vector((sin(th), -cos(th), 0)); c = Vector((C0[0], C0[1], z)); h = FB.ray_cast(c + d * .3, -d, .3); return .3 - h[3] if h[0] else .055
def part(name, surf, hi, lo, close_u=True, cap0=False, cap1=False):
    for tag, (p, q) in (('', hi), ('_low', lo)):
        v, f = grid(np.asarray(surf(np.asarray(p, float), np.asarray(q, float), not tag)), close_u, False, cap0, cap1); LAST.clear(); fix(obj(name + tag, v, f, 'beard'))
def strands(q, p, k, seed, tw=1.0):                        # rounded strands of hair with narrow gaps, waving together
    g = np.random.default_rng(seed); a, b, c = g.uniform(0, 6.28, 3); return np.abs(np.sin(pi * (k * q + tw * .30 * np.sin(5.0 * p + a) + .10 * np.sin(13 * p + b + 9 * q) + .06 * np.sin(31 * q + c)))) ** .7 - .62
# ------------------------------------------------------------ the mass
UK = [0, .12, .25, .38, .52, .68, .84, 1]; ZT = np.array([-.1010, -.0985, -.0930, -.0800, -.0660, -.0580, -.0480, -.0360]); ZB = np.array([-.2360, -.2330, -.2240, -.2090, -.1900, -.1680, -.1360, -.0950]); UC = np.linspace(-1, 1, 17); JAG = np.array([0, 2.2, -2.6, 3.0, -1.8, 2.4, -2.2, 1.2, -1.0, 1.6, -2.4, 2.0, -2.8, 2.6, -1.6, 2.8, 0]) * .001; RID = np.where(np.arange(17) % 2, 1., -1.) * [.4, .8, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, .8, .4]; THM = np.radians(79)      # columns of the game mesh: uneven edge on the cheek, crests and hollows
NV, NU = 60, 161; ug = np.linspace(-1, 1, NU); vg = np.linspace(0, 1, NV); RAD = np.empty((NV, NU)); ZZ = np.empty((NV, NU))
for j, u in enumerate(ug):
    th = u * THM; zt, zb = EZ + np.interp(abs(u), UK, ZT) + np.interp(u, UC, JAG), EZ + np.interp(abs(u), UK, ZB); zz = zt + (zb - zt) * vg; r = np.array([hit(th, z) for z in zz]); rs = r.copy(); r = np.maximum.accumulate(r); kb = float(ss(.55, .95, abs(u))); r = r * (1 - kb) + rs * kb; d = zt - zz; off = -.0022 + .0130 * (1 - np.exp(-(d / .030) ** 1.3)) + .0035 * ss(.03, .10, d); off *= 1 - .72 * abs(u) ** 4; off -= .0035 * ss(.86, 1, abs(u)); r = r + off - .10 * np.maximum(0, d - .085) * (abs(u) < 2); RAD[:, j] = r; ZZ[:, j] = zz
for _ in range(6): RAD[:, 1:-1] = (RAD[:, :-2] + 2 * RAD[:, 1:-1] + RAD[:, 2:]) / 4; RAD[1:-1] = (RAD[:-2] + 2 * RAD[1:-1] + RAD[2:]) / 4
def bil(A, p, u):
    i, j = np.clip(p * (NV - 1), 0, NV - 1.001), np.clip((u + 1) / 2 * (NU - 1), 0, NU - 1.001); a, b = i.astype(int), j.astype(int); s, t = (i - a)[:, None], (j - b)[None]; return (A[np.ix_(a, b)] * (1 - t) + A[np.ix_(a, b + 1)] * t) * (1 - s) + (A[np.ix_(a + 1, b)] * (1 - t) + A[np.ix_(a + 1, b + 1)] * t) * s
def mass(p, q, hi):
    """q: 0..0.62 the outside from his right ear to his left, then back along the inside."""
    out = q <= .6201; u = np.where(out, q / .62 * 2 - 1, 1 - (q - .66) / .30 * 2); u = np.clip(u, -1, 1); r = bil(RAD, p, u); z = bil(ZZ, p, u); th = u * THM
    r = r + out[None] * .0030 * ss(.10, .45, p)[:, None] * np.interp(u, UC, RID)[None] * np.cos(2.2 * p + .4)[:, None] ** 2
    if hi: k = out[None] * ss(-.02, .34, p)[:, None] * (1 - .8 * np.abs(u)[None] ** 8); r = r + k * (.0052 * strands(u[None] * 4.6, p[:, None] * 1.3, 1, 1, 2.2) + .0024 * strands(u[None] * 11, p[:, None] * 1.4, 1, 2, 2.6) + .0010 * strands(u[None] * 27, p[:, None] * 1.4, 1, 3, 3.0))
    ins = np.interp(p, [0, .25, .7, 1], [.004, .014, .030, .034])[:, None]; r = np.where(out[None], r, np.maximum(r - ins * (1 - .55 * np.abs(u)[None] ** 4), .030)); z = np.where(out[None], z, z + .006 * p[:, None]); return np.stack([C0[0] + np.sin(th)[None] * r, C0[1] - np.cos(th)[None] * r, z], -1)
qh = np.r_[np.linspace(0, .62, 400), np.linspace(.66, .96, 60)]; ql = np.r_[(UC + 1) / 2 * .62, .66 + .30 * (1 - np.array([.80, .40, 0, -.40, -.80])) / 2]
part('Beard', mass, (R_(150), qh), ([0, .14, .34, .56, .78, 1], ql), cap1=True)
MB = BVHTree.FromPolygons([v.co[:] for v in bpy.data.objects['Beard'].data.vertices], [tuple(p.vertices) for p in bpy.data.objects['Beard'].data.polygons])
def mfront(x, z): h = MB.ray_cast(Vector((x, -.6, z)), Vector((0, 1, 0))); return h[0].y if h[0] else None
# ------------------------------------------------------------ the locks: x at the root, z at the root, tip (x, z), half width, how far in front, phase, waves
LK = [('A', .000, -.119, .008, 1.302, .0235, .0085, .0, 2.3), ('B', -.025, -.113, -.030, 1.336, .0225, .0060, .45, 2.1), ('C', .026, -.113, .039, 1.347, .0225, .0055, -.40, 2.1), ('D', -.048, -.100, -.060, 1.388, .0195, .0025, .95, 1.8), ('E', .050, -.100, .064, 1.398, .0195, .0025, -.85, 1.8), ('F', -.013, -.160, -.014, 1.366, .0190, -.0070, 2.6, 1.7), ('G', .014, -.160, .022, 1.380, .0190, -.0070, 2.1, 1.6)]; CL = {}
for n, xr, zr, xt, zt, hw, fwd, ph, wv in LK:
    P_ = R_(40); z = EZ + zr + (zt - EZ - zr) * P_; x = xr + (xt - xr) * P_ ** .9; am = np.interp(P_, [0, .12, .45, .85, 1], [0, .0040, .0078, .0082, .0050]); x = x + am * np.sin(2 * pi * wv * P_ + ph); th_ = hw * .42; y = np.empty(40); last = None
    for i in range(40):                                    # on the mass, then hanging on from where the mass ends, always clear of the chest
        m_ = mfront(x[i], z[i]); c_ = chest(x[i], z[i]); lim = c_ - np.interp(P_[i], [0, .4, 1], [.010, .022, .030]) - th_ * (1 - P_[i] * .7); last = m_ if m_ is not None and P_[i] < .62 and (last is None or abs(m_ - last) < .02) else (last if last is not None else -.14) + .0004; y[i] = min(lim, last + .012 * (1 - min(1, P_[i] / .30)) ** 1.2 - fwd * float(ss(0, .40, P_[i])) + .010 * P_[i])
    k_ = np.ones(7) / 7; [y.__setitem__(slice(None), np.convolve(np.pad(y, 3, 'edge'), k_, 'valid')) for _ in range(3)]; y += .6 * am * np.sin(2 * pi * wv * P_ + ph + 1.9); c = np.c_[x, y, z]; CL[n] = c
    t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; side = np.array([1, .55 * np.sign(xr) * (abs(xr) > .03), 0.]); side = side - t * (t @ side)[:, None]; side /= np.linalg.norm(side, axis=1)[:, None]; fr = np.cross(side, t); fr *= np.sign(-fr[:, 1:2])
    def lock(p, q, hi, c=c, side=side, fr=fr, hw=hw, n=n):
        I = lambda A: np.stack([np.interp(p, P_, A[:, k]) for k in range(3)], -1)[:, None]; a = 2 * pi * q[None]; w = np.interp(p, [0, .10, .30, .55, .80, .93, 1], np.array([.52, .84, 1, .94, .62, .30, .015]) * hw)[:, None]; ca, sa = np.cos(a), np.sin(a); e = 0
        if hi: s_ = ord(n); e = (.17 * strands(q[None] * 3, p[:, None] * 1.3, 1, s_, 1.2) + .11 * strands(q[None] * 7, p[:, None] * 1.6, 1, s_ + 9, 1.3) + .05 * strands(q[None] * 17, p[:, None], 1, s_ + 20, 1)) * ss(1.02, .85, p)[:, None]
        return I(c) + (np.sign(ca) * np.abs(ca) ** .85 * w * (1 + .5 * e))[..., None] * I(side) + (sa * w * .46 * np.interp(p, [0, .28], [.25, 1])[:, None] * (1 + e) * np.where(sa > 0, 1, .55))[..., None] * I(fr)
    part(f'Lock.{n}', lock, (R_(150), A_(84)), (np.array([0, .13, .26, .38, .50, .62, .74, .88, 1]) if n in 'ABC' else np.array([0, .16, .31, .46, .61, .76, .89, 1]), [0, .17, .33, .5, .75]), cap1=True, cap0=True)
# ------------------------------------------------------------ moustache: from under the nose over the corner of the mouth into the beard
def under_(x, z): h = [t.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0))) for t in (FB, MB)]; h = [q[0].y for q in h if q[0]]; return min(h) if h else -.14
MS = {'a': [(-.0005, -.0590), (.0180, -.0618), (.0330, -.0715), (.0455, -.0905), (.0515, -.1130), (.0560, -.1360)], 'b': [(-.0010, -.0625), (.0150, -.0662), (.0275, -.0768), (.0365, -.0955), (.0400, -.1190), (.0445, -.1470)], 'c': [(-.0010, -.0660), (.0110, -.0700), (.0205, -.0785), (.0265, -.0925), (.0275, -.1090), (.0305, -.1260)]}
for s, k in (('.L', 1), ('.R', -1)):
    for m, pts in MS.items():
        c2 = spline(np.c_[np.array(pts) + (np.outer(R_(6) ** 2, (.003, -.007 if m != 'b' else .006)) if k < 0 else 0), np.zeros(6)], 60)[:, :2]; q_ = R_(60); c2[:, 0] += .0022 * np.sin(2 * pi * 1.4 * q_ + (0, 1.2, 2.4)['abc'.index(m)] + .5 * k) * ss(.3, .6, q_); y0 = np.array([np.mean([under_(k * (x + a_), EZ + z + b_) for a_, b_ in ((0, 0), (.004, 0), (-.003, 0), (0, .004), (0, -.004))]) for x, z in c2])
        for _ in range(12): y0[1:-1] = (y0[:-2] + 2 * y0[1:-1] + y0[2:]) / 4
        ny = np.c_[k * np.interp(c2[:, 0], [0, .02, .045], [.05, .45, .95]), -np.ones(60), .15 * np.ones(60)]; ny /= np.linalg.norm(ny, axis=1)[:, None]; c = np.c_[c2[:, 0] * k, y0, EZ + c2[:, 1]] + ny * (.0012 + (0, .0016, .0004)['abc'.index(m)] + .0020 * np.sin(pi * q_)[:, None]); t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; nn = ny - t * (ny * t).sum(1)[:, None]; nn /= np.linalg.norm(nn, axis=1)[:, None]; bb = np.cross(t, nn); CL['M' + m + s] = c
        def mou(p, q, hi, c=c, nn=nn, bb=bb, sd=ord(m) + ord(s[1]), wd=(.0078, .0082, .0070)['abc'.index(m)]):
            I = lambda A: np.stack([np.interp(p, R_(60), A[:, i]) for i in range(3)], -1)[:, None]; a = 2 * pi * q[None]; w = wd * np.interp(p, [0, .10, .30, .55, .78, .92, 1], [.62, .90, 1, .96, .74, .42, .05])[:, None]; h = np.interp(p, [0, .12, .35, .6, .85, 1], [.0040, .0052, .0054, .0048, .0034, .0008])[:, None]; e = 0
            if hi: e = (.30 * strands(q[None] * 4, p[:, None] * .8, 1, 41 + sd, 1) + .18 * strands(q[None] * 11, p[:, None] * .8, 1, 43 + sd, 1)) * ss(1.02, .85, p)[:, None]
            return I(c) + (np.cos(a) * w * (1 + .3 * e))[..., None] * I(bb) + (np.sin(a) * h * (1 + e) * np.where(np.sin(a) > 0, 1, .6))[..., None] * I(nn)
        part('Moustache.' + m + s, mou, (R_(110), A_(64)), ([0, .20, .42, .64, .84, 1], A_(4)), cap0=True, cap1=True)
np.savez(P / 'work/beard.npz', **{k.replace('.', '_'): v for k, v in CL.items()})
print('BEARD', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.name.endswith('_low')}); print('locks: gap to the chest at the tip, mm', {k: round(1000 * (chest(*c[-1][[0, 2]]) - c[-1][1])) for k, c in CL.items() if len(k) == 1})
bpy.data.objects.remove(body); bpy.ops.wm.save_as_mainfile(filepath=str(P / 'work/beard.blend'))
