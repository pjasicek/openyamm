"""Outline of the model (Standing 0, with the club) over the sprite at equal height, front, quarter, side, back: blue only the model, red only the sprite, grey both; the sprite beside it. overlay.py <out.png>"""
import sys
from posed import *
d = dict(np.load(P / 'work/c/M440.npz')); v = pose(d, 'Standing', 0); cv, cf = club('Standing', 0); H = 900; rows = []
def sil(v, f, az, W, top, lo, k):
    n, f = normals(v, f); a = np.radians(az); q = np.c_[v[:, 0] * np.cos(a) + v[:, 2] * np.sin(a), v[:, 1]]; im = Image.new('L', (W, H + 40)); D = ImageDraw.Draw(im); [D.polygon([(W / 2 + x * k, 20 + (top - y) * k) for x, y in q[t]], fill=255) for t in f]; return im
for name, az in (('m440sa0', 0), ('m440sa1', 45), ('m440sa2', 90), ('m440sa4', 180)):
    W = 1300; top, lo = v[:, 1].max(), v[:, 1].min(); k = H / (top - lo); body = np.asarray(sil(v, d['f'], az, W, top, lo, k)) > 0; cl = np.asarray(sil(cv, cf, az, W, top, lo, k)) > 0; m = body | cl
    sp = sprite(name, H); s = np.zeros_like(m); rgb = np.full((H + 40, W, 3), 60, 'u1'); a = np.asarray(sp)
    # place across: best overlap
    best = max(range(-380, 381, 3), key=lambda o: (lambda x0: (body[20:20 + H, x0:x0 + a.shape[1]] & (a[..., 3] > 128)[:, :W - x0]).sum() if 0 <= x0 and x0 + a.shape[1] <= W else -1)((W - a.shape[1]) // 2 + o)); x0 = (W - a.shape[1]) // 2 + best; s[20:20 + H, x0:x0 + a.shape[1]] = a[..., 3] > 128; ok = s[20:20 + H, x0:x0 + a.shape[1]]; rgb[20:20 + H, x0:x0 + a.shape[1]][ok] = a[..., :3][ok]
    o = np.full((H + 40, W, 3), 235, 'u1'); o[m & s] = [150, 150, 150]; o[m & ~s] = [60, 110, 230]; o[s & ~m] = [225, 60, 50]; o[cl & m & s] = [120, 120, 120]; o[::int(k * 100)] = o[::int(k * 100)] // 2; rows.append(np.hstack([o, rgb]))
    wid = lambda q, y: (lambda x: x.max() - x.min() + 1 if len(x) else 0)(np.flatnonzero(q[20 + int(H * (1 - y))]))
    print(name, 'overlap %.3f' % ((m & s).sum() / (m | s).sum()), 'widths model/sprite by height:', ' '.join(f'{y:.2f}:{wid(m, y) / k:.0f}/{wid(s, y) / k:.0f}' for y in (.95, .9, .85, .8, .75, .7, .4, .3, .2, .1, .04)))
Image.fromarray(np.vstack([np.hstack(rows[:2]), np.hstack(rows[2:])])).save(sys.argv[1])
