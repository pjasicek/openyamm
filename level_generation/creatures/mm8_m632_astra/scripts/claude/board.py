"""One region beside the native bitmap at the same scale: native frame, game mesh, detailed mesh in clay. board.py <out.png> <view 0..4,..> <z low> <z high> <middle x of the sprite mm from the picture's middle,..> <middle x model,..> [width factor]   (parallel view, Standing 0; one row per view)"""
import sys
from sculpt import *
from native import sprite
from PIL import ImageDraw
A = sys.argv[1:]; m = pose('Standing', 0); z0, z1 = float(A[2]), float(A[3]); S_ = z1 - z0; res = 760; us, um = ([float(x) for x in A[i].split(',')] for i in (4, 5)); d = np.load(P / 'work/claude/sculpt.npz')
low = np.vstack([skin_pose(m), bow @ m['Crossbow'][:3, :3].T + m['Crossbow'][:3, 3]]); fl = np.vstack([F, bf + len(V)]); hv = posed(m, d['v'].astype(float), d['prop'], d['idx'], d['share'].astype(float)); H = low[:, 2].max(); rows = []
hexc = lambda c: a([list(bytes.fromhex(x)) for x in c]) / 255.
SETS = [(low, fl, hexc(np.r_[colors, bc])), (hv, d['f'], hexc(d['cols'])[d['part']])]
for i, u, w in zip([int(x) for x in A[1].split(',')], us, um):
    s = sprite(f'sa{i}', 0); k = res / S_; q = H / s.height * k; im = Image.new('RGB', s.size, (110, 113, 116)); im.paste(s, (0, 0), s); im = im.resize((round(s.width * q), round(H * k)), Image.NEAREST); cx = im.width / 2 + u * k; c = im.crop((round(cx - res / 2), round((H - z1) * k), round(cx + res / 2), round((H - z1) * k) + res)); c = Image.fromarray(np.clip(np.asarray(c) * 1.6, 0, 255).astype('u1')); row = [np.asarray(c)]
    az = [0, -45, -90, -135, 180][i]; r = np.radians(az); right = a([cos(r), sin(r), 0])
    for v, f, col in SETS:
        l = col.mean(1, keepdims=True); g = np.repeat((.50 + .42 * (l - .42)).clip(.30, .72), 3, 1); v = v * [.001, -.001, .001]; f = f[:, ::-1]; at_ = a([w * cos(r), w * sin(r) * 1, (z0 + z1) / 2]) * [.001, .001, .001]; row.append((np.clip(portrait(v, f, g, az, 0, at_, S_ / 1000, res, ss=2, n=vnorm(v, f), persp=200), 0, 1) * 255).astype('u1'))
    rows.append(np.hstack(row))
o = Image.fromarray(np.vstack(rows)); t = ImageDraw.Draw(o)
for j, x in enumerate(('native bitmap', 'game mesh', 'detailed mesh')): t.text((8 + j * res, 6), x, fill=(255, 255, 0))
o.save(A[0])
