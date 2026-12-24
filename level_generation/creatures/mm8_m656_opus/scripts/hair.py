"""Step 1f: hair out of the helmet to the shoulders (an inner layer that hides the skin, locks over it) and the moustache. Parts Hair, Locks, Moustache. Strands run along every lock in the detailed surface."""
from nb import *
d = np.load(W / 'skin_cage.npz'); EZ, Y0 = float(d['EZ']), float(d['Y0']); SK = load('Skin').tree(); c0 = np.array([0, Y0 + .125, 0]); cover = [SK] + [load(n).tree() for n in ('Collar', 'Tunic')]; HE = load('Helmet').tree()
def rad(a, z, lift):                                       # outermost surface at angle a (0 in front, + to his left) and height z
    x = np.array([math.sin(a), -math.cos(a), 0]); o = c0 + [0, 0, z]; r = []
    for i, t in enumerate(cover):
        h = t.cast(o + x * .20, -x, .20)
        if h is not None: r.append(.20 - h[3])
    return (max(r) if r else .05) + lift
ZR = EZ + .0150; rim = lambda a: ZR - .040 * float(ss(-.75, .55, -math.cos(a))) + .002 * math.cos(a)      # as in armour.py
def fall(a, zs, lift, drop=.55):
    """Hangs from under the rim: never inside a surface, comes back towards the neck only slowly."""
    r, out = None, []
    for i, z in enumerate(zs): q = min(rad(a, z, lift), RMAX); r = q if r is None else max(q, r - drop * abs(zs[i - 1] - z)); out.append(r)
    return np.array(out)
RMAX = .0920
def END(a):                                                # longest behind; it stops where the shoulders come out farther than the hair block is wide
    want = 1.350 + .045 * abs(math.cos(a / 2))
    for z in np.arange(1.45, want, -.003):
        if rad(a, z, .006) > RMAX - .001: return z
    return want
# ---- one full mass from in front of one ear round the back to the other; below the ears it comes forward and frames the jaw
C = Cage(); N = 19; tt = [0, .20, .42, .68, 1.]; EDGE = [82, 81, 76, 67, 66]; rows = np.zeros((5, N, 3)); g = np.random.default_rng(12); TIP = [.050, .024, -.002, .036, .010, -.004, .028, .004, .018, .000, .020, .002, .030, -.004, .016, .038, .000, .034, .046]; FULL = [.0050, .0085, .0125, .0130, .0095]
for k, t in enumerate(tt):
    for c_, a in enumerate(np.radians(np.linspace(EDGE[k], 360 - EDGE[k], N))):
        e_ = min(c_, N - 1 - c_); z0 = rim(a) + .015; ze = END(a) + TIP[c_]; zs = np.linspace(z0, ze, 13); r = np.interp(t * 12, np.arange(13), fall(a, zs, FULL[k] * (.45 if e_ == 0 else 1.) + (.0022 if c_ % 3 == 1 else -.0008) * (0 < e_))); r = min(r, .0790 if k == 0 else RMAX + .004); rows[k, c_] = c0 + np.array([math.sin(a), -math.cos(a), 0]) * r + [0, 0, z0 + (ze - z0) * t]
for _ in range(8):                                         # nowhere between the rows does the collar or the tunic come through
    P_ = rows.copy(); mv = 0
    for k in range(4):
        for c_ in range(N):
            for u in np.linspace(0, 1, 7):
                for w_ in (0, .5):
                    d_ = min(c_ + 1, N - 1); q = (P_[k, c_] * (1 - u) + P_[k + 1, c_] * u) * (1 - w_) + (P_[k, d_] * (1 - u) + P_[k + 1, d_] * u) * w_
                    if q[2] > 1.42: continue
                    a = math.atan2(q[0], -(q[1] - c0[1])); need = rad(a, q[2] - c0[2], .0040 + .0052 * float(ss(1.36, 1.385, q[2])))  - np.linalg.norm((q - c0)[:2]); need = min(need, .02)
                    if need > 2e-4:
                        mv += 1
                        for kk, cc, ww in ((k, c_, (1 - u) * (1 - w_)), (k + 1, c_, u * (1 - w_)), (k, d_, (1 - u) * w_), (k + 1, d_, u * w_)):
                            if ww > .2 and kk: e_ = unit((P_[kk, cc] - c0) * [1, 1, 0]); have = (rows[kk, cc] - P_[kk, cc]) @ e_; rows[kk, cc] += e_ * max(0, need - have)
    if not mv: break
