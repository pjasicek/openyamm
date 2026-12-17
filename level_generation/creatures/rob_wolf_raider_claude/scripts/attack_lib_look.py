"""Softrender look at a source clip retargeted onto the rider (attack_lib), or at a solved npz clip: rider pale blue,
wolf grey, the scimitar a red strip; frames along a row, views down the rows, framed on the rider and blade.
Usage: python3 attack_lib_look.py <out png> lib:<src npz>:<clip> | npz:<clips npz> [frame ...]
Env VIEWS (comma list of front,right,left,quarter,top; default front,right,quarter), SIZE (default 260)."""
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rider_fk as F  # noqa: E402
import softrender as SR  # noqa: E402
import attack_lib as A  # noqa: E402
import scimitar_mesh as SM  # noqa: E402

N = HERE.parent
R = F.Rig()
OUT, SRC = sys.argv[1], sys.argv[2]
nf = R.nframes('AttackMelee')
FRAMES = [int(x) for x in sys.argv[3:]] or list(range(0, nf, 3))
DIRS = {'front': (0, -1, 0.15), 'right': (-1, 0, 0.1), 'left': (1, 0, 0.1), 'quarter': (-0.7, -0.7, 0.25),
        'top': (0.05, -0.2, 1)}
VIEWS = os.environ.get('VIEWS', 'front,right,quarter').split(',')
SIZE = int(os.environ.get('SIZE', '260'))
T = R.tris
rider_t = (R.group[T] == 3).all(1)
cols = np.where(rider_t[:, None], np.array([0.55, 0.68, 0.85]), np.array([0.75, 0.73, 0.70]))
if SRC.startswith('lib:'):
    _, npz, clip = SRC.split(':')
    src = A.Src(npz, clip, R)
else:
    C = np.load(SRC.split(':', 1)[1], allow_pickle=True)


def pose(f):
    wolf = R.wolf_pose('AttackMelee', f)
    basis = R.carry.copy()
    if SRC.startswith('lib:'):
        P = R.fk(wolf, basis)
        return A.apply_arm(R, wolf, P, basis, {b: src.rel(f / (nf - 1) * src.dur, b) for b in A.ARM})
    basis[R.rider] = C['basis_AttackMelee'][f]
    return R.fk(wolf, basis)


tiles = []
tips = []
for f in range(nf):
    M = pose(f)[R.i('Sword')]
    tips.append(SM.tip(M))
for f in FRAMES:
    P = pose(f)
    V = R.skin(P)
    M = P[R.i('Sword')]
    # the real scimitar mesh, as the engine places it on the Sword node
    VV = np.vstack([V, SM.posed(M)])
    n0 = len(V)
    st = np.vstack([SM.FACES + n0, SM.FACES[:, ::-1] + n0])
    TT = np.vstack([T, st])
    cc = np.vstack([cols, np.tile([0.9, 0.15, 0.15], (len(st), 1))])
    rid = np.nonzero(R.group == 3)[0]
    frame_pts = np.vstack([V[rid], np.array(tips), VV[n0:]])
    for vn in VIEWS:
        tmp = str(N / 'work' / f'_all_{vn}.png')
        SR.render(VV, TT, np.array(DIRS[vn], float), (0, 0, 1), tmp, colours=cc, size=SIZE, frame_pts=frame_pts,
                  margin=1.05, smooth=True)
        im = Image.open(tmp).convert('RGB')
        ImageDraw.Draw(im).text((4, 3), f'f{f} {f / R.fps:.2f}s {vn}', fill=(255, 255, 0))
        tiles.append((FRAMES.index(f), VIEWS.index(vn), im))
sheet = Image.new('RGB', (len(FRAMES) * SIZE, len(VIEWS) * SIZE))
for c, r, im in tiles:
    sheet.paste(im, (c * SIZE, r * SIZE))
sheet.save(OUT)
print(OUT)
