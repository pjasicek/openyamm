"""Step 1e: full beard (one mass from sideburn to sideburn, over the jaw, trimmed short: it ends right under the chin, the mail collar shows below it) and the moustache. Parts Beard, Moustache. Heights are measured from the eyes."""
from nb import *
d = np.load(W / 'skin_cage.npz'); EZ, Y0 = float(d['EZ']), float(d['Y0']); SK = Tree(d['X'], d['F']); sk = load('Skin'); SK = Tree(sk.v, sk.f); mc, lip = d['mc'], float(d['lip']); c0 = np.array([0, Y0 + .100, 0]); print('lip', lip, 'corner', mc.round(4))
AD = np.array([-84, -73, -61, -50, -39.5, -30, -20.5, -10, 0, 10, 20.5, 30, 39.5, 50, 61, 73, 84.]); A = np.radians(AD); N = len(A); dirs = np.c_[np.sin(A), -np.cos(A), 0 * A]
TOPZ = lambda a: np.interp(np.abs(np.degrees(a)), [0, 10, 14, 20.5, 25, 31, 39.5, 50, 61, 73, 84], [lip - .0155, lip - .0140, lip - .0090, lip + .0020, lip + .0110, lip + .0180, -.0470, -.0430, -.0330, -.0140, .0040])      # upper edge: under the lower lip, up beside the mouth, cheek, sideburn
BOT = lambda a: np.interp(np.abs(np.degrees(a)), [0, 10, 20.5, 30, 39.5, 50, 61, 73, 84], [-.1165, -.1158, -.1138, -.1105, -.1060, -.0995, -.0905, -.0790, -.0660])
def skin(a, z):                                            # radius of the face at this angle; under the chin the last radius goes on, drawn in a little
    dd = np.array([math.sin(a), -math.cos(a), 0]); h = SK.cast(c0 + [0, 0, EZ + z] + dd * .16, -dd, .16); return .16 - h[3] if h else .0
def face(a, z):
    r = [skin(a, q) - .30 * max(0, q - z) for q in np.arange(z, z + .070, .004)]; return max(r)
rows = []; T = [0, .10, .30, .55, .80, 1.]; TH = [-.0016, .0030, .0052, .0062, .0062, .0042]
for t, h in zip(T, TH):
    row = []
    for j, (a, dd) in enumerate(zip(A, dirs)):
        z0, z1 = TOPZ(a), BOT(a); z = z0 + (z1 - z0) * t; side = 1 - .45 * ss(35, 80, abs(AD[j])); wave = (.0012 if j % 2 else -.0006) * (.2 < t < .9); r = face(a, z) + (h * side if h > 0 else h) + wave * side; zz = z + (t == 1.) * (.0018 if j % 2 == 0 else -.0015); row.append(c0 + dd * r + [0, 0, EZ + zz])
    rows.append(row)
rows = np.array(rows); lo_ = rows[-1]
for k, (inw, up_) in enumerate(((.016, .003), (.036, .010))): rows = np.vstack([rows, [np.array([p - unit((p - c0) * [1, 1, 0]) * inw * (1 - .4 * ss(35, 80, abs(x))) + [0, 0, up_ * (1 - .5 * ss(35, 80, abs(x)))] for p, x in zip(lo_, AD)])]])      # curls in under the jaw
C = Cage(); i = C.grid(rows, 'beard', closed=False); ed = lambda col: [int(x) for x in i[:, col]]
for col, fl in ((0, True), (N - 1, False)):                # the ends behind the cheek pieces
    q = ed(col); f = [(q[r], q[r + 1], q[-1]) for r in range(len(q) - 2)]; C.face([x[::-1] for x in f] if fl else f, 'beard')
