"""Clips in clay: strip.py out.png clip [views=side,front] [f=0,3,6 or every=3] [in=clips.npz] [h=420] [low] [c=box]. One row per view (8 pictures per row at most, then a new row)."""
import sys
from concurrent.futures import ThreadPoolExecutor
import posed
from posed import *
a_ = dict(a.split('=', 1) for a in sys.argv[2:] if '=' in a); D = np.load(a_.get('in', P / 'work/clips.npz')); nm = sys.argv[2]; R, p = D[nm + '|R'], D[nm + '|p']; n = len(R)
F = [int(x) for x in a_['f'].split(',')] if 'f' in a_ else list(range(0, n, int(a_.get('every', 3)))); H = int(a_.get('h', 420)); box = tuple(map(float, a_.get('box', '-0.85,0.85,-0.05,2.15').split(',')))
v = skin(R[F], p[F]); v[..., :2] -= 0 if 'room' in sys.argv else p[F][:, None, 0, :2] * [1, 1]; rows = []; from PIL import Image, ImageDraw
shot.DIR['side'] = shot.DIR['right']
def one(k): x, d, f = k; im = shot.small(shot.view([(x, FC, MATS)], shot.DIR[d], h=H * 2, ao=int(a_.get('ao', 4)), box=box)); im = Image.fromarray(np.asarray(im)) if not isinstance(im, Image.Image) else im; ImageDraw.Draw(im).text((4, 2), f'{f} {f / 30:.2f}s', fill=(255, 255, 0)); return im
with ThreadPoolExecutor(4) as ex:
    for d in a_.get('views', 'side,front').split(','):
        ims = list(ex.map(one, [(x, d, f) for x, f in zip(v, F)])); per = int(a_.get('per', 8)); rows += [shot.hcat([np.asarray(i) for i in ims[j:j + per]], 2) for j in range(0, len(ims), per)]
shot.save(shot.vcat(rows), sys.argv[1])