print('hair clearance: places left', mv)
i = C.grid(rows, 'hair', closed=False); hub = lambda q, w_: q - unit((q - c0) * [1, 1, 0]) * w_      # the edges turn in to the skin
END_ = {}
for col, s in ((0, 1), (N - 1, -1)):
    e = []
    for r in range(5): q = rows[r, col]; a = math.atan2(q[0], -(q[1] - c0[1])); t = SK.cast(c0 + [0, 0, q[2] - c0[2]] + np.array([math.sin(a), -math.cos(a), 0]) * .2, -np.array([math.sin(a), -math.cos(a), 0]), .2); rr = np.linalg.norm((q - c0)[:2]); e.append(C.add([hub(q, min(max(rr - (.2 - t[3]) + .002, .004), .040) if t else .010)]))
    C.strip(i[:, col], e, 'hair', closed=False, flip=s < 0); END_[col] = e[-1]
b = C.add(hub(rows[-1], .020) + [0, 0, .008]); C.strip(i[-1], b + np.arange(N), 'hair', closed=False); C.face([(i[-1, 0], b, END_[0])], 'hair'); C.face([(i[-1, N - 1], END_[N - 1], b + N - 1)], 'hair')      # closed below, so nobody looks up under it
def strands(v, n): a = np.arctan2(v[:, 0], -(v[:, 1] - c0[1])); return v + n * (.0014 * noise(a * 22, v[:, 2] * 9, 5, 7, 1, 2.4) + .0008 * noise(a * 80, v[:, 2] * 14, 6, 8, 1, 2.2) + .0004 * np.sin(a * 330 + 6 * np.sin(v[:, 2] * 30)))[:, None]
hp = part('Hair', C, 3, strands, ref=c0 + [0, 0, 1.45]); cover = [Tree(hp.v, hp.f), Tree(hp.lv, hp.lf)] + cover
# ---- a few broad locks half sunk into the mass; their ends stand free of the collar
vh, fh, mh, vl, fl, ml = [], [], [], [], [], []
LOCK = [(98, .0150, -.004, 1), (127, .0205, .014, -1), (154, .0220, .005, 1), (181, .0230, -.006, -1), (208, .0220, .004, -1), (236, .0205, -.008, 1), (266, .0150, -.002, -1)]
for n_, (deg, w, dz, bend_) in enumerate(LOCK):
    a0 = math.radians(deg); ze = END(a0) + dz; z0 = rim(a0) + .013; t = np.array([0, .25, .5, .74, .92]); K = 5; zs = np.linspace(z0, ze, 25); ax = []
    for x in t: a = a0 + math.radians(7) * bend_ * math.sin(x * 4.2); r = np.interp(x, np.linspace(0, 1, 25), fall(a, zs, .0005)); ax.append(c0 + np.array([math.sin(a), -math.cos(a), 0]) * min(r, .0785 if x == 0 else 1) + [0, 0, z0 + (ze - z0) * x])
    ax = np.array(ax); tg = unit(np.gradient(ax, axis=0)); rows = []; wd = w * np.array([.80, 1.0, 1.0, .80, .46]); th_ = np.array([.0030, .0052, .0060, .0052, .0034])
    for j in range(K): rd = unit((ax[j] - c0) * [1, 1, 0]); s_ = unit(np.cross(tg[j], rd)); o2 = np.cross(s_, tg[j]); o2 = o2 * np.sign(o2 @ rd); sag = wd[j] ** 2 / 2 / np.linalg.norm((ax[j] - c0)[:2]); rows.append([ax[j] + s_ * wd[j] * x + o2 * (th_[j] * y - sag * abs(x)) for x, y in ((-1, -.25), (-.15, 1.), (1, -.25), (0, -.75))])
    C = Cage(); i = C.grid(rows, 'hair'); C.cap(i[-1], 'hair', tip=ax[-1] + tg[-1] * .013 + unit((ax[-1] - c0) * [1, 1, 0]) * .001); C.cap(i[0], 'hair', flip=True)
    def comb(v, n, ax=ax, tg=tg, w=w, n_=n_): e = np.linalg.norm(v[:, None] - ax[None], axis=2); j = e.argmin(1); q = v - ax[j]; s_ = unit(np.cross(tg[j], unit((ax[j] - c0) * [1, 1, 0]))); u = (q * s_).sum(1) / w; x = v[:, 2]; amp = ss(-.2, .5, (n * unit((v - c0) * [1, 1, 0])).sum(1)); return v + n * (amp * (.0013 * np.sin(u * 8.5 + 1.6 * np.sin(x * 22 + n_)) + .0009 * noise(u * 9, x * 12, 40 + n_, 7, 1, 2.4) + .0005 * np.sin(u * 47 + 3 * np.sin(x * 25 + 2 * n_)) + .0003 * noise(u * 60, x * 20, 60 + n_, 7, 1, 2)))[:, None]
    p = part('L', C, 4, comb, save=False); vh.append(p.v); fh.append(p.f + sum(len(x) for x in vh[:-1])); mh.append(p.m); f = p.lf.copy(); f[f >= 0] += sum(len(x) for x in vl); vl.append(p.lv); fl.append(f); ml.append(p.lm)
