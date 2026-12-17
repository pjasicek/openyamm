"""Neck region of tier C by part label (back, left, quarter-back, front), to find the torn pieces at the back of the
neck. Args: <npz with co/tri/lab (Blender frame)> <out png> [parts csv] [z0 z1] [hide csv]"""
import sys
import os
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import raster

d = np.load(sys.argv[1]); co, tri, lab = d['co'], d['tri'], d['lab']
parts = [int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else '1,5,20,21,22,23,24').split(',')]
z0, z1 = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (0.55, 1.0)
fl = lab[tri[:, 0]]
cen = co[tri].mean(1)
keep = np.isin(fl, parts) & (cen[:, 2] > z0) & (cen[:, 2] < z1) & (np.abs(cen[:, 0]) < 0.17)
T = tri[keep]; L = fl[keep]
COL = np.zeros((40, 3)); COL[:] = 150
for i, p in enumerate(parts): COL[p] = [(230, 160, 120), (120, 170, 230), (150, 220, 150), (230, 120, 200), (110, 220, 220), (240, 120, 120), (250, 220, 90), (170, 140, 240), (200, 200, 200)][i % 9]
g = np.c_[co[:, 0], co[:, 2], -co[:, 1]]          # Blender -> y-up, front -z
tiles = []
for yaw in (180, 90, 135, 0, -90):
    im = raster.render(g, T, None, yaw=yaw, size=700, pitch=-5, colors=COL[L],
                       frame=raster.fit_frame([g[np.unique(T)]], yaw, -5))
    ImageDraw.Draw(im).text((6, 6), f'yaw {yaw}', fill=(255, 255, 255))
    tiles.append(im)
leg = Image.new('RGB', (700, 700), (60, 60, 60)); dr = ImageDraw.Draw(leg)
for i, p in enumerate(parts):
    c = tuple(int(x) for x in COL[p])
    dr.rectangle([20, 20 + 30 * i, 45, 45 + 30 * i], fill=c); dr.text((55, 25 + 30 * i), f'part {p}', fill=(255, 255, 255))
tiles.append(leg)
out = Image.new('RGB', (700 * 3, 1400))
for i, im in enumerate(tiles):
    out.paste(im, ((i % 3) * 700, (i // 3) * 700))
out.save(sys.argv[2])
print('PLOT', sys.argv[2], int(keep.sum()))
