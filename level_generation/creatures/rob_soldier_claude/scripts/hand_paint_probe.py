"""Hand texels of a tier: mean colour in the Meshy paint, the graded paint and the final base colour, and the share of
them in each region-mask channel (is a red hand the paint or a region ramp?). Usage: hand_paint_probe.py <tier>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
t = sys.argv[1]
lay = np.load(HERE / 'work' / 'uv_rob1.npz')
d0 = np.load(HERE / 'work' / 'lod0_before.npz')
jn = [str(x) for x in d0['joint_names']]
wsum = np.zeros((len(d0['tri']), len(jn)))
for c in range(3):
    v = d0['tri'][:, c]
    for k in range(4):
        np.add.at(wsum, (np.arange(len(v)), d0['joints'][v, k]), d0['weights'][v, k])
dom = np.array([jn[j] for j in wsum.argmax(1)])
hand_tri = np.array(['Hand' in d or 'Finger' in d for d in dom])
r = np.load(HERE / 'work' / 'raster2048.npz')
tri = r['tri_id']
hand = (tri >= 0) & hand_tri[np.maximum(tri, 0)]
print('hand texels', int(hand.sum()))
for name in (f'rob_{t}_raw_graded.png', f'rob_{t}_final_basecolor.png'):
    im = np.asarray(Image.open(HERE / 'textures' / name).convert('RGB').resize((2048, 2048))).astype(float)
    px = im[hand]
    red = ((px[:, 0] > 1.6 * px[:, 1]) & (px[:, 0] > 120)).mean()
    print(name, 'mean', px.mean(0).round(1).tolist(), 'red share %.2f' % red)
mask = np.asarray(Image.open(HERE / 'textures' / f'rob_{t}_region_mask.png').convert('RGBA').resize((2048, 2048),
                                                                                                    Image.NEAREST))
for c in range(4):
    print('mask channel', c, 'share %.3f' % (mask[..., c][hand] > 32).mean())