cv = np.array(C.v); nn = normals(cv, C.f)[i[3]]
if (nn * (cv[i[3]] - c0) * [1, 1, 0]).sum() < 0: C.f = [q[::-1] for q in C.f]
def hair(v, n):                                            # wavy strands that fall from the edge and spread to the sides; tufts at the end
    a = np.arctan2(v[:, 0], -(v[:, 1] - c0[1])); z = v[:, 2] - EZ; o = ss(-.35, .25, (n * np.c_[np.sin(a), -np.cos(a), 0 * a]).sum(1)); s = a * (1 + 3.2 * (z + .05)); wv = .10 * np.sin(z * 150 + a * 5) + .05 * np.sin(z * 310 + a * 11 + 1); f = s * 34 + wv * 9
    h = .0016 * np.sin(f * 1.05 + 1.3 * np.sin(z * 90)) + .0011 * noise(f * .9, z * 45, 91, 8, 1, 2.2) + .0007 * np.sin(f * 3.7 + 2.3 * np.sin(z * 120 + a * 4)) + .0004 * np.sin(f * 9.5 + 3 * np.sin(z * 160)); edge = ss(0, .010, TOPZ(a) - z); return v + n * (h * o * (.15 + .85 * edge))[:, None]
bp = part('Beard', C, 5, hair, orient=False)
# ---- moustache: both halves in one mesh, thick under the nose, the ends run into the beard past the corners of the mouth
UPL = [(0, lip + .0225), (.0065, lip + .0235), (.0150, lip + .0225), (.0235, lip + .0165), (.0310, lip + .0085), (.0370, lip - .0010)]; LOL = [(0, lip + .0060), (.0065, lip + .0035), (.0150, lip + .0015), (.0230, lip - .0025), (.0290, lip - .0090), (.0345, lip - .0160)]; TH = [.0045, .0078, .0085, .0080, .0072, .0060]; sk_ = lambda x, z: SK.cast([x, -.5, EZ + z], [0, 1, 0]); half = []
for (xu, zu), (xl, zl), th_ in zip(UPL, LOL, TH):
    row = []
    for t, h in ((0, -.10), (.12, .55), (.36, .95), (.62, 1.), (.88, .72), (1.02, .20), (.55, -.35)): x, z = xu + (xl - xu) * t, zu + (zl - zu) * t; s = sk_(max(x, 1e-4), z); n = s[1] if s[1][1] < 0 else -s[1]; n = unit(n * [.8, 1, .25] + [0, -.35, 0]); n[0] *= x > 1e-3; row.append(s[0] + n * (th_ * h + .0004))
    half.append(row)
half = np.array(half); half[0, :, 0] = 0; C = Cage(); rows = np.vstack([half[:0:-1] * [-1, 1, 1], half]); i = C.grid(rows, 'beard')
for r, s in ((0, -1), (-1, 1)): q = sk_(.0385 * s, lip - .0150); C.cap(i[r], 'beard', flip=s < 0, tip=q[0] + [0, -.0040, 0])
def hairs(v, n):
    x = np.abs(v[:, 0]); z = v[:, 2] - EZ; up_ = np.interp(x, [p[0] for p in UPL], [p[1] for p in UPL]); lo_ = np.interp(x, [p[0] for p in LOL], [p[1] for p in LOL]); q = (z - lo_) / np.maximum(up_ - lo_, .002); s = np.sign(v[:, 0]) + 0.; f = q * 24 - x * 420 * (1 - ss(0, .012, x) * .35) * .55
    fr = ss(.1, .5, -n[:, 1]); return v + n * (fr * (.0010 * np.sin(f * 1.15 + 1.2 * np.sin(x * 260 + s)) + .0007 * noise(f * .8, x * 60, 90, 7, 1, 2) + .0004 * np.sin(f * 4.1 + 2 * np.sin(x * 330 + 2 * s)) - .0022 * np.exp(-(x / .0018) ** 2) * ss(.9, .2, q)))[:, None]
part('Moustache', C, 4, hairs)
if '--pic' in sys.argv:
    import shot; n = ['Skin', 'Eye.L', 'Eye.R', 'Dome', 'Band', 'Prongs', 'Cheek.L', 'Cheek.R', 'Guard', 'Rail', 'Crest', 'Collar', 'Cuirass', 'Beard', 'Moustache', 'HelmRivets']
    for low in (0, 1): shot.save(shot.hcat([shot.small(shot.view(shot.parts([x for x in n if not (low and x == 'HelmRivets')], low), shot.DIR[d], center=(0, -.06, EZ - .035), wide=.29, h=1600)) for d in ('front', 'q', 'left')]), W / f'tmp/beard{low}.png')
