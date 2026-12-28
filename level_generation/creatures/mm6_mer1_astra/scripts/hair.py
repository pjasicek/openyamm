"""Claude round, head step 4: cap (Cap), hair (Hair, Locks), brows (Brows). Cap 202 mm wide, crown at z 1.746, brim at 1.675, band about 43 mm; hair cut straight at the nape at z 1.604, slanted from the temple over the free ear: measured on the sprite.
Locks and Brows are for the detailed mesh only: single tapered hairs that the bake lays into the texture; the game mesh keeps the shell and the ridge."""
from sections import *
d = np.load(W / 'skin_cage.npz'); EZ, Y0 = float(d['EZ']), float(d['Y0']); sk = load('Skin'); SK = Tree(sk.v, sk.f); dirs = lambda a: np.c_[np.sin(a), -np.cos(a), 0 * a]
# ---- cap: rows (z, metres outside the skull's section at z 1.68), 24 columns, column 0 in front
N = 24; A = np.arange(N) / N * TAU; base = target_r(np.abs(np.angle(np.exp(1j * A))), np.full(N, 1.69)); base = base + .0045 * ss(1.0, 2.2, np.abs(np.angle(np.exp(1j * A)))); tilt = lambda a, z: -.0125 * ss(.45, 1.35, np.abs(np.angle(np.exp(1j * a)))) * ss(1.718, 1.684, z)      # final review 1: the brim 12 mm lower at the temples and behind, the band there deeper, the crown level
ROW = [(1.690, .0040, 1), (1.6795, .0045, 1), (1.6750, .0080, 1), (1.6795, .0118, 1), (1.6980, .0128, 1), (1.7160, .0116, 1), (1.7195, .0088, 1), (1.7265, .0104, 1), (1.7375, .0045, 1), (1.7455, .0, .74)]
C = Cage(); rows = [np.array([0, YC, 0]) + dirs(A) * ((base + o) * k)[:, None] + np.c_[0 * A, 0 * A, z + tilt(A, z)] for z, o, k in ROW]; i = C.grid(np.array(rows), 'cap', mats=['band'] * 6 + ['cap'] * 3); C.cap(i[-1], 'cap', tip=[0, YC, 1.7452]); C.cap(list(i[0])[::-1], 'band', tip=[0, YC, 1.6965])      # closed inside the rim: at the temples one looks past the forehead into the empty cap
def felt(v, n):
    a = np.arctan2(v[:, 0], -(v[:, 1] - YC)); z = v[:, 2] - tilt(a, v[:, 2] + .006); out = n[:, 0] * np.sin(a) - n[:, 1] * np.cos(a); side = ss(.2, .7, out) * ss(1.676, 1.682, z); s = a * .1; b = np.abs(np.angle(np.exp(1j * (a - math.pi)))) * .1
    h = -.0016 * np.exp(-((z - 1.7192) / .0011) ** 2) * side - .0012 * np.exp(-(b / .0010) ** 2) * side * (z < 1.7192) + .0006 * np.exp(-((b - .0035) / .0020) ** 2) * side * (z < 1.7192)      # seam between band and crown, joint of the band behind
    st = lambda zz, w: np.exp(-((z - zz) / .00055) ** 2) * ss(-.2, .5, np.sin(s / .0052 * TAU)) * w; h += (st(1.7160, .0005) + st(1.6815, .0005)) * side      # stitching
    h += .0013 * noise(a * 1.6, z * 40, 3, 6, .7, 1.6) * ss(1.678, 1.69, z) + .0007 * noise(a * 7, z * 90, 4, 7, .7, 2) + .00016 * noise(v[:, 0] * 900, v[:, 1] * 900 + z * 700, 5, 9, .6, 2.4)      # soft dents, pressed felt
    pl = ss(1.722, 1.728, z) * ss(1.7462, 1.738, z); h += -.0008 * np.abs(np.sin(a * 11 + .6 * np.sin(a * 3))) ** 8 * pl      # the crown is eased into the band
    return v + n * h[:, None]
