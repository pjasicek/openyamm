"""cause.py <out.jpg> <tier> <front|back> title=<maps dir> ...: base colour alone (no light) from the front, below it the clouds: brightness over 25 mm divided by that over 150 mm (white = even, blue = darker, red = lighter; full colour at 25 percent), with the spread p5..p95"""
import sys
from PIL import ImageDraw, ImageFont
import splotch as S
from splotch import *
from rast import view
out, tier, side = sys.argv[1:4]; F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22); az = 0 if side == 'front' else 180; cols = []; W, H = 560, 900
def shot(o, c, at, size):      # o: primitives, c: function(points, primitive, uv) -> colour
    v = np.concatenate([q['v'] for q in o]); f = np.concatenate([q['f'] + k for q, k in zip(o, np.cumsum([0] + [len(q['v']) for q in o[:-1]]))]); wh = np.repeat(np.arange(len(o)), [len(q['f']) for q in o]); uv = np.concatenate([q['uv'] for q in o])
    _, idx, bc, z = view(v, f, az=az, at=at, size=size, res=H, persp=3., ss=2, buffers=True); i = idx.ravel(); h = i >= 0; i = i[h]; b = bc.reshape(-1, 3)[h]; p = (v[f[i]] * b[..., None]).sum(1); u = (uv[f[i]] * b[..., None]).sum(1); im = np.full((len(idx.ravel()), 3), .30); im[h] = c(p, wh[i], u); im = im.reshape(H, 2, H, 2, 3).mean((1, 3)); x = (H - W) // 2; return Image.fromarray((np.clip(im[:, x:x + W], 0, 1) * 255).astype('u1'))
for a in sys.argv[4:]:
    t, x = a.split('=', 1); o = S.glb(x, tier) if x.endswith('.glb') else S.maps(x, tier); d = points(o); i, r, _ = ratio(d, 4); tb = table(d, i, r); ok = np.isfinite(r); T = cKDTree(d['p'][i][ok]); R = r[ok]; h = max(q['v'][:, 2].max() for q in o); sc = h / 1.95
    def base(p, w, u):
        c = np.zeros((len(p), 3))
        for k, q in enumerate(o): m = w == k; hh, ww = q['col'].shape[:2]; c[m] = q['col'][np.clip((u[m, 1] % 1) * hh, 0, hh - 1).astype(int), np.clip((u[m, 0] % 1) * ww, 0, ww - 1).astype(int)]
        return enc(c)
    def heat(p, w, u): e, j = T.query(p, workers=8); q = np.clip((R[j] - 1) / .25, -1, 1)[:, None]; c = np.where(q < 0, 1 + q * [.95, .75, .15], 1 - q * [.10, .60, .85]); return np.where(e[:, None] > .012 * sc, .45, c)
    at = (0, 0, .97 * sc); A, B = (shot(o, c, at, 1.95 * sc) for c in (base, heat)); im = Image.new('RGB', (W, 2 * H + 84), 'white'); im.paste(A, (0, 40)); im.paste(B, (0, H + 84)); g = ImageDraw.Draw(im); g.text((8, 8), t, fill='black', font=F); g.text((8, H + 48), f"{tb['all'][0]:+.0f} .. {tb['all'][1]:+.0f} %, dark clouds on {tb['below -12 %']:.0f} %", fill='black', font=F); cols.append(im); print(t, tb, flush=True)
o = Image.new('RGB', (sum(c.width + 6 for c in cols), cols[0].height), 'white'); x = 0
for c in cols: o.paste(c, (x, 0)); x += c.width + 6
o.save(out, quality=92)
