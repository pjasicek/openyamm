from geo import *
import sys
m = Mesh.load(P / 'work/body.npz'); v, f, c = m.p['Body']; t = tri(f); T = Tree(v, t)
im = view(v, t, az=0, at=(0, -.1, 1.62), size=.36, res=1100, ss=1); im2 = view(v, t, az=90, at=(0, -.1, 1.62), size=.36, res=1100, ss=1)
from PIL import Image, ImageDraw
o = Image.fromarray((np.hstack([im, im2]) * 255).astype('u1')); D_ = ImageDraw.Draw(o); n = vnorm(v, t); E = edges(f); s = 1100 / .36
vis = T.ray(np.c_[v[:, 0], np.full(len(v), -1.), v[:, 2]], (0, 1, 0), 3)[0] > (v[:, 1] + 1 - .004)
for a, b in E[(v[E[:, 0], 2] > 1.42) & vis[E].all(1)]: D_.line([(550 + v[a, 0] * s, 550 - (v[a, 2] - 1.62) * s), (550 + v[b, 0] * s, 550 - (v[b, 2] - 1.62) * s)], fill=(255, 220, 90))
for k in range(-12, 13): z = 1.62 + k * .02; y = 550 - k * .02 * s; D_.text((2, y), f'{z:.2f}', fill=(255, 255, 255)); D_.line([(0, y), (12, y)], fill=(255, 255, 255)); D_.text((1100 + 550 + k * .02 * s, 2), f'{-.1 + k * .02:.2f}'[:5], fill=(255, 255, 255)); D_.text((550 + k * .02 * s, 1085), f'{k * .02:.2f}', fill=(255, 255, 255))
o.save(P / 'work/film/cage.png')
