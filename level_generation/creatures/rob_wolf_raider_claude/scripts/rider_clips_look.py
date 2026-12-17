"""Offline look at the solved rider clips (work/rider_clips_v2.npz on the dump's wolf poses), softrender: rider pale
blue, wolf grey, the scimitar as a red strip. Usage: python3 rider_clips_look.py <out png> <clip@frame> [...]
Env VIEWS=side (left, right) | all (front, left, right, top, default) | death (left, right, top, back)."""
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rider_fk as F  # noqa: E402
import softrender as SR  # noqa: E402

N = HERE.parent
R = F.Rig()
C = np.load(N / 'work' / 'rider_clips_v2.npz', allow_pickle=True)
OUT = sys.argv[1]
POSES = [(a.split('@')[0], int(a.split('@')[1])) for a in sys.argv[2:]]
VIEWS = {'all': [('front', (0, -1, 0.15)), ('left', (1, 0, 0.1)), ('right', (-1, 0, 0.1)), ('top', (0.05, -0.2, 1))],
         'side': [('left', (1, 0, 0.1)), ('right', (-1, 0, 0.1))],
         'death': [('left', (1, 0, 0.15)), ('right', (-1, 0, 0.15)), ('top', (0.05, -0.2, 1)), ('back', (0, 1, 0.3))]
         }[os.environ.get('VIEWS', 'all')]
SIZE = int(os.environ.get('SIZE', '400'))
T = R.tris
rider_t = (R.group[T] == 3).all(1)
cols = np.where(rider_t[:, None], np.array([0.55, 0.68, 0.85]), np.array([0.75, 0.73, 0.70]))
FR = os.environ.get('FRAME', 'all')
tiles = []
for clip, f in POSES:
    basis = R.carry.copy()
    basis[R.rider] = C['basis_' + clip][f]
    wolf = R.wolf_pose(clip, f)
    P = R.fk(wolf, basis)
    V = R.skin(P)
    # the scimitar: a thin strip along the Sword joint's +Y, 2 triangles per segment
    M = P[R.i('Sword')]
    ys = np.linspace(-0.27, 2.48, 12)
    a = (M[:3, :3] @ np.c_[np.zeros(12), ys, np.zeros(12)].T).T + M[:3, 3]
    b = (M[:3, :3] @ np.c_[np.full(12, 0.06), ys, np.zeros(12)].T).T + M[:3, 3]
    VV = np.vstack([V, a, b])
    n0 = len(V)
    st = []
    for k in range(11):
        st += [(n0 + k, n0 + k + 1, n0 + 12 + k), (n0 + k + 1, n0 + 12 + k + 1, n0 + 12 + k)]
        st += [(n0 + k, n0 + 12 + k, n0 + k + 1), (n0 + k + 1, n0 + 12 + k, n0 + 12 + k + 1)]
    TT = np.vstack([T, np.array(st)])
    cc = np.vstack([cols, np.tile([0.9, 0.15, 0.15], (len(st), 1))])
    frame_pts = VV if FR == 'all' else VV[np.r_[np.nonzero(R.group == 3)[0], np.arange(n0, len(VV))]]
    for vn, d in VIEWS:
        tmp = str(N / 'work' / f'_rcl_{vn}.png')
        SR.render(VV, TT, np.array(d, float), (0, 0, 1), tmp, colours=cc, size=SIZE, frame_pts=frame_pts,
                  margin=1.1, smooth=True)
        im = Image.open(tmp).convert('RGB')
        # floor line: z = 0 marker
        ImageDraw.Draw(im).text((4, 3), f'{clip} f{f} ({f / R.fps:.2f}s) {vn}', fill=(255, 255, 0))
        tiles.append(im)
cols_n = len(VIEWS)
sheet = Image.new('RGB', (cols_n * SIZE, len(POSES) * SIZE))
for k, im in enumerate(tiles):
    r, c = divmod(k, cols_n)
    sheet.paste(im, (c * SIZE, r * SIZE))
sheet.save(OUT)
print(OUT)
