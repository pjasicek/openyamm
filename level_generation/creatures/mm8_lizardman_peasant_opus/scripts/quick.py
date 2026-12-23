"""quick.py <mesh npz> <out.png> [az=35,90] [n=9] [w=1.35] [h=2.1] tag[:lo-hi]...: film strips without Blender (painter's order, flat light), seconds, for pose checks only."""
import sys, numpy as np
from PIL import Image, ImageDraw
a = sys.argv[1:]; d = np.load(a[0]); kw = dict(x.split('=') for x in a[2:] if '=' in x); tags = [x for x in a[2:] if '=' not in x]; az = [float(x) for x in kw.get('az', '35,90').split(',')]; n = int(kw.get('n', 9)); W, H = float(kw.get('w', 1.35)), float(kw.get('h', 2.1)); F = d['f']; col = d['col'][F[:, 0]]; C = np.array(d['pal'] if 'pal' in d.files else [(.35, .5, .5), (.75, .3, .2), (.25, .4, .8)], 'f4')[:, :3]
s = min(2400 / (W * n), 2400 / (H * len(tags) * len(az)), 700); S = 2; im = Image.new('RGB', (round(W * n * s * S), round(H * len(tags) * len(az) * s * S)), (60, 66, 74)); dr = ImageDraw.Draw(im); L = np.array([-.4, -.7, .6]); L /= np.linalg.norm(L); r = 0
for tag in tags:
    tg, _, rg = tag.partition(':'); X = d[tg]; lo, hi = map(int, rg.split('-')) if rg else (0, len(X) - 1); fr = np.unique(np.linspace(lo, hi, n).round().astype(int))
    for z in az:
        q = np.radians(-z); M = np.array([[np.cos(q), -np.sin(q), 0], [np.sin(q), np.cos(q), 0], [0, 0, 1]]); y0 = (r + 1) * H * s * S - .08 * s * S
        for k, f in enumerate(fr):
            v = X[f] @ M.T; t = v[F]; N = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12; c = (C[col] * (.35 + .65 * np.clip(np.where(N[:, 1:2] < 0, N, -N) @ L, 0, 1))[:, None] * 255 * 1.2).clip(0, 255).astype(int)
            P2 = np.stack([(t[..., 0] + (k + .5) * W) * s * S, y0 - t[..., 2] * s * S], -1); vis = N[:, 1] < .05
            for i in np.argsort(-t[..., 1].mean(1)):
                if vis[i]: dr.polygon([tuple(p) for p in P2[i]], fill=tuple(c[i]))
            dr.text((k * W * s * S + 6, r * H * s * S + 6), f'{tg} {f}', fill='white')
        dr.line([(0, y0), (im.width, y0)], fill=(150, 150, 150)); r += 1
im.resize((im.width // S, im.height // S), Image.LANCZOS).save(a[1])
