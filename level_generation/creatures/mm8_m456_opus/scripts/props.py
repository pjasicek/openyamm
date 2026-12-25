"""Step 1g: the sword as its own model (attachment): y up the blade, x across the guard, origin in the middle of the grip, the same axes as the installed one. Very long dark blade, both edges of its lower part cut into teeth like a saw,
dark guard whose ends fork, a gold ring as pommel. The blade's root sits inside the guard's middle block, so no gap can show there; its teeth start clear of the bent tips. Writes work/props/parts/Sword.npz."""
import nb
from nb import *
nb.W = W / 'props'; nb.W.mkdir(exist_ok=True)
GUARD, TIP, POM = .0640, 1.1200, -.0920; C = Cage(); rng = np.random.default_rng(5)
# ---- blade: a diamond; teeth point to the hand
sec = lambda y, w, w2, t: [[-w, y, 0], [0, y, t], [w2, y, 0], [0, y, -t]]; Y0_, Y1_, NT = GUARD + .034, GUARD + .560, 13; wd = lambda y: float(np.interp(y, [GUARD, GUARD + .60, TIP - .16, TIP], [.0262, .0250, .0200, 0])); th = lambda y: float(np.interp(y, [GUARD, TIP - .16, TIP], [.0062, .0042, .0010]))
rows = [sec(GUARD - .004, .0225, .0225, .0062), sec(GUARD + .024, .0225, .0225, .0062)]; ys = np.linspace(Y0_, Y1_, NT + 1)
for a, b in zip(ys, ys[1:]): h = b - a; j = rng.uniform(.0062, .0088, 2); rows += [sec(a + h * .06, wd(a) + j[0], wd(a) + j[1], th(a)), sec(a + h * .94, wd(b) - .0015, wd(b) - .0015, th(b))]
rows += [sec(Y1_ + .03, wd(Y1_ + .03), wd(Y1_ + .03), th(Y1_ + .03)), sec(TIP - .20, wd(TIP - .20), wd(TIP - .20), th(TIP - .2)), sec(TIP - .09, .0135, .0135, th(TIP - .09))]; i = C.grid(rows, 'sblade'); C.cap(i[-1], 'sblade', tip=[0, TIP, 0]); [C.crease(i[:, c], 1., False) for c in (0, 2)]; [C.crease(i[:, c], .9, False) for c in (1, 3)]; [C.crease(r, 1.) for r in i]
nb1 = len(C.f)
# ---- guard: middle block, two arms, each end forks into two bent points
box = lambda x, y, h, t: [[x, y - h, -t], [x, y - h, t], [x, y + h, t], [x, y + h, -t]]
r = [box(x, GUARD + y, h, t) for x, y, h, t in ((-.0600, .0010, .0078, .0072), (-.0460, .0, .0062, .0070), (-.0290, .0, .0072, .0088), (-.0230, .0, .0128, .0125), (.0230, .0, .0128, .0125), (.0290, .0, .0072, .0088), (.0460, .0, .0062, .0070), (.0600, .0010, .0078, .0072))]; i = C.grid(r, 'dark', flip=True); C.face([tuple(i[0])], 'dark'); C.face([tuple(i[-1][::-1])], 'dark'); [C.crease(i[k], .7) for k in (0, 2, 3, 4, 5, 7)]; [C.crease(i[:, c], .6, False) for c in range(4)]; nb2 = [len(C.f)]
for k in (1, -1):
    for s, pts, w in ((1, [(.056, .000), (.074, .010), (.0850, .024), (.0835, .0400)], (.0066, .0062, .0044)), (-1, [(.056, .000), (.070, -.007), (.0785, -.0165), (.0775, -.0280)], (.0062, .0056, .0038))):
        q = np.array([[k * x, GUARD + y, 0] for x, y in pts]); rr = []
        for j in range(3): t = unit(q[j + 1] - q[max(j - 1, 0)]); u = np.array([-t[1], t[0], 0]); rr.append([q[j] + u * w[j], q[j] + [0, 0, w[j]], q[j] - u * w[j], q[j] - [0, 0, w[j]]])
        i = C.grid(rr, 'dark'); C.cap(i[-1], 'dark', tip=q[-1]); C.cap(i[0], 'dark', flip=True) if False else None; nb2.append(len(C.f))
# ---- grip with a wound cord, collar rings, the gold ring
n = 8; a = np.arange(n) / n * TAU; ring = lambda y, r, q=.88: np.c_[np.cos(a) * r, np.full(n, y), np.sin(a) * r * q]; i = C.grid([ring(GUARD - .008, .0140), ring(GUARD - .0165, .0140), ring(GUARD - .0170, .0122), ring(.004, .0134), ring(-.055, .0118), ring(-.0555, .0136), ring(-.0640, .0130), ring(-.0700, .0085)], 'grip', mats=['gold', 'gold', 'grip', 'grip', 'gold', 'gold', 'gold']); C.cap(i[-1], 'gold'); [C.crease(i[k], .7) for k in (1, 2, 4, 5)]; nb2.append(len(C.f))
m = 12; b = np.arange(m) / m * TAU; R_, r_ = .0205, .0052; i = C.grid([np.c_[np.cos(b) * (R_ + r_ * math.cos(x)), POM + np.sin(b) * (R_ + r_ * math.cos(x)), np.full(m, r_ * 1.15 * math.sin(x))] for x in np.arange(5) / 5 * TAU], 'gold'); C.strip(i[-1], i[0], 'gold'); nb2.append(len(C.f)); V_ = np.array(C.v)
for s_, e_ in zip([0, nb1] + nb2[:-1], [nb1] + nb2):
    if s_ == e_: continue
    if volume(V_, C.f[s_:e_], None if s_ < nb1 or e_ == nb2[-1] else V_[np.unique([x for q in C.f[s_:e_] for x in q])].mean(0)) < 0: C.f[s_:e_] = [q[::-1] for q in C.f[s_:e_]]
def det(v, n):
    y = v[:, 1]; g = np.arctan2(v[:, 2], v[:, 0]); h = np.zeros(len(v)); gr = (y < GUARD - .018) & (y > -.054); h += gr * (.0011 * np.abs(np.sin((y * 420 + g) * .5)) - .0004); bl = y > GUARD + .016; h += bl * (.00030 * noise(v[:, 0] * 200, y * 90, 201, 8) + .00016 * noise(v[:, 0] * 420, y * 260, 203, 8)) + .0004 * noise(v[:, 0] * 160, y * 160 + v[:, 2] * 150, 202, 7) * (np.abs(y - GUARD) < .012); return v + n * h[:, None]
p = part('Sword', C, 3, det, orient=False)
for lab, (V, F) in (('high', (p.v, p.f)), ('game', (p.lv, p.lf))): print(lab, 'volume cm3', round(volume(V, F) * 1e6, 1), V.min(0).round(3), V.max(0).round(3))
if '--pic' in sys.argv:
    import shot; o = []
    for V, F, M in ((p.v, p.f, p.m), (p.lv, p.lf, p.lm)):
        T = np.c_[V[:, 0], -V[:, 2], V[:, 1]]
        for d in ((0, -1, 0), (.75, -.6, .25)): o.append(shot.small(shot.view([(T, F, M)], d, h=1800)))
        o.append(shot.small(shot.view([(T, F, M)], (.3, -1, .2), center=(0, 0, .06), wide=.36, h=1800)))
    shot.save(shot.hcat(o), P / 'work/tmp/props.png')
