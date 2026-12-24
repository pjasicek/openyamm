"""Outline of the stand beside the sprite at 200 pixels: outline.py out.png [npz name]. Rows: sprite, model, both in black, overlay; prints the width of the clothed trunk and legs (arms and crossbow left out) at the same heights, as a share of the body height."""
import sys
from PIL import Image
from anim import *
from paint import paint
import rast
S = P.parent / 'mm8_m416_claude/references_native'; H = 200; Z = 3; W = 160; c = sys.argv[2] if len(sys.argv) > 2 else 'clips'; d = np.load(P / f'work/{c}.npz'); X = r.skin(d['Standing|R'][:1], d['Standing|p'][:1])[0]; I_, F_, COL = paint(r.g); V = X[I_]; pn = PT[I_][F_[:, 0]]; base = np.array([str(x).split('.')[0] for x in pn])
top = float(X[np.char.startswith(PT, 'Bandanna'), 2].max()); hh = [.86, .80, .74, .70, .67, .64, .61, .58, .54, .50, .46, .42, .36, .30, .24, .20, .16, .13]; tab = []; R1, R2, R3, R4 = [], [], [], []
u8 = lambda a: (np.clip(a, 0, 1) * 255).astype('u1')
for v, az in ((0, 0), (1, -45), (2, -90), (4, 180)):
    im = Image.open(S / f'm416sa{v}.png').convert('RGBA'); q = np.asarray(im).astype(float); a = q[..., 3] > 128; R, G_, B = q[..., 0], q[..., 1], q[..., 2]; teal = a & (G_ > R * 1.15) & (G_ > 30); y1 = np.nonzero(a.any(1))[0].max() + 1; y0 = np.nonzero(teal.sum(1) > 3)[0].min(); s = H / (y1 - y0); lo = np.nonzero(teal[y0 + int(.2 * (y1 - y0)):])[1]; cx = np.median(lo)
    w_ = W / s; box = (cx - w_ / 2, y0 - 12 / s, cx + w_ / 2, y1 + 4 / s); nat = im.transform((W * Z, (H + 16) * Z), Image.EXTENT, box, Image.NEAREST); na = np.asarray(nat)[..., 3] > 128; R1.append(np.asarray(Image.alpha_composite(Image.new('RGBA', nat.size, (150, 150, 150, 255)), nat).convert('RGB')))
    res = (H + 16) * Z; sc = (H + 16) / H * top; vc = V[np.unique(F_[pn == 'Vest'])].mean(0); at = [vc[0], vc[1], top * (1 + 12 / H) - sc / 2]; w = W / (H + 16)
    ren = lambda k, C: rast.view(V, F_[k], C, az, 0, at, sc, res, wh=w, ss=1 if C is not COL else 2, bg=(.59, .59, .59)); full = np.ones(len(F_), bool); R2.append(u8(ren(full, COL))); ma = lambda k: np.abs(ren(k, COL * 0) - .59).sum(-1) > .3; mo = ma(full); R3.append(np.concatenate([np.repeat(u8(1 - x[..., None] * 1.), 3, 2) for x in (na, mo)], 1)[::2, ::2]); ov = np.full(na.shape + (3,), 255, 'u1'); mm = mo[:na.shape[0], :na.shape[1]]; ov[na & mm] = (120, 120, 120); ov[na & ~mm] = (60, 90, 230); ov[~na & mm] = (230, 70, 50); R4.append(ov)
    if v in (0, 2, 4):
        body = ma(np.isin(base, ('Vest', 'Sash', 'Belt', 'Trousers', 'Cuff', 'Shoe', 'Midriff', 'Buckle', 'Head', 'Bandanna'))); tab.append((v, na, body))
pad = lambda rows: [np.pad(x, ((0, 0), (0, max(y.shape[1] for y in rows) - x.shape[1]), (0, 0)), constant_values=255) for x in rows]
Image.fromarray(np.concatenate(pad([np.concatenate(x, 1) for x in (R1, R2, R3, R4)]))).save(P / sys.argv[1])
def runs(m): e = np.diff(np.r_[0, m.astype(int), 0]); return [(int(a_), int(b_)) for a_, b_ in zip(np.nonzero(e == 1)[0], np.nonzero(e == -1)[0]) if b_ - a_ > 5]
for v, na, mo in tab:
    print('view', v, 'share of height: sprite pieces | model pieces, widths in % of the height')
    for h in hh: y = int((12 + (1 - h) * H) * Z); f = lambda m: ' '.join('%5.1f' % ((b - a) / Z / H * 100) for a, b in runs(m[y])); print('  %.2f  %-34s| %s' % (h, f(na), f(mo)))