part('Cap', C, 4, felt)
# ---- hair: a shell that thins to nothing at its edge
rt = np.random.default_rng(23); HA = np.radians(np.r_[42, 48, 54, 59.5, 64.5, 69, 73.5, 78, 83, 88.5, 94.5, 101, 108, 115.5, 123, 130.5, 138, 145.5, 153, 160, 167, 174, 180]); HA = np.r_[HA, TAU - HA[-2::-1]]; M = len(HA); aa = np.abs(np.angle(np.exp(1j * HA)))
EDGE = lambda a: np.interp(np.degrees(np.abs(a)), [42, 52, 58, 64, 71, 78, 82, 87, 95, 101, 110, 122, 134, 146, 180], [1.681, 1.671, 1.664, 1.652, 1.641, 1.634, 1.648, 1.659, 1.657, 1.640, 1.617, 1.599, 1.5865, 1.5815, 1.5795])
def on(a, z, off): return np.array([0, YC, 0]) + dirs(a) * (target_r(np.abs(np.angle(np.exp(1j * a))), z) + off)[:, None] + np.c_[0 * a, 0 * a, z]
TUFT = np.where(np.arange(M) % 2, 1., -.45) * rt.uniform(.0022, .0062, M) + .0018 * np.sin(np.arange(M) * 1.7); TUFT *= .28      # final review 1: one even arc, the uneven ends are painted on the skin      # stop A2: the edge runs out in uneven tufts in the game mesh too; it was a cut-off shell
TOP = 1.698; T = [0, .34, .64, .85, .955, 1.0]; TH = [.0065, .0068, .0060, .0036, .0014, -.0006]; rows = []
for t, h in zip(T, TH): e = EDGE(aa) - TUFT * ss(.55, 1., t); z = TOP + (e - TOP) * t; thin_ = .35 + .65 * ss(np.radians(40), np.radians(100), aa); rows.append(on(HA, z, (h if h > 0 else h) * (thin_ if h > 0 else 1)))
C = Cage(); i = C.grid(np.array(rows), 'hair', closed=False)
def comb(v, n):                                            # strands fall from the crown and swing back round the ear
    a = np.arctan2(v[:, 0], -(v[:, 1] - YC)); z = v[:, 2]; ab = np.abs(a); e = EDGE(ab); k = ss(-.0005, .010, z - e); s = a * 95 - np.sign(a) * (1.70 - z) * 900 * ss(1.9, .8, ab) * .30; w = 1.1 * noise(a * 5, z * 28, 31, 6, .6, 1.4)
    h = .00055 * noise(s * .30, z * 22, 20, 7, .7, 1.8) + .00045 * noise(s * .85, z * 30, 21, 8, .8, 2) + .0004 * np.sin(s * 1.9 + 2 * w) + .00022 * np.sin(s * 4.3 + 3 * w + noise(s * .2, z * 40, 22, 5)); return v + n * (h * (.25 + .75 * k))[:, None]
part('Hair', C, 5, comb, orient=False); h_ = load('Hair'); c = h_.v[h_.f[:, :3]].mean(1) - [0, YC, 0]; fn = np.cross(h_.v[h_.f[:, 1]] - h_.v[h_.f[:, 0]], h_.v[h_.f[:, 2]] - h_.v[h_.f[:, 0]])
if ((c * [1, 1, 0]) * fn).sum() < 0: h_.f = flip(h_.f); h_.lf = flip(h_.lf); h_.save()
# ---- single hairs: tapered three sided blades along a path
def blades(paths, r):
    V, F = [], []
    for P_, r_ in zip(paths, r):
        P_ = np.asarray(P_); n = len(P_); t = unit(np.gradient(P_, axis=0)); u = unit(np.cross(t, [.3, .5, .81])); w = np.cross(t, u); rr = r_ * np.sin(np.linspace(.35, 1, n) * math.pi) ** .6; rr[-1] = r_ * .05; b = len(V) * 0 + sum(len(x) for x in V); V.append(np.concatenate([P_ + (u * math.cos(q) + w * math.sin(q)) * rr[:, None] for q in (0, TAU / 3, 2 * TAU / 3)]))
        F += [(b + k * n + i, b + ((k + 1) % 3) * n + i, b + ((k + 1) % 3) * n + i + 1, b + k * n + i + 1) for k in range(3) for i in range(n - 1)]
    return np.vstack(V), F
