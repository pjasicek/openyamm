"""Orthographic point plots of work/step1_points.npz with a 5 cm grid (front x-z, side y-z, top x-y) via PIL.
Usage: grid_plots.py <out.png> [view] [xmin xmax ymin ymax] (view: front|side|top)"""
import sys, numpy as np
from PIL import Image, ImageDraw
d = np.load('work/step1_points.npz'); co = d['co']; piece = d['piece']
out, view = sys.argv[1], sys.argv[2]
a, b = {'front': (0, 2), 'side': (1, 2), 'top': (0, 1)}[view]
x0, x1, y0, y1 = map(float, sys.argv[3:7])
W = 1400; S = W / (x1 - x0); H = int((y1 - y0) * S)
im = Image.new('RGB', (W, H), (250, 250, 250)); dr = ImageDraw.Draw(im)
GRID=[]
def px(u, v): return (u - x0) * S, H - (v - y0) * S
m = (co[:, a] >= x0) & (co[:, a] <= x1) & (co[:, b] >= y0) & (co[:, b] <= y1)
if len(sys.argv) > 7:  # depth filter on the third axis
    c = 3 - a - b; m &= (co[:, c] >= float(sys.argv[7])) & (co[:, c] <= float(sys.argv[8]))
tri = d['tri']; c = 3 - a - b
lo3, hi3 = (float(sys.argv[7]), float(sys.argv[8])) if len(sys.argv) > 7 else (-9, 9)
cen = co[tri].mean(1)
keep = (cen[:, c] >= lo3) & (cen[:, c] <= hi3)
sign = -1 if view == 'side' else (1 if view == 'front' else -1)
order = np.argsort(sign * cen[keep][:, c])  # far first
depth = cen[keep][:, c]; dn = (depth - depth.min()) / max(np.ptp(depth), 1e-6)
for i in order:
    t3 = tri[keep][i]; pts = [px(*co[j][[a, b]]) for j in t3]
    g = int(80 + 150 * (dn[i] if sign < 0 else 1 - dn[i]))
    col = (g, g, g) if piece[t3[0]] == 0 else (min(255, g + 60), g // 2, g // 2)
    dr.polygon(pts, fill=col)
for g in np.arange(np.floor(x0 * 20) / 20, x1 + 1e-6, 0.05):
    u, _ = px(g, 0); major = abs(g * 10 - round(g * 10)) < 1e-6
    dr.line([(u, 0), (u, H)], fill=(0, 120, 255) if major else (150, 200, 255))
    if major: dr.text((u + 2, 2), f'{g:.1f}', fill=(0, 0, 200))
for g in np.arange(np.floor(y0 * 20) / 20, y1 + 1e-6, 0.05):
    _, v = px(0, g); major = abs(g * 10 - round(g * 10)) < 1e-6
    dr.line([(0, v), (W, v)], fill=(0, 120, 255) if major else (150, 200, 255))
    if major: dr.text((2, v + 2), f'{g:.1f}', fill=(0, 0, 200))
im.save(out)
