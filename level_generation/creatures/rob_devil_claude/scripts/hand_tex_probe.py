"""Crops of the right hand's charts in the body textures (basecolor, ORM AO channel), faces near the old whip handle
marked. Args: <out png>"""
import sys, json
import numpy as np
from PIL import Image, ImageDraw
D = np.load('work/uv_v1_uv.npz'); f = json.load(open('work/fist.json'))
co = D['co']; tri = D['tri']; UV = D['UV']; hand = D['hand']; whip = D['whip']
# blend coords (z up, front -y): fist.json is glTF (y up): blend = (x, -z, y)
g = np.array(f['grip_centre']); gb = np.array([g[0], -g[2], g[1]])
cen = co[tri].mean(1)
sel = (hand == 1) & (cen[:, 0] < 0) & (whip == 0)
near = sel & (np.linalg.norm(cen - gb, axis=1) < 0.06)
bc = Image.open('textures/dv_basecolor.png').convert('RGB'); orm = Image.open('textures/dv_metal_rough_1k.png').convert('RGB')
S = bc.size[0]
uv = UV[sel].reshape(-1, 2); u0, v0 = uv.min(0); u1, v1 = uv.max(0)
box = (int(u0 * S) - 4, int((1 - v1) * S) - 4, int(u1 * S) + 4, int((1 - v0) * S) + 4)
a = bc.crop(box); o = orm.resize((S, S)).crop(box).split()[0].convert('RGB')
for im in (a, o):
    d = ImageDraw.Draw(im)
    for t in UV[near]:
        d.polygon([(float(x * S - box[0]), float((1 - y) * S - box[1])) for x, y in t], outline=(0, 255, 0))
w, h = a.size; k = max(1, 600 // max(w, h))
out = Image.new('RGB', (w * k * 2 + 10, h * k)); out.paste(a.resize((w * k, h * k)), (0, 0)); out.paste(o.resize((w * k, h * k)), (w * k + 10, 0))
out.save(sys.argv[1]); print('PROBE', box, 'near faces', int(near.sum()), 'hand faces', int(sel.sum()))
