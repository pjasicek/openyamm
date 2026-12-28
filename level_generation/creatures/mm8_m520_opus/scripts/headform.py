# run inside bulk.py, after the masses: the head as the sprite has it. One line from skull to forehead without a ridge (the brow is a block of hair laid on it), a rounder dome, a jaw as wide as the
# skull, a thick nose, broad full lips, cheek bones, deep folds, lids with thickness, larger ears that stand off. Same points and faces as before, so that all weights stay valid.
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from limb import Limb, map_coordinates
from geo import *
f = np.asarray(f); E = edges(f); sw = np.load(P / 'work/skin_w.npz'); W = sw['W']; bn = [str(x) for x in sw['bn']]; J = dict(zip(map(str, C['bn']), C['J'])); PI = math.pi; G = 'g'
grp = lambda *k: W[:, [i for i, n in enumerate(bn) if any(q in n for q in k)]].sum(1); aw = grp('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal')
_s = (P / 'scripts/sculpt.py').read_text(); exec(_s[_s.index('def setup'):_s.index('# ---- chest')])
EJ = json.loads((P / 'work/eye.json').read_text()); EC = np.array(EJ['c']); HA, UP, DN = EJ['half'], EJ['up'], EJ['dn']; hw = ss(1.44, 1.50, v[:, 2]) * (aw < .2)
# the dome
c = np.array([0, -.060, 1.672]); q = v - c; R = (np.abs(q / np.c_[np.full(len(v), .1185), np.where(q[:, 1] < 0, .168, .1045), np.full(len(v), .1115)]) ** 2.3).sum(1) ** (1 / 2.3); bk = ss(-.10, -.06, v[:, 1]); k = (np.maximum(ss(1.680, 1.735, v[:, 2]) * (1 - bk), ss(1.655, 1.700, v[:, 2]) * bk) * hw)[:, None]; v = v + (c + q / np.maximum(R, .2)[:, None] - v) * k
# no ridge over the eye: radius round an upright axis, straight from the upper lid to the dome, a little full
A0 = np.array([0, -.075]); az = np.degrees(np.arctan2(v[:, 0], -(v[:, 1] - A0[1]))); q = np.hypot(v[:, 0], v[:, 1] - A0[1]); aa = np.arange(-90, 91, 3.); T = Tree(v, tri(f))
def rad_(a, z): a = np.radians(a); d = np.stack([np.sin(a), -np.cos(a), 0 * a], -1); o = np.stack([0 * a, 0 * a + A0[1], 0 * a + z], -1); return .4 - T.ray(o + d * .4, -d, .5)[0]
zl = np.interp(np.abs(aa), [0, 12, 20, 40, 70, 90], [1.686, 1.685, 1.680, 1.668, 1.665, 1.66]); r0 = np.nan_to_num(np.array([rad_(np.array([a]), z)[0] for a, z in zip(aa, zl)]), nan=.12); r1 = rad_(aa, 1.744); r0, r1 = gaussian_filter(r0, 1.2), gaussian_filter(r1, 1.2)
Z0, R0, R1 = np.interp(az, aa, zl), np.interp(az, aa, r0), np.interp(az, aa, r1); u = np.clip((v[:, 2] - Z0) / (1.744 - Z0), 0, 1); rt_ = R0 * (1 - u) + R1 * u + .0085 * np.sin(PI * u) ** 1.0; k = (np.abs(az) < 88) * hw * ss(0, .16, u) * ss(1.756, 1.736, v[:, 2]) * ss(88, 70, np.abs(az)) * (v[:, 1] < -.06); s_ = (rt_ / np.maximum(q, 1e-6) - 1) * k; v[:, 0] += v[:, 0] * s_; v[:, 1] += (v[:, 1] - A0[1]) * s_
v = smooth(v, E, 50, .5, k * ss(.10, .3, u) + 0); v = smooth(v, E, 25, .5, hw * ss(1.66, 1.68, v[:, 2]) * ss(-.12, -.09, v[:, 1])); v = smooth(v, E, 30, .5, hw * ss(1.705, 1.72, v[:, 2]) * ss(-.09, -.12, v[:, 1]))
# jaw and cheeks broad, chin heavy, mouth wide
x, y, z = v.T; ax = np.abs(x); sg = np.sign(x); fr = ss(-.030, -.085, y) * hw
x = x + sg * np.interp(z, [1.455, 1.480, 1.50, 1.535, 1.57, 1.605, 1.64, 1.67], [0, .012, .026, .023, .015, .009, .004, 0]) * ss(.025, .085, ax) * fr
m_ = np.exp(-((z - 1.540) / .022) ** 2) * ss(.085, .045, ax) * (y < -.15) * hw; x = x * (1 + .22 * m_); ch = np.exp(-((ax / .060) ** 4 + ((z - 1.494) / .028) ** 2)) * ss(-.12, -.19, y) * hw; v = np.c_[x, y - .009 * ch, z - .006 * ch]
# nose: broad bulb and wings, thick bridge
x, y, z = v.T; ax = np.abs(x); fy = ss(-.180, -.212, y) * hw; n_ = np.exp(-((z - 1.592) / .021) ** 4) * fy; b_ = np.exp(-((z - 1.626) / .018) ** 4) * fy; be = ss(0, .026, ax) * ss(.066, .034, ax); v = np.c_[x + np.sign(x) * be * (.0095 * n_ + .0050 * b_), y - .012 * n_ * ss(.036, .006, ax) - .004 * b_ * ss(.034, .01, ax), z + (z - 1.594) * .14 * n_ * ss(.050, .036, ax) - .003 * n_ * ss(.05, .036, ax)]
# lids: a thick rim that stands off the ball
t_ = np.linspace(0, 2 * PI, 241)[:-1]; xs = HA * np.sign(np.cos(t_)) * np.abs(np.cos(t_)) ** .92; al = np.c_[xs, np.sign(np.sin(t_)) * np.where(np.sin(t_) > 0, UP, DN) * np.clip(1 - np.abs(xs / HA) ** 2.15, 0, 1) ** .86 - .0016 * (xs / HA) ** 2]
near = np.flatnonzero((np.abs(v[:, 0]) < .08) & (np.abs(v[:, 2] - EC[2]) < .05) & (v[:, 1] < -.13) & (hw > .5)); pt = v[near][:, [0, 2]] - [0, EC[2]]; d_ = cKDTree(al).query(pt)[0]; ins = np.abs(pt[:, 1] - np.interp(pt[:, 0], [-1, 1], [0, 0])) < np.where(pt[:, 1] > 0, UP, DN) * np.clip(1 - np.abs(pt[:, 0] / HA) ** 2.15, 0, 1) ** .86; g_ = np.where(ins, 0, d_); up_ = ss(-.004, .004, pt[:, 1])
h = (.0034 + .0004 * up_) * ss(.0003, .0030, g_) * ss(.0165, .0070, g_) - .0022 * np.exp(-((g_ - .0195) / .0035) ** 2) * (.35 + .65 * up_) * ss(.058, .045, np.abs(pt[:, 0])); v[near] += un(v[near] - EC) * h[:, None]
def fs(q, *a, **k): stroke(q, *a, lim=(-.2, .3), **k)
setup()
# cheek bones, bags under the eye, folds from the nose to the jaw with full cheeks behind them, jowls
fs(('F', (.046, 1.612), (.074, 1.620), (.100, 1.632)), (18, 25, 20), (5, 8.5, 6)); fs(('F', (.060, 1.592), (.088, 1.586)), 16, (3, 4), G); fs(('F', (.022, 1.634), (.046, 1.633), (.066, 1.645)), 6.5, (3, 5, 3)); fs(('F', (.026, 1.6245), (.048, 1.6225), (.072, 1.636)), 4.5, (3, 5, 3), G)
commit(2, .3, hw)
fs(('F', (.038, 1.604), (.052, 1.580), (.064, 1.548), (.064, 1.518)), (6, 8, 8, 6), (4, 9, 9, 4), G); fs(('F', (.054, 1.600), (.070, 1.572), (.080, 1.545)), (12, 15, 13), (4, 7, 4)); fs(('F', (.078, 1.535), (.082, 1.508)), 20, (6, 6)); fs(('F', (.060, 1.522), (.058, 1.500)), 6, (4, 3), G)
# lips: broad and full, corners down, a fold over the chin; the chin cleft
fs(('F', (-.048, 1.5450), (-.024, 1.5520), (0, 1.5505), (.024, 1.5520), (.048, 1.5450)), (6, 9.5, 9.5, 9.5, 6), (2, 6, 5, 6, 2), both=False); fs(('F', (-.044, 1.5340), (-.024, 1.5285), (0, 1.5285), (.024, 1.5285), (.044, 1.5340)), (6, 10.5, 10.5, 10.5, 6), (2, 8, 7.5, 8, 2), both=False); fs(('F', (.054, 1.539), (.063, 1.525)), 2.5, 6, G); fs(('F', (-.036, 1.5125), (0, 1.5100), (.036, 1.5125)), 7, (4, 7, 4), G, both=False); fs(('F', (.017, 1.494),), 19, 3); fs(('F', (0, 1.502), (0, 1.484)), 6, 2, G, both=False)
commit(1, .3, hw)
# wings of the nose, forehead folds over the brow, temples, frown
fs(('F', (.040, 1.600), (.043, 1.585), (.037, 1.574)), 4, 4, G); fs(('F', (-.060, 1.738), (-.025, 1.733), (.018, 1.735), (.058, 1.741)), 5.5, (2, 4.5, 4.5, 2), G, both=False); fs(('F', (-.050, 1.752), (-.005, 1.748), (.046, 1.754)), 5, (1.5, 3.5, 1.5), G, both=False); fs(('F', (-.045, 1.7445), (0, 1.7405), (.045, 1.7465)), 6.5, (1, 1.6, 1), both=False)
fs(('P', (.100, -.140, 1.700), (.108, -.115, 1.680)), 22, 5, G)
for a, b in (((.062, 1.664), (.086, 1.674)), ((.064, 1.656), (.090, 1.657)), ((.062, 1.649), (.086, 1.640))): fs(('F', a, b), 3.8, 3, G)
commit(1, .3, hw)
# the corners of the mouth run out softly into the cheek; two nostrils under the nose
v = smooth(v, E, 30, .5, np.exp(-((np.abs(v[:, 0]) - .0615) / .0085) ** 4 - ((v[:, 2] - 1.540) / .014) ** 4) * (v[:, 1] < -.15) * hw)
nn_ = vnorm(v, tri(f)); q_ = (np.abs(v[:, 0]) - .0185) - .30 * (v[:, 1] + .228); rr = np.sqrt((q_ / .0085) ** 2 + ((v[:, 1] + .2275) / .0095) ** 2); un_ = ss(1.588, 1.582, v[:, 2]) * (v[:, 2] > 1.563) * (v[:, 1] < -.2165) * hw * (np.abs(v[:, 0]) > .006); pit = ss(1.05, .50, rr) * un_; rimn = np.exp(-((rr - 1.25) / .28) ** 2) * un_; v[:, 2] += .0090 * pit - .0006 * rimn; v = smooth(v, E, 3, .5, np.clip(pit * 4, 0, 1))
# ears: half as large again, standing off the head
s_ = np.sign(v[:, 0]); a = np.abs(v[:, 0]); y, z = v[:, 1], v[:, 2]; box = ss(1.566, 1.580, z) * ss(1.662, 1.650, z) * ss(-.103, -.096, y) * ss(-.050, -.060, y) * (aw < .2); sd = {}; zz = np.linspace(1.56, 1.67, 40)
xa, xb = (gaussian_filter(1 - np.nan_to_num(T.ray(np.c_[np.ones(40), np.full(40, yy), zz], (-1, 0, 0), 2.)[0], nan=.9), 2) for yy in (-.108, -.046)); base = np.interp(z, zz, xa) + (np.interp(z, zz, xb) - np.interp(z, zz, xa)) * np.clip((y + .108) / .062, 0, 1); e = a - base; k = ss(.0015, .0090, e) * box
an = np.array([-.086, 1.612]); a2 = base + e * 1.45 + .001; y2, z2 = an[0] + (y - an[0]) * 1.32 + e * .25, an[1] + (z - an[1]) * 1.36 + .004; v = np.c_[s_ * (a + (a2 - a) * k), y + (y2 - y) * k, z + (z2 - z) * k]; v = smooth(v, E, 12, .5, box * ss(.95, .5, k) * ss(-.004, .001, e))
print('HEADFORM crown', round(float(v[hw > .9][:, 2].max()), 4), 'half width jaw', round(float(np.abs(v[(np.abs(v[:, 2] - 1.51) < .006) & (v[:, 1] < -.09) & (hw > .5)][:, 0]).max()), 4))
