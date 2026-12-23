"""Row by row widths of the full-body masters and of a mesh (mm). silhouette.py [low|high] [front|left|back] -> runs of the outline at each height; both scaled to the same height (hair top to sole)."""
import sys
from PIL import Image
from geo import *
which = sys.argv[1] if len(sys.argv) > 1 else 'high'; sides = sys.argv[2:] or ['front', 'left']; m = Mesh()
if which == 'low': m = Mesh.load(P / 'work/low.npz')
else:
    for x in ('garments', 'skin', 'boots', 'hair', 'head'):
        for n, v in Mesh.load(P / 'work' / (x + '.npz')).p.items():
            if not (x == 'head' and n == 'Skin'): m.p[n] = v
F = {'front': ('01_front', 0), 'left': ('03_left', 90), 'back': ('02_back', 180), 'tq': ('00_three_quarter', -35)}; H = 1.669
def runs(row, k, c):
    x = np.flatnonzero(np.diff(np.r_[0, row.astype(int), 0])); return [(round((a - c) * k * 1000), round((b - c) * k * 1000)) for a, b in zip(x[::2], x[1::2]) if b - a > 3]
v, f, c = m.tris()
for s in sides:
    A = np.asarray(Image.open(P.parent / f'mm8_m464_claude/references_hd/{F[s][0]}.png').convert('RGBA'))[..., 3] > 128; y = np.flatnonzero(A.sum(1) > 4); y0, y1 = y[0], y[-1]; k = H / (y1 - y0 + 1); R = 1536
    _, idx, _, _ = view(v, f, (1, 1, 1), F[s][1], 0, (0, 0, H / 2), H, R, ss=1, buffers=True); B = idx >= 0; hd = A[y0:y0 + int(.12 / k)]; cx = np.flatnonzero(hd.any(0)); cm = (cx[0] + cx[-1]) / 2; hb = np.flatnonzero(B[:int(.12 / H * R)].any(0)); cb = (hb[0] + hb[-1]) / 2; print(s, 'master scale mm/px', k * 1000)
    for z in np.arange(1.52, .01, -.04): print(f'{z:.2f}', 'M', runs(A[int(y0 + (H - z) / k)], k, cm), '| mine', runs(B[int((H - z) / H * R)], H / R, cb))
