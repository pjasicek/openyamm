"""facegrid.py: old accepted head and the MPFB head in the same orthographic views with a 10 mm grid (labels mm), to pick landmarks."""
from geo import *
from oldlook import painter
from PIL import Image, ImageDraw
d = np.load(P / 'work/old/old.npz'); V, F = d['v'], d['f']; pt = painter(V, F, d['uv'], d['tex'] / 255.)
def g(im, cx, cz, size, flip=False):
    im = Image.fromarray((np.clip(im, 0, 1) * 255).astype('u1')); R = im.height; W = im.width; D = ImageDraw.Draw(im); s = R / size
    for t in range(-200, 2000, 10):
        x = W / 2 + (t / 1e3 - cx) * s * (1 if not flip else 1); y = R / 2 - (t / 1e3 - cz) * s; c = (90, 160, 90) if t % 50 else (255, 255, 0)
        if 0 <= x < W: D.line([(x, 0), (x, R)], fill=c); D.text((x + 1, 2), str(t), fill=(255, 255, 255))
        if 0 <= y < R: D.line([(0, y), (W, y)], fill=c); D.text((1, y), str(t), fill=(255, 255, 255))
    return np.asarray(im)
S, R = .28, 1300; o = []
for a, (cx, cy, cz), h in ((0, (0, 0, 1.575), 0), (90, (0, -.045, 1.575), -.045)): o.append(g(view(V, F, (.6, .6, .6), a, 0, (cx, cy, cz), S, R, paint=pt), h, cz, S))
Image.fromarray(np.concatenate(o, 1)).save(P / 'work/old/grid_old.png')
b = np.load(P / 'work/base.npz'); co = b['co'].astype(float); m = np.zeros(len(co), bool); m[b['g_body']] = 1; v, f = compact(co, [list(dict.fromkeys(q)) for q in b['faces'] if m[q].all()]); print('mpfb head', v[v[:, 2] > 1.75].min(0), v[:, 2].max()); f = tri(f); S = .32; z = 1.78; o = []
for a, (cx, cy, cz), h in ((0, (0, 0, z), 0), (90, (0, -.02, z), -.02)): o.append(g(view(v, f, (.6, .6, .6), a, 0, (cx, cy, cz), S, R), h, cz, S))
Image.fromarray(np.concatenate(o, 1)).save(P / 'work/old/grid_mpfb.png')
