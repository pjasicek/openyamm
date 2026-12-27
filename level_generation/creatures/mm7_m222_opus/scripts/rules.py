"""Paint rules for compose.py: what is laid by rule and not taken from the painted pictures. Mail (rings from the paintings, evened, filled from a clean swatch where no picture sees the surface squarely), helmet steel with clean spirals,
round links of the belt, folds of the leg wraps, black band at the ankle, clean neck and dark hair lining. All take texel arrays; colours are sRGB 0..1."""
import numpy as np
from sets import *
from PIL import Image
from scipy import ndimage
G = ndimage.gaussian_filter; L = np.array([.2126, .7152, .0722]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9); JNT = lambda n: g['head'][J.index(n)]; rgb = lambda *c: np.array(c) / 255.
def shine(n, p, dirs=((0, -.72, .70), (0, .72, .70), (.80, -.10, .60), (-.80, -.10, .60))):
    """painted light on the forms: 1 where the smooth surface looks to one of four lamps above her"""
    return np.max([np.maximum(n @ nrm(np.array(d, float)), 0) ** p for d in dirs], 0)
class Swatch:
    """a patch of the painted rings as contrast (luma over its surroundings), repeated without blending; read in metres"""
    def __init__(s, set_, x, z, paint):
        a = np.asarray(Image.open(paint / f'al_{set_}_front.png').convert('RGB'), float) / 255; S = a.shape[0]; La, size = layout(set_); l = La['front'][0]; row = lambda z_: int((.5 - (z_ - l['c'] @ l['u']) / size) * S); col = lambda x_: int((.5 + (x_ - l['c'] @ l['r'] + l['o']) / size) * S); y = a @ L; r = y / np.maximum(G(y, .010 * S / size), .02); r = r[row(z[1]):row(z[0]), col(x[0]):col(x[1])]; s.px = S / size
        for ax in (0, 1):                                  # period: the shift after which the patch fits itself best
            n = r.shape[ax]; t = np.moveaxis(r, ax, 0); w = 26; e = [np.abs(t[:w] - t[k:k + w]).mean() for k in range(int(.62 * n), n - w)]; r = np.moveaxis(t[:int(.62 * n) + int(np.argmin(e))], 0, ax); print('swatch', set_, 'axis', ax, 'period', r.shape[ax], 'px, misfit', round(float(min(e)), 3), 'of', round(float(np.mean(e)), 3))
        s.r = r
    def __call__(s, u, v): h, w = s.r.shape; return ndimage.map_coordinates(s.r, [(-v * s.px) % h, (u * s.px) % w], order=1, mode='grid-wrap')
def facets(q, n, e1, e2, up, t, k):
    """k flat sides round an axis: metres along the side and along the axis"""
    a = 2 * np.pi * np.arange(k) / k; d = np.cos(a)[:, None] * e1 + np.sin(a)[:, None] * e2; i = (n @ d.T).argmax(1); tan = nrm(np.cross(up, d)); return (q * tan[i]).sum(1) + i * .0713, t
def ringmap(X, n, trunks):
    z = np.array([0, 0, 1.]); u, v = facets(X, n, np.array([0, -1., 0]), np.array([1., 0, 0]), z, X[:, 2], 8)
    if not trunks:
        top = n[:, 2] > .80; u[top], v[top] = X[top, 0], -X[top, 1]
        for s in 'LR':
            a, b = JNT(f'B_{s}_UpperArm'), JNT(f'B_{s}_Forearm'); ax = nrm(b - a); t = (X - a) @ ax; q = X - a - t[:, None] * ax; e1 = nrm(np.cross(ax, [0, 1., 0])); m = (t > .030) & (np.linalg.norm(q, axis=1) < .11); u[m], v[m] = facets(q[m], n[m], e1, np.cross(ax, e1), -ax, -t[m], 8)
    return u, v
