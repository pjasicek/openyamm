"""Step 1h: sword and scabbard as own models (attachments). Sword: y up the blade, x across the guard, origin in the middle of the grip. Scabbard: y up, mouth at 0, x across. Same axes as the installed ones. Writes work/props/parts/{Sword,Scabbard}.npz."""
import nb
from nb import *
nb.W = W / 'props'; nb.W.mkdir(exist_ok=True)
GUARD, TIP, POM = .0530, .7900, -.0750                      # guard's middle, tip, pommel's middle
def sword():
    C = Cage()                                              # blade: diamond with a hollow along the middle
    def sec(y, w, t, f): return [[-w, y, 0], [-w * .48, y, t], [0, y, t * f], [w * .48, y, t], [w, y, 0], [w * .48, y, -t], [0, y, -t * f], [-w * .48, y, -t]]
    rows = [sec(y, w, t, f) for y, w, t, f in ((GUARD + .004, .0235, .0042, .62), (GUARD + .30, .0215, .0038, .60), (GUARD + .52, .0195, .0034, .62), (GUARD + .575, .0185, .0032, 1.25), (GUARD + .665, .0145, .0026, 1.3))]; i = C.grid(rows, 'blade'); C.cap(i[-1], 'blade', tip=[0, TIP, 0]); [C.crease(i[:, c], .95, False) for c in (0, 1, 3, 4, 5, 7)]
    # guard: a bar that swells to the ends
    r = [[[x, GUARD + dy * h, dz * t] for dy, dz in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for x, h, t in ((-.0665, .0085, .0085), (-.058, .0088, .0088), (-.054, .0066, .0072), (0, .0088, .0105), (.054, .0066, .0072), (.058, .0088, .0088), (.0665, .0085, .0085))]; i = C.grid(r, 'guard', flip=True); C.face([tuple(i[0])], 'guard'); C.face([tuple(i[-1][::-1])], 'guard'); [C.crease(i[k], .85) for k in (0, 1, 2, 4, 5, 6)]; [C.crease(i[:, c], .7, False) for c in range(4)]
    n = 8; a = np.arange(n) / n * TAU; ring = lambda y, r, q=.86: np.c_[np.cos(a) * r, np.full(n, y), np.sin(a) * r * q]
    i = C.grid([ring(GUARD - .007, .0128), ring(GUARD - .014, .0128), ring(GUARD - .0145, .0114), ring(-.005, .0132), ring(-.050, .0110), ring(-.0505, .0128), ring(-.057, .0126)], 'grip', mats=['guard', 'guard', 'grip', 'grip', 'guard', 'guard']); [C.crease(i[k], .7) for k in (1, 2, 4, 5)]
    m = 10; b = np.arange(m) / m * TAU; disc = lambda z, r: np.c_[np.cos(b) * r, POM + np.sin(b) * r, np.full(m, z)]      # pommel: a thick coin with a boss
    i = C.grid([disc(-.0105, .0085), disc(-.0085, .0195), disc(-.0045, .0225), disc(.0045, .0225), disc(.0085, .0195), disc(.0105, .0085)], 'guard'); C.cap(i[0], 'guard', tip=[0, POM, -.0135], flip=True); C.cap(i[-1], 'guard', tip=[0, POM, .0135]); [C.crease(i[k], .6) for k in (0, 1, 4, 5)]
    def det(v, n):
        y = v[:, 1]; g = np.arctan2(v[:, 2], v[:, 0]); h = np.zeros(len(v)); gr = (y < GUARD - .016) & (y > -.049); h += gr * (.0009 * np.abs(np.sin((y * 420 + g) * .5)) - .0004); h += .00025 * noise(v[:, 0] * 200, y * 90, 201, 8) * (y > GUARD + .01) + .0004 * noise(v[:, 0] * 160, y * 160 + v[:, 2] * 150, 202, 7) * (np.abs(y - GUARD) < .010); return v + n * h[:, None]
    return part('Sword', C, 3, det, orient=False)
def scabbard():
    C = Cage(); n = 8; a = np.arange(n) / n * TAU; sec = lambda y, w, t: np.c_[np.cos(a) * w, np.full(n, y), np.sin(a) * t * np.where(np.abs(np.sin(a)) > .9, 1, 1.12)]
    P_ = [(-.030, .0215, .0060, 'dark'), (0, .0225, .0065, 'guard'), (.0005, .0275, .0110, 'guard'), (-.0365, .0275, .0110, 'guard'), (-.0370, .0258, .0095, 'scab'), (-.250, .0250, .0092, 'scab'), (-.480, .0228, .0085, 'scab'), (-.6295, .0190, .0076, 'guard'), (-.6300, .0205, .0092, 'guard'), (-.6900, .0085, .0060, 'guard')]
    i = C.grid([sec(y, w, t) for y, w, t, _ in P_], 'scab', mats=[p[3] for p in P_[:-1]]); C.cap(i[0], 'dark', tip=[0, -.030, 0], flip=True); C.cap(i[-1], 'guard', tip=[0, -.7010, 0]); [C.crease(i[k], .8) for k in (1, 2, 3, 4, 7, 8)]
    for y0 in (-.060, -.118):                              # two bands where the strap holds it
        i = C.grid([sec(y0 + .0085, .0262, .0100), sec(y0 + .0075, .0290, .0126), sec(y0 - .0075, .0290, .0126), sec(y0 - .0085, .0262, .0100)], 'strap'); C.crease(i[1], .7); C.crease(i[2], .7)
    def det(v, n): y = v[:, 1]; s = ((y < -.04) & (y > -.625)); e = np.abs(np.abs(v[:, 0]) - .0165 * np.interp(y, [-.63, -.25, 0], [.75, .97, 1])); return v + n * (s * (.0004 * noise(v[:, 0] * 160, y * 120, 211, 9) - .0007 * np.exp(-(e / .0008) ** 2)) + .0003 * noise(v[:, 0] * 200, y * 200, 212, 7))[:, None]
    return part('Scabbard', C, 3, det, orient=False)
a, b = sword(), scabbard()
for p in (a, b):
    for lab, (V, F) in (('high', (p.v, p.f)), ('game', (p.lv, p.lf))):
        v0 = volume(V, F); print(p.name, lab, 'volume cm3', round(v0 * 1e6, 1), V.min(0).round(3), V.max(0).round(3))
if '--pic' in sys.argv:
    import shot; o = []
    for p in (a, b):
        for V, F, M in ((p.v, p.f, p.m), (p.lv, p.lf, p.lm)):
            T = np.c_[V[:, 0], -V[:, 2], V[:, 1]]
            for d in ((0, -1, 0), (.75, -.6, .25)): o.append(shot.small(shot.view([(T, F, M)], d, h=1800)))
    shot.save(shot.hcat(o), P / 'work/tmp/props.png')
