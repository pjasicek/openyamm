"""heights.py <out.png> <z0> <z1> <px per cm> <sprite,sprite,...> [model az or clip:frame:az,...]: native bitmaps on a height ruler (metres per pixel from crown to sole of the standing front view), sole at 0, a line every 5 cm; behind them the model in Standing with its joints marked"""
import sys; from pathlib import Path; W = str(Path(__file__).resolve().parents[2] / 'work/claude') + '/'; ar = sys.argv[1:]; sys.argv = ['x', W + 'rig.npz', W + 'bill.npz', W + 'clips.npz', 'x']
import overlay as O; from kit import *; from PIL import Image, ImageDraw
z0, z1, q = float(ar[1]), float(ar[2]), int(ar[3]); x, m = O.sprite('7m452sa0'); g = (x[..., 1].astype(int) > x[..., 0] + 8) & (x[..., 1].astype(int) > x[..., 2] + 25) & m; top = np.nonzero(g.sum(1) > 4)[0][0]; k = O.crown / (len(x) - top); H = int((z1 - z0) * 100 * q); out = []
def ruler(im, t):
    d = ImageDraw.Draw(im)
    for i in range(int(np.ceil(z0 * 20)), int(z1 * 20) + 1): y = H - (i * 5 - z0 * 100) * q; d.line([(0, y), (im.size[0], y)], fill=(150, 150, 0) if i % 2 else (230, 200, 0)); d.text((2, y - 11), str(i * 5), fill=(255, 255, 0))
    d.text((4, 2), t, fill=(255, 255, 255)); return im
for n in ar[4].split(','):
    x, m = O.sprite(n); s = k * 100 * q; im = Image.new('RGB', (int(x.shape[1] * s), int(len(x) * s)), (70, 70, 70)); y = np.clip(x[..., :3].astype(int) * 1.5 + 12, 0, 255).astype('u1'); y[~m] = 70; im = Image.fromarray(y).resize(im.size, 0); c = Image.new('RGB', (im.size[0], H), (70, 70, 70)); c.paste(im, (0, H - im.size[1] + int(z0 * 100 * q))); out.append(ruler(c, n))
for az in (ar[5].split(',') if len(ar) > 5 else []):
    c_, f_, az = az.split(':') if ':' in az else ('Standing', 0, az); R_, P_ = [x_[int(f_)] for x_ in O.cl[c_]]; v_ = O.body.skin(R_, P_); js = O.body.i['Sword']; VV = np.vstack([v_, O.bill.v @ R_[js].T + P_[js]]); az = float(az); sz = 1.9; N = int(sz * 100 * q); im = fast.draw(VV, O.f, O.col, az, 0, [0, 0, sz / 2], sz, N, 1); im = Image.fromarray((im * 255).astype('u1')); d = ImageDraw.Draw(im); rr = fast.view_axes(az, 0)[0]
    for j in O.body.names:
        if j in [f'B_{s}_{b}' for s in 'LR' for b in ('UpperArm', 'Forearm', 'Hand', 'Thigh', 'Calf', 'Foot')]: w = P_[O.body.i[j]]; u, v = N / 2 + (w @ rr) * 100 * q, N - w[2] * 100 * q; d.ellipse([u - 4, v - 4, u + 4, v + 4], outline=(255, 0, 255), width=2)
    out.append(ruler(im.crop((int(N * .2), N - int(z1 * 100 * q), int(N * .8), N - int(z0 * 100 * q))), f'model {c_} {f_}'))
w = sum(o.size[0] for o in out) + 8 * len(out); z = Image.new('RGB', (w, H)); u = 0
for o in out: z.paste(o, (u, 0)); u += o.size[0] + 8
z.save(ar[0]); print('PICTURE', ar[0], z.size, 'm per pixel', round(k, 5))