def mail(X, n, painted, best, trunks, t, sw):
    """X, n: place and smooth normal; painted: contrast of the painted rings; best: how squarely a picture sees the texel"""
    u, v = ringmap(X, n, trunks); w = ss(t['from'], t['from'] + .06, best); r = painted * w + sw(u, v) * (1 - w); r = np.clip(r, .05, 2.4); f = shine(n, 9, ((0, -.86, .50), (0, .86, .50), (.84, -.20, .50), (-.84, -.20, .50))); low = ss(.95, .35, r)[:, None]; hi = (ss(1.05, 1.60, r) if trunks else ss(.92, 1.35, r)) * (.05 + .95 * f); k = t['contrast'] * (.80 if trunks else 1)
    mid = rgb(*t['target']); c = mid * (r ** k * ((.76 + .60 * f) if trunks else (.72 + 1.05 * f)))[:, None]; lu = (c @ L)[:, None]; c = lu * (rgb(250, 251, 255) * (1 - low) + rgb(205, 200, 300) * low) / .98; c = c * (1 - hi[:, None] * t['light']) + rgb(236, 238, 246) * hi[:, None] * t['light']; return c, r, 1 - w
def scrolls():
    """the ornament of one side as one line (metres along the dome, metres up it): a flat base line from which three volutes grow"""
    v0 = .0300; o = [np.stack([np.arange(-.062, .062, .0003), np.full(414, v0)], 1)]
    for u, r, way in ((-.062, .0140, -1), (-.004, .0200, -1), (.062, .0140, 1)):
        n = (r - .0022) / .0056; a = np.arange(0, 2 * np.pi * n, .0003 / r); q = r - .0056 * a / (2 * np.pi); o.append(np.stack([u + way * q * np.sin(a), v0 + r - q * np.cos(a)], 1))
    return np.concatenate(o)
def helmet(X, n0, t, noise3):
    """even steel, a light on the dome, embossed scrolls and the raised band -> colour, height of the relief (mm)"""
    import headgear; from shapes import Skin
    from scipy.spatial import cKDTree; c = headgear.C0(Skin()); q = X - c; y = q[:, 2]; R0 = np.hypot(q[:, 0], q[:, 1]); az = np.arctan2(np.abs(q[:, 0]), -q[:, 1]); S = scrolls(); uv = np.stack([(az - np.pi / 2) * R0, .1 * np.arcsin(np.clip(y / .105, -1, 1))], 1); d, i = cKDTree(S).query(uv); below = (S[i, 1] - uv[:, 1]) / np.maximum(d, 1e-6)
    groove = np.exp(-(d / .00085) ** 2); lip = np.exp(-((d - .0017) / .0007) ** 2); lit = lip * ss(-.1, .7, below); shade = lip * ss(-.1, .7, -below); h = -groove + .35 * np.exp(-((d - .0026) / .0012) ** 2)
    band = np.exp(-((y - .0128) / .0026) ** 2); line = np.exp(-((y - .0078) / .0010) ** 2) + np.exp(-((y - .0178) / .0010) ** 2); f = shine(n0, 14); brush = .05 * noise3(X, 2.0, 31, (1, 1, .25)) + .035 * noise3(X, 9, 32)
    lum = (.92 + brush + .22 * band - .45 * line - .50 * groove - .07 * shade) * (.86 + .30 * f); col = rgb(*t['target']) * lum[:, None]; k = (np.clip(f - .25, 0, 1) * .75 * (1 - .8 * groove) + .38 * lit)[:, None].clip(0, 1); col = np.clip(col * (1 - k) + rgb(232, 235, 242) * k, 0, 1)
    for v in t['studs']:                                  # gold studs down the middle of the front: light above, shadow below
        a, b = q[:, 0], uv[:, 1] - v; r = np.hypot(a, b); r[q[:, 1] > 0] = 1; R = t['stud']; sh = np.exp(-(np.maximum(np.hypot(a, b + .0014) - R, 0) / .0012) ** 2) * (q[:, 1] < 0); col = col * (1 - .62 * sh)[:, None]; m = ss(R + .0004, R - .0004, r)[:, None]; li = ss(-.7, .8, b / R)[:, None]; g_ = rgb(*t['gold']) * (.55 + .75 * li); w = np.exp(-(np.hypot(a + .25 * R, b - .32 * R) / (.42 * R)) ** 2)[:, None] * .85; g_ = g_ * (1 - w) + rgb(255, 240, 200) * w; col = col * (1 - m) + g_.clip(0, 1) * m; h = np.where(r < R, 1.5 * np.sqrt(np.clip(1 - (r / R) ** 2, 0, 1)), h)
    return col, h + .8 * band
