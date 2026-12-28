"""outline_fit.py [board.jpg]: her outline in Standing laid over the native bitmaps sa0, sa1, sa4, aa1 (first frame of the shot) at equal height, set on each other by the best overlap of the upper body. Outer edge of each arm row by row,
model minus native in % of body height (206 rows): plus = the model stands further out. Rows where bow, string, quiver or feathers form the edge are left out. Bound of the lead: 3 %."""
import sys, io, contextlib
from view import *
from PIL import Image, ImageDraw
from scipy import ndimage
N = P.parent / 'mm7_m214/native'; mm = 1.7476 / 206; Q = 8; M = Model(face=False); PM = M.p[M.f[:, 0]]; KIT = ['Bow', 'String', 'Arrow.live', 'Quiver', 'Arrows', 'Fletching', 'Feather']; body = ~np.isin(PM, KIT)
def nat(nm): return np.array(Image.open(N / f'm214{nm}.png').convert('RGBA'))[50:256, :, 3] > 0
def mod(c, k, f, az, keep=body):
    v, n = M.pose(c[k + '|R'][f], c[k + '|p'][f], 1.); im = M.draw(v, n, az, 0, np.array([0, 0, 206 * mm / 2]), 206 * mm, 206 * Q, 1, ('Arrow.live',), 0, only=keep); return np.abs(im - im[0, 0]).max(-1) > .02
# view: angle, rows (native, minus 50) in which the image-left and image-right edge is a bare arm or hand
VIEWS = dict(sa0=(0, (50, 112), (48, 84)), sa1=(-45, (60, 108), None), sa4=(180, None, (48, 112)))
def fit(clips, verbose=True):
    o = {}
    for nm, (az, l, r) in VIEWS.items():
        a = nat(nm); m = mod(clips, 'Standing', 0, az); w_ = a.shape[1]; low = lambda q: q[Q // 2::Q, Q // 2::Q]; s0 = low(m); kit = ndimage.binary_dilation(low(mod(clips, 'Standing', 0, az, ~body)), iterations=5); ml, kl = np.zeros_like(a), np.zeros_like(a); k_ = min(w_, s0.shape[1]); ml[:, :k_], kl[:, :k_] = s0[:, :k_], kit[:, :k_]
        best_ = lambda rows: (lambda cs: int(np.argmin(cs)) - 128)([((np.roll(ml, s, 1) ^ a) & ~np.roll(kl, s, 1))[rows].sum() for s in range(-128, 129)])
        # set on each other: the shift with the best overlap of the upper body (rows 0 to 112, crown to fingertips), the legs by themselves for comparison; where the model's bow, quiver or arrows are, nothing counts
        U_ = slice(0, 112); d, dl = best_(U_), best_(slice(112, 206)); cf = [((ndimage.shift(ml.astype(float), (0, d + e_ / 4), order=1) - a) ** 2 * ~np.roll(kl, d, 1))[U_].sum() for e_ in range(-4, 5)]; d = d + (int(np.argmin(cf)) - 4) / 4; e = {}
        for side, rg in (('image left', l), ('image right', r)):
            if rg is None: continue
            t = []
            for y in range(*rg): x, z = np.flatnonzero(a[y]), np.flatnonzero(m[y * Q + Q // 2]); t.append(((x[0] - z[0] / Q - d) if side == 'image left' else ((z[-1] + 1) / Q + d - x[-1] - 1)) / 206 * 100)
            e[side] = (rg[0], np.array(t))
        o[nm] = (d, a, m, e)
        if verbose:
            print(f'{nm}: legs against the upper body {(dl - d) / 206 * 100:+.1f} % of height')
            for s, (y0, t) in e.items(): print(f'{nm} {s:11s} rows {y0}..{y0 + len(t)}: worst {t[np.abs(t).argmax()]:+.1f} %, mean {t.mean():+.1f} %, every 8th row', t[::8].round(1).tolist())
    return o
if __name__ == '__main__':
    c = np.load(P / 'work/cr/clips.npz'); o = fit(c)
    w = lambda q, k, n: np.mean([(lambda x: (x[-1] + 1 - x[0]) / k)(np.flatnonzero(q[int((y + .5) * k)])) for y in n]) / 206 * 100
    for nm, az in (('sa0', 0), ('sa4', 180)): print(f'{nm} elbow to elbow, rows 68 to 78: native {w(nat(nm), 1, range(68, 78)):.1f} %, model {w(mod(c, "Standing", 0, az), Q, range(68, 78)):.1f} % of her height')
    n = len(c['Walking|R']) - 1; print(f'walk, mean over the step: native {np.mean([w(nat(f"w{l}0"), 1, range(68, 78)) for l in "abcdefgh"]):.1f} %, model {np.mean([w(mod(c, "Walking", f, 0), Q, range(68, 78)) for f in range(0, n, 2)]):.1f} %')
    if len(sys.argv) > 1:
        im = []
        for nm, (d, a, m, e) in o.items():
            A = np.kron(a, np.ones((Q, Q), bool)); B = np.zeros_like(A); s = int(round(d * Q)); w = min(m.shape[1], A.shape[1]); src = np.zeros_like(A); src[:, :w] = m[:, :w]; B = np.roll(src, s, 1); p = np.full(A.shape + (3,), 235, 'u1'); p[A] = (150, 175, 150); p[B] = (p[B] * .55 + np.array([235, 120, 90]) * .45).astype('u1'); g = B ^ (np.roll(B, 2, 0) & np.roll(B, -2, 0) & np.roll(B, 2, 1) & np.roll(B, -2, 1) & B); p[g] = (200, 20, 20); x = np.flatnonzero(A.any(0)); i = Image.fromarray(p[:, max(0, x[0] - 40):x[-1] + 40]); ImageDraw.Draw(i).text((8, 8), f'{nm}: green native, red outline model without bow and quiver', fill=(0, 0, 0)); im.append(i)
        S = Image.new('RGB', (sum(i.width for i in im), im[0].height)); x = 0
        for i in im: S.paste(i, (x, 0)); x += i.width
        S.save(sys.argv[1], quality=90)
