"""swordsheet.py <old.glb> <new.glb> <out.png>: levels 1 to 3 of the sabre old | new, textured: whole at the size the game shows (enlarged) from two sides, and the hilt from four"""
import sys, numpy as np; import gv; from gv import *; from skin import load; from PIL import Image, ImageDraw
old, new, out = sys.argv[1:4]; rows = []
class Sw(gv.View):
    def pose(s, *a):
        s.pr = [(acc(s.sd, s.sB, p['attributes']['POSITION']).astype(float) @ Cx, acc(s.sd, s.sB, p['attributes']['NORMAL']).astype(float) @ Cx, acc(s.sd, s.sB, p['attributes']['TEXCOORD_0']).astype(float), acc(s.sd, s.sB, p['indices']).reshape(-1, 3).astype(int), s.sd, s.sB, p['material']) for p in s.sm['primitives']]; X, N, U, F = s.pr[0][:4]; s.src = np.array([(0, k) for k in range(len(F))]); s.rev = np.zeros(len(F), bool); s.T = bvh.Tree(X, F)
for l in (1, 2, 3):
    im = []
    for g in (old, new):
        gv.S_ = g; v = Sw(l); q = v.sm['primitives'][0]; n = v.sd['accessors'][q['indices']]['count'] // 3; r = [v.draw(az=a, at=(-.12, 0, .22), size=.80, res=600, w=430) for a in (0, 90)] + [np.vstack([v.draw(az=a, el=e, at=(0, 0, -.01), size=.2, res=300) for a, e in z]) for z in (((0, 0), (90, 0)), ((180, 20), (45, -25)))]; r = Image.fromarray(np.hstack(r)); ImageDraw.Draw(r).text((5, 5), f"LOD{l} {'old' if g == old else 'new'} {n} triangles", fill='yellow'); im.append(np.asarray(r))
    rows.append(np.hstack(im))
Image.fromarray(np.vstack(rows)).save(out); print(out, rows[0].shape)
