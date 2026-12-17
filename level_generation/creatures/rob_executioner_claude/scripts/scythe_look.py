"""Scythe mesh look (no Blender): textured orthographic raster of a GLB mesh (first primitive) from the front (x-y)
and the side (z-y), plus the width profile of the haft along its length. Args: <glb> <basecolor png> <out png>"""
import sys, json, struct
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, __import__('os').path.dirname(__file__))
from glb_mesh import read_mesh


def raster(P, UV, T, tex, ax, size=900):
    a, b = P[:, ax[0]], P[:, 1]
    lo = np.array([a.min(), b.min()]); hi = np.array([a.max(), b.max()]); s = (size - 20) / (hi - lo).max()
    W = int((hi[0] - lo[0]) * s) + 20; H = int((hi[1] - lo[1]) * s) + 20
    img = np.full((H, W, 3), 60, np.uint8); z = np.full((H, W), -1e9)
    tx = np.asarray(tex.convert('RGB')); th, tw = tx.shape[:2]
    X = (a - lo[0]) * s + 10; Y = H - ((b - lo[1]) * s + 10); D = P[:, ax[1]] * ax[2]
    for t in T:
        x0, y0 = X[t], Y[t]
        mnx, mxx = int(max(np.floor(x0.min()), 0)), int(min(np.ceil(x0.max()), W - 1))
        mny, mxy = int(max(np.floor(y0.min()), 0)), int(min(np.ceil(y0.max()), H - 1))
        if mxx < mnx or mxy < mny: continue
        gx, gy = np.meshgrid(np.arange(mnx, mxx + 1) + .5, np.arange(mny, mxy + 1) + .5)
        d = (y0[1] - y0[2]) * (x0[0] - x0[2]) + (x0[2] - x0[1]) * (y0[0] - y0[2])
        if abs(d) < 1e-9: continue
        l0 = ((y0[1] - y0[2]) * (gx - x0[2]) + (x0[2] - x0[1]) * (gy - y0[2])) / d
        l1 = ((y0[2] - y0[0]) * (gx - x0[2]) + (x0[0] - x0[2]) * (gy - y0[2])) / d
        l2 = 1 - l0 - l1
        m = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
        if not m.any(): continue
        dz = l0 * D[t[0]] + l1 * D[t[1]] + l2 * D[t[2]]
        uv = l0[..., None] * UV[t[0]] + l1[..., None] * UV[t[1]] + l2[..., None] * UV[t[2]]
        yy, xx = gy[m].astype(int), gx[m].astype(int)
        keep = dz[m] > z[yy, xx]
        yy, xx = yy[keep], xx[keep]
        z[yy, xx] = dz[m][keep]
        u = np.clip((uv[m][keep, 0] * tw).astype(int), 0, tw - 1); v = np.clip((uv[m][keep, 1] * th).astype(int), 0, th - 1)
        img[yy, xx] = tx[v, u]
    return Image.fromarray(img)


if __name__ == '__main__':
    src, texp, out = sys.argv[1:4]
    P, N, UV, T = read_mesh(src)
    tex = Image.open(texp)
    f = raster(P, UV, T, tex, (0, 2, 1)); s = raster(P, UV, T, tex, (2, 0, -1))
    sheet = Image.new('RGB', (f.width + s.width + 10, max(f.height, s.height)), (30, 30, 30))
    sheet.paste(f, (0, 0)); sheet.paste(s, (f.width + 10, 0)); sheet.save(out)
    print('LOOK', out, 'bbox', np.round(P.min(0), 3).tolist(), np.round(P.max(0), 3).tolist(), 'tris', len(T))