def plate_at(X):
    """place on a hip plate as gear.tasset() lays it out: across, down from its top, distance from its outline (metres)"""
    import gear
    x_, y_, D = np.zeros((3, len(X))); rd = .066
    for sg in (1, -1):
        m = X[:, 0] * sg > 0; xb, z1, z0 = gear.TAS[sg]; l = z1 - z0; v = 1 - (1 - np.linspace(0, 1, 1500)) ** 1.5 * .9999 - .0001; hw = np.interp(v, [0, .05, .12, .24, .40, .70, 1], [.017, .025, .037, .054, .067, .072, .071]); hw = hw * np.maximum(np.sqrt(np.clip(1 - np.clip((v - (1 - rd / l)) / (rd / l), 0, 1) ** 2.2, 0, 1)), .16); xc = np.interp(v, [0, .12, .24, .40, 1], [.111, .102, .093, .088, xb])
        y_[m] = z1 - X[m, 2]; w = np.clip(y_[m] / l, 0, 1); x_[m] = sg * X[m, 0] - np.interp(w, v, xc); D[m] = gear.shape_dist(x_[m], y_[m], hw, v * l) * (np.abs(x_[m]) < np.interp(w, v, hw))
    return x_, y_, D, np.where(X[:, 0] > 0, gear.TAS[1][1] - gear.TAS[1][2], gear.TAS[-1][1] - gear.TAS[-1][2])
def relief(x, y, D, l, t):
    """cast relief 0..1: broad rim, border with short round ribs that fan out round the end, broad inner ring, inner oval with bold round ribs hanging in arcs; deep grooves between the four"""
    rd = .066; D = np.maximum(D, .0012); bump = lambda a, b: np.clip(1 - ((D - (a + b) / 2) / ((b - a) / 2)) ** 2, 0, 1) ** .7; zone = lambda a, b, e: ss(a, a + e, D) * ss(b, b - e, D); s = np.arctan2(np.abs(x), y - (l - rd)); run = np.where(y < l - rd, y - (l - rd) - .30 * D, (np.pi / 2 - s) * rd * .75 - .30 * D)
    rib = lambda q: (.5 + .5 * np.cos(2 * np.pi * q)) ** .8; arc = y + 5.5 * x * x; return np.maximum.reduce([bump(-.0022, .0112), bump(.0272, .0388), zone(.0108, .0278, .0034) * (.44 + .40 * rib(run / t['pitch'] * 1.25)), zone(.0388, .2, .0060) * (.46 + .50 * rib(arc / t['pitch']))])
def tasset(X, n0, t, noise3):
    """cast gold: near-white lights on the crests of rim, ring and ribs, dark brown in the grooves, a broad sheen that wanders over the plate -> colour, height, shine"""
    x, y, D, l = plate_at(X); front = n0[:, 1] < .1; h = relief(x, y, D, l, t); e = .0018; up = np.clip((h - relief(x, y - e, D, l, t)) / .45, -1, 1); side = np.clip((h - relief(x + e, y, D + e * np.sign(x), l, t)) / .45, -1, 1) * (np.abs(x) > .02); soft = noise3(X, 26, 71)
    sheen = np.clip(.42 + .34 * np.cos((y / l * 2.1 + x * 9 - .75) * np.pi) + .30 * soft + .25 * shine(n0, 6, ((-.25, -.80, .55), (.45, -.85, .25))), 0, 1); lum = (.24 + .96 * h + .20 * up) * (.72 + .52 * sheen) * (1 + .07 * noise3(X, 3.5, 72) + .05 * noise3(X, 1.2, 73)) * (1 - .30 * ss(.10, .0, y))
    k = np.round((y + 5.5 * x * x) / t['pitch']).astype(int) % 61; own = np.random.default_rng(12).uniform(size=(2, 61))[(X[:, 0] > 0).astype(int), k]; inner = D > .0388; edge = (D < .0110) | ((D > .0275) & (D < .0385)); vary = np.where(inner, own, .5); lum = lum * (.88 + .24 * vary); lo = ss(.60, .22, lum)[:, None]      # every rib crest has its own brightness; rim and ring take the palest light
    c = rgb(*t['target']) * lum[:, None] * (1 - lo) + rgb(*t['dark']) * (.45 + 1.2 * lum[:, None]) * lo; hi = (ss(.74, 1.06, h + .26 * up + .08 * side) ** 1.6 * (.26 + .94 * sheen + .12 * edge) * (.40 + 1.10 * vary) * t['light']).clip(0, 1)[:, None]; c = c * (1 - hi) + rgb(*t['lit']) * hi
    b = rgb(*t['target']) * (.50 + .08 * soft)[:, None]; k = front[:, None]; return np.clip(np.where(k, c, b), 0, 1), np.where(front, h, 0), np.where(front, h, .4)
