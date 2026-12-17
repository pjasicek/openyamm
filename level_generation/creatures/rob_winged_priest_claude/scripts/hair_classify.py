"""Classify the base's hair vertices from the dump (colour + position) and draw front/side/back scatter sheets.
Usage: python3 hair_classify.py <lod0_dump.npz> <out_prefix>"""
import sys, colorsys, json
import numpy as np
from PIL import Image, ImageDraw

d = np.load(sys.argv[1])
out = sys.argv[2]
co, col, wh, uv = d['co'], d['col'], d['wh'], d['uv']
n = len(co)
hsv = np.array([colorsys.rgb_to_hsv(*c) for c in col])
head = (wh > 0.3) & (co[:, 2] > 1.33)
print('head verts', head.sum(), 'uv range of head', uv[head].min(0), uv[head].max(0))
# print colour stats in a few regions
def stats(mask, name):
    if mask.sum() == 0:
        print(name, 'none'); return
    print(name, mask.sum(), 'hsv p10/50/90', np.percentile(hsv[mask], [10, 50, 90], axis=0).round(3).tolist())
top = head & (co[:, 2] > 1.53)
face = head & (co[:, 1] < -0.15) & (co[:, 2] < 1.47) & (co[:, 2] > 1.40) & (np.abs(co[:, 0] - 0.01) < 0.04)
back = head & (co[:, 1] > 0.0) & (co[:, 2] > 1.42)
stats(top, 'crown'); stats(face, 'face'); stats(back, 'back of head')
np.save(out + '_hsv.npy', hsv)


def sheet(label, path):
    S = 500
    img = Image.new('RGB', (S * 3, S), (90, 90, 100))
    dr = ImageDraw.Draw(img)
    c = np.array([0.01, -0.06, 1.46]); sc = S / 0.42
    views = [(0, 2, 1, -1), (1, 2, -1, 1), (0, 2, -1, 1)]  # front: x,z depth -y ; side: y,z ; back: -x
    for k, (a, b, flip, dsign) in enumerate(views):
        idx = np.where(head)[0]
        depth = co[idx, 1] * (1 if k == 0 else -1) if k != 1 else co[idx, 0]
        order = idx[np.argsort(-depth if k != 1 else depth)]
        for i in order:
            x = (co[i, a] - c[a]) * (flip if k == 2 else 1) * (-1 if k == 1 else 1)
            y = co[i, b] - c[b]
            px = S * k + S / 2 + x * sc; py = S / 2 - y * sc
            if label[i]:
                fill = (255, 40, 40)
            else:
                fill = tuple(int(v * 255) for v in col[i])
            dr.ellipse([px - 2, py - 2, px + 2, py + 2], fill=fill)
    img.save(path)


sheet(np.zeros(n, bool), out + '_colour.png')
# hair: brown hue 0.05-0.12, saturation > 0.35, value < 0.75; skin: higher value, lower saturation?
h, s, v = hsv[:, 0], hsv[:, 1], hsv[:, 2]
hair = head & (h > 0.04) & (h < 0.14) & (s > 0.42) & (v < 0.80)
stats(hair, 'hair guess')
sheet(hair, out + '_hair.png')
np.save(out + '_hair.npy', hair)
