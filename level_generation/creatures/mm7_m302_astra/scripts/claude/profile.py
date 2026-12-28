"""profile.py <glb> <out.jpg> [clip key sprite-frame ...]: front and back edge of the figure against the native side view, per height, in mm; laid over each other by the boots (rows under 9 %) and, second, where they overlap best"""
import os, sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent / 'tex')]
from texren import *
import stop_a as A
from stop_b import outline
from PIL import Image
import native
def mask(im, bg): return np.abs(np.asarray(im.convert('RGB'), 'i4') - np.array(bg)).max(2) > 6
GLB = Path(sys.argv[1]); clubs = [(P / 'export/mm7_m302_club_p.glb', 'Sword')]; g = Tex(GLB, 'm302_b1', clubs); nc = Tex(GLB, 'm302_b1', []); H, w = 900, 900; mg = np.array([255., 0, 255]); cells = []
V, N = g.pose(g.at('Standing', 0)); hi = nc.pose(nc.at('Standing', 0))[0][0][:, 1].max(); h = hi * (H + 40) / H
for i in (1, 2, 3):
    im = np.array(A.sprite(i, H, w, True)); a = mask(Image.fromarray(im), (196, 202, 206)); a[:26] = 0; cm = cam(-45 * i, 0, (0, (H / 2 + 4) / H * hi, 0), h); b = mask(g.shot('Standing', 0, cm, (w, H + 40), bg=mg), mg); d = {k: (a & np.roll(b, k, 1)).sum() / (a | np.roll(b, k, 1)).sum() for k in range(-150, 151, 2)}; k = max(d, key=d.get); bb = np.roll(b, k, 1); r = np.where(a.any(1))[0]; q = np.where(bb.any(1))[0]; y0, y1 = r[-1], q[-1]; mm = hi * 1000 / H; s = []
    for pc in (97, 94, 91, 88, 85, 82, 79, 76, 73, 70, 67, 64, 61, 58):
        u, v = y0 - int(H * pc / 100), y1 - int(H * pc / 100); xa, xb = np.where(a[u])[0], np.where(bb[v])[0]; s.append((pc, round((xb.max() - xa.max()) * mm), round((xb.min() - xa.min()) * mm)))
    f = [np.where(z[int(e - .05 * H):e].any(0))[0] for z, e in ((a, y0), (bb, y1))]; print(-45 * i, f'overlap {100 * d[k]:.1f} % | boots ours-native mm: back {round((f[1].min() - f[0].min()) * mm)} front {round((f[1].max() - f[0].max()) * mm)}'); print('   height   ' + ' '.join(f'{x[0]:4d}' for x in s)); print('   front mm ' + ' '.join(f'{x[1]:4d}' for x in s)); print('   back mm  ' + ' '.join(f'{x[2]:4d}' for x in s))
    im[np.roll(outline(g.shot('Standing', 0, cm, (w, H + 40), bg=mg), (255, 0, 255)), k, 1)] = (255, 40, 200); cells += [label(Image.fromarray(im), f'{-45 * i} overlap {100 * d[k]:.0f}'), label(g.shot('Standing', 0, cm, (w, H + 40)), f'{-45 * i}')]
sheet([cells], Path(sys.argv[2]))