rng = np.random.default_rng(7); paths, rad = [], []
for _ in range(2600):                                      # the edge is made of hairs of different length, not of a line
    a = rng.uniform(-math.pi, math.pi)
    if abs(a) < np.radians(47): continue
    e = float(EDGE(a)); L = rng.uniform(.010, .019); over = rng.gamma(2., .0013); z1 = e - over; z0 = z1 + L; sw = -np.sign(a) * -1 * rng.uniform(.02, .10) * (abs(a) < 2.2) + rng.normal(0, .03); t = np.linspace(0, 1, 6); z = z0 + (z1 - z0) * t; an = a + sw * t ** 1.3; off = .0052 * (.35 + .65 * ss(np.radians(40), np.radians(100), abs(a))) * (1 - t) + .0006 * t + rng.uniform(0, .0010); q = on(an, z, off); q[z > 1.672] = q[z > 1.672]; paths.append(q); rad.append(rng.uniform(.00022, .00042))
for _ in range(5200):                                      # and hairs all over the shell, or the edge stands out as a dark fringe under a bare helmet
    a = rng.uniform(-math.pi, math.pi)
    if abs(a) < np.radians(50): continue
    e = float(EDGE(a)); L = rng.uniform(.012, .022); z1 = rng.uniform(e + .001, 1.682); z0 = min(z1 + L, 1.694); sw = np.sign(a) * rng.uniform(.0, .08) * (abs(a) < 2.2) + rng.normal(0, .025); t = np.linspace(0, 1, 6); z = z0 + (z1 - z0) * t; an = a + sw * t ** 1.3; top_ = .0066 * (.35 + .65 * ss(np.radians(40), np.radians(100), abs(a))); q = on(an, z, top_ * ss(-.002, .020, z - e) + .0012 + rng.uniform(-.0012, .0008) - .0014 * (t < .1)); paths.append(q); rad.append(rng.uniform(.00022, .00040))
v, f = blades(paths, rad); Part('Locks', v, f, np.full(len(f), 'hair')).save()
# ---- brows: light, soft, on the ridge that head.py raises; hairs rise at the inner end and lie down towards the temple
BR = spline(np.c_[d['brow'], np.zeros(len(d['brow']))], 60)[:, :2]; paths, rad = [], []
for s in (1, -1):
    for _ in range(210):
        t = rng.beta(1.25, 1.5); p = BR[int(t * 59)]; w = np.interp(t, [0, .15, .5, 1], [.0024, .0034, .0030, .0008]); x0 = p[0] + rng.normal(0, .0008); z0 = p[1] + rng.uniform(-w, w * .8); g = np.radians(np.interp(t, [0, .12, .35, .7, 1], [78, 52, 22, 2, -28]) + rng.normal(0, 9)); L = rng.uniform(.0050, .0085) * (1 - .3 * t); u = np.linspace(0, 1, 6); x = x0 + np.cos(g - .35 * u) * L * u; z = z0 + np.sin(g - .55 * u) * L * u; o = np.c_[s * x, np.full(6, -.30), EZ + z]; tt, i_, _ = SK.rays(o, np.tile([0, 1., 0], (6, 1)), .4); q = o + np.array([0, 1, 0]) * tt[:, None]; q[:, 1] -= .0002 + .0012 * np.sin(u * 2.4); paths.append(q); rad.append(rng.uniform(.00012, .00024))
v, f = blades(paths, rad); Part('Brows', v, f, np.full(len(f), 'brow')).save(); print('HAIR low', {n: len(tris(load(n).lf)[0]) for n in ('Cap', 'Hair')}, 'hairs', len(paths))
if '--pic' in sys.argv:
    import shot; shot.COL |= {'cap': (.16, .16, .15), 'band': (.20, .20, .19), 'hair': (.16, .085, .045), 'brow': (.15, .085, .05)}; n = ['Skin', 'Eye.L', 'Eye.R', 'Cap', 'Hair', 'Locks', 'Brows']
    for low in (0, 1): shot.save(shot.hcat([shot.small(shot.view(shot.parts([x for x in n if not (low and x in ('Locks', 'Brows'))], low), shot.DIR[k], center=(0, -.035, EZ - .055), wide=.33, h=1500)) for k in ('front', 'q', 'left', 'back')]), W / f'tmp/hair{low}.png')
