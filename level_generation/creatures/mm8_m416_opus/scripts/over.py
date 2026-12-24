"""Mesh over the full-body masters: over.py mesh out [front,left,back] [side offset] ; half mix, silhouette in yellow. Master scale .0011456 m a pixel."""
import sys
from PIL import Image
from geo import *
a = sys.argv; m = Mesh()
for x in a[1].split(','): m.p |= Mesh.load(P / 'work' / (x + '.npz')).p
if 'body' in a[1].split(',') and len(a[1].split(',')) > 1: del m.p['Body']
k = .0011456; cells = []; FN = {'front': ('01_front', 509, 1514, 0), 'left': ('03_left', 480, 1511, 90), 'back': ('02_back', 513, 1497, 180)}
for n in (a[3] if len(a) > 3 else 'front,left').split(','):
    fn, cx, sole, A = FN[n]; im = Image.open(P / f'references_hd/{fn}.png').convert('RGBA'); im = np.asarray(Image.alpha_composite(Image.new('RGBA', im.size, (110, 110, 110, 255)), im).convert('RGB')) / 255.; H, Wd = im.shape[:2]; off = float(a[4]) if n == 'left' and len(a) > 4 else 0.
    dx = (Wd / 2 - cx) * k; at = (dx if A == 0 else -dx if A == 180 else 0, off + (dx if A == 90 else 0), (sole - H / 2) * k)
    o, idx, _, _ = m.view(A, 0, at, H * k, H, wh=Wd / H, ss=1, buffers=True); o = o[:, :Wd]; h = (idx >= 0)[:, :Wd]; e = np.zeros_like(h); e[1:-1, 1:-1] = h[1:-1, 1:-1] & ~(h[:-2, 1:-1] & h[2:, 1:-1] & h[1:-1, :-2] & h[1:-1, 2:]); mix = np.where(h[..., None], .5 * im[:, :o.shape[1]] + .5 * o, im[:, :o.shape[1]]); mix[e] = (1, 1, 0); cells += [mix]
sheet(cells, len(cells), P / a[2])