def belt(X, n0, t):
    """22 round links, one on every swelling of the mesh, joined by narrow links seen on edge; between them dark mail -> colour, height, metal"""
    import gear
    C = np.array([0, .010, gear.BELT + .006]); e1 = nrm(np.array([0, -1, -.06])); e2 = np.array([1., 0, 0]); up = np.cross(e1, e2); up = up * np.sign(up[2]); q = X - C; b = np.arctan2(q @ e2, q @ e1) % (2 * np.pi); p = 2 * np.pi / 22; i = np.floor(b / p); R0 = np.hypot(q @ e1, q @ e2); x = (b - (i + .5) * p) * R0; half = p * R0 / 2
    B0, B1 = 7 * p, 15 * p; e = np.linspace(B0, B1, 81); k = np.digitize(b, e) - 1; rb = np.array([np.median(R0[k == j]) if (k == j).any() else np.nan for j in range(80)]); ok = np.isfinite(rb); rb = np.interp(np.arange(80), np.nonzero(ok)[0], rb[ok]); arc = np.r_[0, np.cumsum(rb * np.diff(e))]; nb = round(arc[-1] / .033); w0 = arc[-1] / nb; bk = (b > B0) & (b < B1); sb = np.interp(b[bk], e, arc); x[bk] = sb - (np.floor(sb / w0) + .5) * w0; half[bk] = w0 / 2; print('belt: links behind', nb, 'of mm', round(1000 * w0, 1))      # behind the hips the mesh is a plain band: links of the same length as in front
    v = q @ up; r = np.hypot(x, v); w = .0034
    ring = np.exp(-(np.abs(r - .0108) / w) ** 4); x2 = half - np.abs(x); edge = np.exp(-((np.hypot(x2 / 1.0, v / .42) - .0072).clip(0) / .0022) ** 2) * (r > .0070); h = np.maximum(ring, .85 * edge); f = shine(n0, 5); lum = .50 + .30 * h + .34 * ss(-.004, .010, v) * h + .22 * f; mt = ss(.30, .62, h)[:, None]; hi = (ss(.90, 1., h) * ss(.001, .008, v) * .32)[:, None]
    c = rgb(*t['target']) * lum[:, None]; c = c * (1 - hi) + rgb(236, 238, 244) * hi; back = rgb(30, 30, 38) * (.8 + .5 * np.clip(np.sin(b * R0 * 1100) * np.sin(v * 1100), -1, 1))[:, None]; return np.clip(c * mt + back * (1 - mt), 0, 1), h, mt[:, 0]
