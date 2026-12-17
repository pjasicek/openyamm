"""Quick offline look (softrender) at a check GLB in some poses, framed on a set of joints' vertices.
Usage: python3 look_pose.py <glb> <out png> <frame joints comma list|all> <clip@t> [<clip@t> ...]
Views per pose: front, left, right, top (rider parts pale blue, wolf grey; back faces red)."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
N = HERE.parent
sys.path.insert(0, str(N.parents[0] / 'claude_shared' / 'floor'))
sys.path.insert(0, str(HERE))
from glb_pose import Glb, Model  # noqa: E402
import softrender as SR  # noqa: E402

GLB, OUT, FJ = sys.argv[1], sys.argv[2], sys.argv[3]
POSES = [(a.split('@')[0], float(a.split('@')[1])) for a in sys.argv[4:]]
g = Glb(GLB)
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
SK = [p for p in m.primitives if p['skinned']][0]
T = SK['triangles']
JN = np.array([names[j] for j in m.joints])
dom = JN[SK['joints'][np.arange(len(SK['positions'])), SK['weights'].argmax(1)]]
rider_t = np.char.startswith(dom.astype(str), 'B_')[T].all(1)
cols = np.where(rider_t[:, None], np.array([0.55, 0.68, 0.85]), np.array([0.75, 0.73, 0.70]))
import os  # noqa: E402
HIDE_RIDER = os.environ.get('HIDE_RIDER') == '1'
MARGIN = float(os.environ.get('MARGIN', '1.3'))
rigid35 = (dom == 'Bone35') & (SK['weights'].max(1) > 0.999)
cols[rigid35[T].all(1) & ~rider_t] = np.array([0.95, 0.55, 0.15])   # the saddle horn (rigid on Bone35): orange
VIEWS_ENV = os.environ.get('VIEWS')
if HIDE_RIDER:
    T = T[~rider_t]
    cols = cols[~rider_t]
# HORN=1: frame on the saddle horn (vertices rigid on Bone35 that are not on the wolf body's welded component)
sel = np.ones(len(dom), bool) if FJ == 'all' else np.isin(dom, FJ.split(','))
VIEWS = [('front', (0, -1, 0.15)), ('left', (1, 0, 0.1)), ('right', (-1, 0, 0.1)), ('top', (0.05, -0.2, 1))]
if VIEWS_ENV == 'horn':
    VIEWS = [('fl_high', (0.7, -0.7, 0.6)), ('left', (1, 0, 0.25)), ('right', (-1, 0, 0.25)), ('fr_high', (-0.7, -0.7, 0.6))]
tiles = []
for clip, t in POSES:
    P = m.skinned_positions(m.world(m.sample(clip, t)))[0][0]
    P = np.c_[P[:, 0], -P[:, 2], P[:, 1]]
    for vn, d in VIEWS:
        fn = Path('/tmp') if False else None
        tmp = str(N / 'work' / f'_look_{vn}.png')
        SR.render(P, T, np.array(d, float), (0, 0, 1), tmp, colours=cols, size=400, frame_pts=P[sel], margin=MARGIN,
                  smooth=True)
        im = Image.open(tmp).convert('RGB')
        ImageDraw.Draw(im).text((4, 3), f'{clip}@{t} {vn}', fill=(255, 255, 0))
        tiles.append(im)
cols_n = len(VIEWS)
rows = len(POSES)
sheet = Image.new('RGB', (cols_n * 400, rows * 400))
for k, im in enumerate(tiles):
    r, c = divmod(k, cols_n)
    sheet.paste(im, (c * 400, r * 400))
sheet.save(OUT)
print(OUT)