Part('Locks', np.vstack(vh), np.vstack(fh), np.concatenate(mh), np.vstack(vl), np.vstack(fl), np.concatenate(ml)).save()
# ---- moustache: both halves in one mesh, thick under the nose, the ends hang past the corners of the mouth
S_ = 7; UPL = [(0, -.0462), (.0065, -.0424), (.0170, -.0432), (.0265, -.0466), (.0345, -.0522), (.0405, -.0592)]; LOL = [(0, -.0536), (.0065, -.0584), (.0170, -.0600), (.0250, -.0620), (.0325, -.0650), (.0392, -.0668)]; TH = [.0016, .0054, .0056, .0044, .0030, .0016]; skin = lambda x, z: SK.cast([x, -.5, EZ + z], [0, 1, 0])
half = []
for (xu, zu), (xl, zl), th_ in zip(UPL, LOL, TH):
    row = []
    for t, h in ((0, -.10), (.10, .55), (.32, .95), (.58, 1.), (.84, .72), (1.0, .28), (.55, -.35)): x, z = xu + (xl - xu) * t, zu + (zl - zu) * t; s = skin(max(x, 1e-4), z); n = s[1] if s[1][1] < 0 else -s[1]; n = unit(n * [.8, 1, .25] + [0, -.35, 0]); n[0] *= x > 1e-3; row.append(s[0] + n * (th_ * h + .0004))
    half.append(row)
half = np.array(half); half[0, :, 0] = 0; half[:, 5, 1] = np.minimum(half[:, 5, 1], half[:, 4, 1] + .0030); C = Cage(); rows = np.vstack([half[:0:-1] * [-1, 1, 1], half]); i = C.grid(rows, 'hair')
for r, s in ((0, -1), (-1, 1)): tip = np.array([s * .0436, 0, 0]); sk = skin(.0436 * s, -.0652); C.cap(i[r], 'hair', flip=s < 0, tip=sk[0] + [0, -.0012, 0])
def hairs(v, n):
    x = np.abs(v[:, 0]); z = v[:, 2] - EZ; up_ = np.interp(x, [p[0] for p in UPL], [p[1] for p in UPL]); lo_ = np.interp(x, [p[0] for p in LOL], [p[1] for p in LOL]); q = (z - lo_) / np.maximum(up_ - lo_, .002); s = np.sign(v[:, 0]) + 0.; f = q * 26 - x * 420 * (1 - ss(0, .012, x) * .35) * .55
    fr = ss(.1, .5, -n[:, 1]); return v + n * (fr * (.0008 * np.sin(f * 1.15 + 1.2 * np.sin(x * 260 + s)) + .0006 * noise(f * .8, x * 60, 90, 7, 1, 2) + .00035 * np.sin(f * 4.1 + 2 * np.sin(x * 330 + 2 * s)) - .0018 * np.exp(-(x / .0016) ** 2) * ss(.9, .2, q)))[:, None]
part('Moustache', C, 4, hairs)
if '--pic' in sys.argv:
    import shot; n = ['Skin', 'Eye.L', 'Eye.R', 'Helmet', 'Nasal', 'Crest', 'Socket.L', 'Socket.R', 'Horn.L', 'Horn.R', 'Collar', 'Tunic', 'Hair', "Locks", "Moustache", "Rivets", "Studs", "Pauldron.L", "Pauldron.R"]
    for low in (0, 1): shot.save(shot.hcat([shot.small(shot.view(shot.parts(n, low), shot.DIR[d], center=(0, -.03, 1.51), wide=.40, h=1500)) for d in ('front', 'q', 'left', 'back')]), W / f'tmp/hair{low}.png')
