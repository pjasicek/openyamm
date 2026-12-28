"""Outline of the trunk laid over the native bitmaps at equal height: overlay.py <out.png> [--aa]. Yellow = mail, belt and skirt of the model alone, cyan = the whole model, red cross-lines = heights that are measured.
Prints per view and height the width of the trunk pieces of the model in mm; the native width is read off the ruler (10 mm ticks) because arms and beard hide the edges there."""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from pose import *
from rast import view
from native import sprite
from scipy import ndimage
from PIL import Image, ImageDraw
key = 'aa' if '--aa' in sys.argv else 'sa'; K = 1.0; H = 1400.6; Z = (900, 850, 800, 750, 700, 660, 620, 580, 540, 500, 450)
v = skin_pose(pose('Standing', 0)); x = np.c_[v[:, 0], -v[:, 1], v[:, 2] - v[:, 2].min()]; s = H / np.ptp(v[:, 2]); x *= s; nm = N[F[:, 0]]; trunk = np.isin(nm, 'Hauberk Belt Scales Mantle Apron Buckle'.split()); out = []
SH = dict(sa=(-12, 0, 0, 0, 0), aa=(0, 0, 0, 0, 0))[key]
for i, az in enumerate((0, -45, -90, -135, 180)):
    sp = sprite(f'{key}{i}', 0); px = H / 166; k = round(px * 3) / 3; a = np.asarray(sp.resize((round(sp.width * px), round(sp.height * px)), Image.NEAREST)); W0, H0 = 1500, 700; im = np.full((1500, W0, 3), 95, 'u1'); ox = (W0 - a.shape[1]) // 2; oy = 1450 - a.shape[0]; m = a[..., 3] > 0; im[oy:oy + a.shape[0], ox:ox + a.shape[1]][m] = np.clip((a[m][:, :3] / 255.) ** .6 * 255, 0, 255)
    pic = {}
    for n, q in (('all', np.ones(len(F), bool)), ('trunk', trunk)):
        o = view(x, F[q][:, ::-1], az=az, at=(0, 0, 700), size=1500, res=1500, ss=1, buffers=True)[1] >= 0; pic[n] = np.roll(o, 1450 - 750 - 700, 0)
    # equal place: the middle of helmet and head decides, by the best fit of the outline above 1050 mm
    nat = np.zeros((1500, W0), bool); nat[oy:oy + a.shape[0], ox:ox + a.shape[1]] = m; band = slice(1450 - 1330, 1450 - 1090); best = max(range(-260, 261, 4), key=lambda d: (np.roll(pic['all'], d, 1)[band] & nat[band]).sum() / (np.roll(pic['all'], d, 1)[band] | nat[band]).sum()); d_ = best
    for n, c in (('all', (0, 255, 255)), ('trunk', (255, 235, 0))): o = np.roll(pic[n], d_, 1); im[o & ~ndimage.binary_erosion(o, iterations=2)] = c
    I_ = Image.fromarray(im); D = ImageDraw.Draw(I_); row = []
    for z in Z:
        y = 1450 - z; q = np.flatnonzero(np.roll(pic['trunk'], d_, 1)[y]); row.append(f'{z}:{q[-1] - q[0] + 1 if len(q) else 0}')
        for t in range(0, W0, 10): D.line((t, y, t, y - (12 if t % 100 == 0 else 8 if t % 50 == 0 else 4)), fill=(255, 60, 60))
        D.line((0, y, W0, y), fill=(150, 60, 60), width=1) if z in (850, 750, 620, 500) else None
        for t in range(0, W0, 100): D.text((t + 2, y - 12), str(t), fill=(255, 160, 160))
    print(key, i, 'shift', d_, ' '.join(row)); c_ = np.flatnonzero(np.roll(pic['trunk'], d_, 1).any(0)); c_ = int(c_[0] + c_[-1]) // 2; out.append(I_.crop((c_ - 420, 1450 - 1000, c_ + 420, 1450 - 380)))
S = [int(c) for c in sys.argv[2]] if len(sys.argv) > 2 and sys.argv[2].isdigit() else range(5); n = Image.new('RGB', (840 * len(S), 620)); [n.paste(out[j], (q * 840, 0)) for q, j in enumerate(S)]; n.save(sys.argv[1])
