"""Step 1h: the two-hand sword as its own model (attachment on `Sword`): y up the blade, x across it, origin in the middle of the right fist. Dark blue-grey blade that widens before the point, gold crown for a guard, gold rosette with a point for a pommel.
Writes work/props/parts/Sword.npz. Lengths against the sprite: 0.88 of the man, the hilt carries both fists with a gap."""
import nb
from nb import *
nb.W = W / 'props'; nb.W.mkdir(exist_ok=True); TIP, GUARD, LEFT, POM = 1.200, .0600, -.1320, -.2000
def sword():
    C = Cage(); sec = lambda y, w, t, f: [[-w, y, 0], [-w * .42, y, t], [0, y, t * f], [w * .42, y, t], [w, y, 0], [w * .42, y, -t], [0, y, -t * f], [-w * .42, y, -t]]
    rows = [sec(y, w, t, f) for y, w, t, f in ((GUARD + .004, .0265, .0052, .66), (GUARD + .40, .0245, .0046, .66), (GUARD + .80, .0215, .0040, .68), (GUARD + .90, .0205, .0036, .72), (GUARD + .985, .0270, .0034, 1.10), (GUARD + 1.040, .0235, .0030, 1.25))]; i = C.grid(rows, 'blade'); C.cap(i[-1], 'blade', tip=[0, TIP, 0]); [C.crease(i[:, c], .95, False) for c in (0, 1, 3, 4, 5, 7)]; [C.crease(i[r], .5) for r in (3, 4)]
    n = 12; a = np.arange(n) / n * TAU; od = np.arange(n) % 2 == 0; ring = lambda r, y, q=.80: np.c_[np.cos(a) * r, np.broadcast_to(y, n), np.sin(a) * r * q]
    G = [ring(.0135, GUARD - .0230), ring(.0205, GUARD - .0190), ring(np.where(od, .0400, .0330), GUARD - .0120), ring(np.where(od, .0610, .0380), np.where(od, GUARD + .0140, GUARD - .0030)), ring(np.where(od, .0420, .0310), np.where(od, GUARD + .0060, GUARD + .0040)), ring(.0250, GUARD + .0130, .62), ring(.0180, GUARD + .0190, .45)]      # a crown of six points, open towards the blade
    i = C.grid(G, 'guard', flip=True); C.cap(i[-1], 'guard', flip=True); C.crease(i[1], .5); [C.crease([i[2][k], i[3][k], i[4][k]], .5, False) for k in range(0, n, 2)]
    m = 8; b = np.arange(m) / m * TAU; rg = lambda r, y, q=.90: np.c_[np.cos(b) * r, np.full(m, y), np.sin(b) * r * q]
    i = C.grid([rg(.0132, GUARD - .0220), rg(.0138, -.005), rg(.0128, (LEFT + 0) / 2), rg(.0136, LEFT - .005), rg(.0125, POM + .012)], 'grip'); j = np.arange(m) / m * TAU
    od8 = np.arange(n) % 2 == 0; H = [ring(.0125, POM + .0130, .9), ring(.0180, POM + .0110, .9), ring(np.where(od8, .0330, .0270), POM + .0000, .9), ring(np.where(od8, .0290, .0240), POM - .0110, .9), ring(.0150, POM - .0150, .9), ring(.0165, POM - .0230, .9)]; i = C.grid(H, 'guard'); C.cap(i[-1], 'guard', tip=[0, POM - .0600, 0]); [C.crease(i[k], .5) for k in (1, 4, 5)]
    def det(v, n):
        y = v[:, 1]; g = np.arctan2(v[:, 2], v[:, 0]); gr = (y < GUARD - .024) & (y > POM + .014); h = gr * (.0012 * np.abs(np.sin((y * 330 + g) * .5)) - .0005 + .0016 * ss(.004, .002, np.abs(y - LEFT / 2))); bl = y > GUARD + .022
        h += bl * (.0004 * noise(v[:, 0] * 160, y * 40, 201, 8) + .00016 * noise(v[:, 0] * 500, y * 60, 203, 9)); au = ~bl & ~gr; r = np.hypot(v[:, 0], v[:, 2]); h += au * (.0004 * noise(v[:, 0] * 160, y * 160 + v[:, 2] * 150, 202, 7) - (y < 0) * .0012 * np.exp(-((np.abs(np.sin(g * 6))) / .22) ** 2) * ss(.017, .024, r)); return v + n * h[:, None]
    return part('Sword', C, 3, det, orient=False)
p = sword(); E = {}
for lab, (V, F) in (('high', (p.v, p.f)), ('game', (p.lv, p.lf))): print(p.name, lab, 'volume cm3', round(volume(V, F) * 1e6, 1), V.min(0).round(3), V.max(0).round(3))
# every closed piece faces outwards
T, src = tris(p.lf); par = np.arange(len(p.lv))
def fd(x):
    while par[x] != x: x = par[x]
    return x
for t in T: a, b, c = map(fd, t); par[b] = a; par[c] = a
for r in {fd(x) for x in T[:, 0]}: k = np.array([fd(t[0]) == r for t in T]); print('piece volume', p.lm[src[k][0]], round(volume(p.lv, T[k]) * 1e6, 2))
if '--pic' in sys.argv:
    import shot; o = []
    for V, F, M in ((p.v, p.f, p.m), (p.lv, p.lf, p.lm)):
        A = np.c_[V[:, 0], -V[:, 2], V[:, 1]]; o += [shot.small(shot.view([(A, F, M)], (0, -1, 0), h=2000)), shot.small(shot.view([(A, F, M)], (.75, -.6, .35), center=(0, 0, -.06), wide=.44, h=2000))]
    shot.save(shot.hcat(o), P / 'work/tmp/props.png')