def wrap(X, n0, t, noise3):
    """dark shiny cloth wound round the leg: uneven folds, only some of them caught by the light, and that broken and mostly in front -> colour, height"""
    a = np.arctan2(X[:, 0] - np.sign(X[:, 0]) * .14, -X[:, 1]); sd = np.sign(X[:, 0]); s = X[:, 2] + .0095 * noise3(X, 30, 41, (1, 1, .8)) + .0040 * noise3(X, 13, 43) + .0050 * np.sin(a + 1.2 * sd) + .0030 * np.sin(2 * a + 30 * X[:, 2]); w = (s / .0165) % 1; k = np.floor(s / .0165).astype(int); h = np.where(w < .72, ss(0, .72, w), ss(1., .72, w))
    own = np.random.default_rng(5).uniform(size=(2, 97)) ** 1.5; own = own[(sd > 0).astype(int), k % 97]; amp = (.25 + .45 * own + .30 * np.clip(noise3(X, 17, 42, (1, 1, 1.2)) + .45, 0, 1)); h = h * amp; front = ss(-.15, .95, n0 @ nrm(np.array([0, -1., .25]))); broken = ss(-.10, .75, noise3(X, 15, 44, (1, 1, 1.5))) * ss(.12, .60, own)
    lum = .42 + (.45 + .75 * front) * h; gl = (ss(.30, .75, h) * broken * (.26 + .74 * front ** 1.5) * t['light'])[:, None]; c = rgb(*t['target']) * lum[:, None]; return np.clip(c * (1 - gl) + rgb(104, 109, 142) * gl, 0, 1), h
def ankle(col, orm, pos, is_):
    """a closed black band where the greave ends on the shoe"""
    for s in 'LR':
        m = is_(f'greave_{s}'); z = pos[m][:, 2]; lo = z.min(); k = ss(lo + .0125, lo + .0105, z)[:, None]; col[m] = col[m] * (1 - k) + rgb(17, 17, 21) * k; orm[m] = orm[m] * (1 - k) + np.array([.45, .42, 0]) * k
        m = is_(f'shoe_{s}'); z = pos[m][:, 2]; k = ss(lo - .0045, lo - .0020, z)[:, None]; col[m] = col[m] * (1 - k) + rgb(17, 17, 21) * k; orm[m] = orm[m] * (1 - k) + np.array([.3, .5, 0]) * k
def behind(col, hf, pos, nor, best, is_, wide3, noise3, ez, t):
    """neck under the hair: the skin seen well, carried on and shaded; inner side of the hair: dark strands"""
    m = is_('head'); X = pos[m]; b = best[m]; k = ss(.74, .45, b) * ss(-.035, -.005, X[:, 1]) * ss(ez + .030, ez + .010, X[:, 2]); good = m & (best > .75) & (pos[..., 2] < ez - .02) & (pos[..., 1] > -.075); w = wide3(col, m, good, pos, .022); sh = 1 - .42 * ss(.000, .050, X[:, 1]); col[m] = col[m] * (1 - k)[:, None] + w * sh[:, None] * (1 + .04 * noise3(X, 1.4, 51))[:, None] * k[:, None]; hf[m] *= 1 - k
    m = is_('hair'); X = pos[m]; rad = nrm((X - [0, .015, 0]) * [1, 1, 0]); inn = ss(-.05, -.30, (nor[m] * rad).sum(1)); st = noise3(X, 2.4, 52, (1, 1, .03)) + .6 * noise3(X, 1.1, 53, (1, 1, .03)); c = rgb(*t['target']) * np.clip(.40 + .20 * st, .14, .8)[:, None]; col[m] = col[m] * (1 - inn)[:, None] + c * inn[:, None]; hf[m] = hf[m] * (1 - inn) + .25 * st * inn
def spill(c, X, sc):
    """share 0..1 of a bare arm's texels that carry the band's green or its torn shadow: green ones and all within 14 mm of the hem"""
    a, b = JNT('B_L_UpperArm'), JNT('B_L_Forearm'); ax = nrm(b - a); s = (X - a) @ ax; i = NAMES.index('rag'); V = g['V'][g['part'] == i]; q = V - a; u = q @ ax; e1 = nrm(np.cross(ax, [0, 1., 0])); e2 = np.cross(ax, e1); k = u > .1685; A = np.c_[np.ones(k.sum()), q[k] @ e1, q[k] @ e2]; w = np.linalg.lstsq(A, u[k], rcond=None)[0]; r = X - a; d = s - (w[0] + r @ e1 * w[1] + r @ e2 * w[2])
    return np.maximum(ss(.020, .010, d), ss(.92, 1.02, c[:, 1] / np.maximum(c[:, 0], .02)) * (d < .05))
