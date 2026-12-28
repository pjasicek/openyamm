"""The blow as a traced path: point of the cutlass (orange) and hand (blue) frame by frame from the front (the victim's side), the side and above, over the body at the hit. -> review/stopA/4_path.png"""
import json
import numpy as np, export, clips
from PIL import Image, ImageDraw
from rig import *
q = clips.clips()['Attack']; R, p = export.full('Attack', q); hit = 18; S = JI['Sword']; tip = p[:, S] + R[:, S, :, 1] * .604; hand = p[:, JI['RightHand']] ; parts, _ = body(); C = 620; K = 230; o = Image.new('RGB', (3 * C, C), (225, 227, 230)); d = ImageDraw.Draw(o)
V = [(((v - JX[j]) @ R[hit, j].T + p[hit, j]) if np.ndim(j) == 0 else np.zeros((0, 3)), f) for v, f, m, j, a in parts]
for i, (name, x, y, c) in enumerate((('front (as the victim sees it)', (0, 1), (2, 1), (0, 1.05)), ('from his right side', (1, -1), (2, 1), (.45, 1.05)), ('from above, he looks down the picture', (0, 1), (1, 1), (0, -.45)))):
    P_ = lambda a: np.stack([i * C + C / 2 + (a[..., x[0]] * x[1] - c[0]) * K, C / 2 - (a[..., y[0]] * y[1] - c[1]) * K], -1)
    for v, f in V:
        if len(v):
            z = P_(v)
            for t in f: d.polygon([tuple(z[k]) for k in t], fill=(176, 178, 182))
    for a, col, rgb in ((tip, 'tip', (215, 95, 20)), (hand, 'hand', (30, 90, 190))):
        z = P_(a[:31]); d.line([tuple(k) for k in z], fill=rgb, width=2)
        for n, k in enumerate(z):
            r = 7 if n == hit else 3; d.ellipse((k[0] - r, k[1] - r, k[0] + r, k[1] + r), fill=(200, 0, 0) if n == hit else rgb)
            if n % 3 == 0 and n < 25: d.text((k[0] + 6, k[1] - 11), str(n), fill=rgb)
    d.text((i * C + 8, 6), name + ('; numbers = frames at 30 a second, red = the hit (18); orange point, blue hand' if i == 0 else ''), fill=(0, 0, 0))
o.save(P / 'review/stopA/4_path.png'); print('ok')
