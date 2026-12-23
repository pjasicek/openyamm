"""Mesh over the full-body masters: over.py mesh out [front,left,back] ; half mix, silhouette line in yellow. Master scale .0011085 m a pixel, soles at row 1508."""
import sys
from PIL import Image
from geo import *
a = sys.argv; m = Mesh()
for x in a[1].split(','): m.p |= Mesh.load(P / 'work' / (x + '.npz')).p
k = .0011085; cells = []; FN = {'front': ('01_front', 512), 'left': ('03_left', None), 'back': ('02_back', 512)}
for n in (a[3] if len(a) > 3 else 'front,left').split(','):
    im = np.asarray(Image.open(P / f'references_hd/{FN[n][0]}.png').convert('RGB')) / 255.; H, Wd = im.shape[:2]; cx = FN[n][1] or Wd / 2
    A = {'front': 0, 'left': 90, 'back': 180}[n]; off = float(a[4]) if n == 'left' and len(a) > 4 else 0.; o, idx, _, _ = m.view(A, 0, (0, off, (1508 - H / 2) * k), H * k, H, wh=Wd / H, ss=1, buffers=True)
    o = o[:, :Wd]; h = (idx >= 0)[:, :Wd]; e = np.zeros_like(h); e[1:-1, 1:-1] = h[1:-1, 1:-1] & ~(h[:-2, 1:-1] & h[2:, 1:-1] & h[1:-1, :-2] & h[1:-1, 2:]); mix = np.where(h[..., None], .5 * im[:, :o.shape[1]] + .5 * o, im[:, :o.shape[1]]); mix[e] = (1, 1, 0); cells += [mix]
sheet(cells, len(cells), P / a[2])
