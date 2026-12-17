"""Zoomed back/side views of tier C's neck: body part 1 tan, helm 21 pink, pauldrons 22 cyan, thin part-1 faces
(min altitude / longest edge < THIN) red, open-boundary edges of part 1 yellow dots. Args: <npz> <out png> [THIN]
[drop json: face ids drawn hidden]"""
import sys
import os
import json
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import raster

d = np.load(sys.argv[1]); co, tri, lab = d['co'], d['tri'], d['lab']
THIN = float(sys.argv[3]) if len(sys.argv) > 3 else 0.12
drop = set(json.load(open(sys.argv[4]))) if len(sys.argv) > 4 else set()
fl = lab[tri[:, 0]]
P = co[tri]; cen = P.mean(1)
e = np.linalg.norm(P[:, [1, 2, 0]] - P, axis=2)
area = 0.5 * np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
ratio = 2 * area / e.max(1) / e.max(1)
keep = np.isin(fl, [1, 5, 20, 21, 22, 23]) & (cen[:, 2] > 0.64) & (cen[:, 2] < 0.9) & (np.abs(cen[:, 0]) < 0.2)
keep &= ~np.isin(np.arange(len(tri)), list(drop))
T = tri[keep]; L = fl[keep]; R = ratio[keep]
COL = np.zeros((40, 3)) + 150
COL[1] = (225, 175, 135); COL[21] = (220, 120, 200); COL[22] = (110, 210, 215); COL[23] = (240, 220, 90)
cols = COL[L].copy(); cols[(L == 1) & (R < THIN)] = (255, 40, 40)
g = np.c_[co[:, 0], co[:, 2], -co[:, 1]]
tiles = []
for yaw in (0, 45, 90, -45, -90, 180):
    fr = raster.fit_frame([g[np.unique(T)]], yaw, 0)
    fr = (fr[0], fr[1] + 0.05, 0.3)
    im = raster.render(g, T, None, yaw=yaw, size=800, colors=cols, frame=fr)
    ImageDraw.Draw(im).text((6, 6), f'yaw {yaw}', fill=(255, 255, 255))
    tiles.append(im)
out = Image.new('RGB', (2400, 1600))
for i, im in enumerate(tiles):
    out.paste(im, ((i % 3) * 800, (i // 3) * 800))
out.save(sys.argv[2])
print('PLOT', sys.argv[2], int(keep.sum()), 'thin', int(((L == 1) & (R < THIN)).sum()))
