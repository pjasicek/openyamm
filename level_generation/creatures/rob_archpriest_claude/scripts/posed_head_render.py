"""Diagnostic: render posed_head_dump.py's triangles (posed and rest) with the head base colour, front-on (Blender world:
front -y, up z), flat Lambert light, side by side, zoomed on the lower face. Args: <npz> <head basecolor> <out png>"""
import sys

import numpy as np
from PIL import Image

D = np.load(sys.argv[1])
tex = np.asarray(Image.open(sys.argv[2]).convert('RGB')).astype(np.float32) / 255
th, tw = tex.shape[:2]
RES = 600


def render(P, UV):
    nose = P.reshape(-1, 3)[np.argmin(P.reshape(-1, 3)[:, 1])]       # front-most point
    C = nose + np.array([0, 0, -0.01]); HALF = 0.06
    d = np.array([0, -1.0, 0]); r = np.array([1.0, 0, 0]); u = np.array([0, 0, 1.0])
    light = np.array([0.2, -0.8, 0.5]); light /= np.linalg.norm(light)
    img = np.full((RES, RES, 3), 0.25, np.float32); Z = np.full((RES, RES), -1e9)
    for k in range(len(P)):
        Q = P[k] - C; sx = (Q @ r / HALF + 1) * RES / 2; sy = (1 - Q @ u / HALF) * RES / 2; zz = Q @ d
        fn = np.cross(P[k, 1] - P[k, 0], P[k, 2] - P[k, 0]); fn /= np.linalg.norm(fn) + 1e-12
        x0, x1 = int(max(sx.min(), 0)), int(min(sx.max() + 1, RES - 1)); y0, y1 = int(max(sy.min(), 0)), int(min(sy.max() + 1, RES - 1))
        if x1 < x0 or y1 < y0: continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
        den = (sy[1] - sy[2]) * (sx[0] - sx[2]) + (sx[2] - sx[1]) * (sy[0] - sy[2])
        if abs(den) < 1e-12: continue
        l0 = ((sy[1] - sy[2]) * (xs - sx[2]) + (sx[2] - sx[1]) * (ys - sy[2])) / den
        l1 = ((sy[2] - sy[0]) * (xs - sx[2]) + (sx[0] - sx[2]) * (ys - sy[2])) / den
        l2 = 1 - l0 - l1; m = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
        z = l0 * zz[0] + l1 * zz[1] + l2 * zz[2]
        sub = Z[y0:y1 + 1, x0:x1 + 1]; w = m & (z > sub)
        if not w.any(): continue
        sub[w] = z[w]
        uu = l0[w] * UV[k, 0, 0] + l1[w] * UV[k, 1, 0] + l2[w] * UV[k, 2, 0]
        vv = l0[w] * UV[k, 0, 1] + l1[w] * UV[k, 1, 1] + l2[w] * UV[k, 2, 1]
        c = tex[np.clip(((1 - vv) * th).astype(int), 0, th - 1), np.clip((uu * tw).astype(int), 0, tw - 1)]
        img[y0:y1 + 1, x0:x1 + 1][w] = c * (0.55 + 0.45 * abs(fn @ light))
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))


a, b = render(D['pos'], D['uv']), render(D['rest'], D['uv'])
W = Image.new('RGB', (RES * 2, RES)); W.paste(a, (0, 0)); W.paste(b, (RES, 0)); W.save(sys.argv[3])
pos, rest = D['pos'].reshape(-1, 3), D['rest'].reshape(-1, 3)
print('POSEDRENDER', sys.argv[3])
