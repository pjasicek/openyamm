"""Head-fix lane: clay views of npz meshes with a metric grid (every 1 cm, labelled every 5 cm) for picking landmarks.
Usage: hf_grid_view.py <out png> <npz>[:r,g,b] [...] [--views front,left] [--res 800] [--span 0.3] [--centre x,y,z]"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hf_raster as HR  # noqa: E402

args = sys.argv[1:]
opts = {'--views': 'front,left', '--res': '800', '--span': '0.3', '--centre': '-0.007,1.45,0.0'}
for k in list(opts):
    if k in args:
        i = args.index(k)
        opts[k] = args[i + 1]
        del args[i:i + 2]
out, specs = args[0], args[1:]
items = []
for s in specs:
    path, _, c = s.partition(':')
    d = np.load(path, allow_pickle=True)
    it = {'P': d['P'], 'T': d['T'].astype(int), 'ds': True}
    if c:
        it['col'] = tuple(float(v) for v in c.split(','))
    items.append(it)
R, span = int(opts['--res']), float(opts['--span'])
C = [float(x) for x in opts['--centre'].split(',')]
tiles = []
for v in opts['--views'].split(','):
    im = Image.fromarray(HR.render(items, v, R, span, C))
    dr = ImageDraw.Draw(im)
    th = math.radians(HR.ANGLES[v])
    # horizontal axis in world: for front +x, for left (90) the axis is -z... use the rotation's first row
    ax = np.array([math.cos(th), 0, -math.sin(th)])
    hc = np.dot(C, ax)
    for k in range(-30, 31):
        val = k * 0.01
        # vertical lines: world coordinate along ax
        xp = ((val - hc) / span + 0.5) * R
        if 0 <= xp < R:
            dr.line([(xp, 0), (xp, R)], fill=(255, 255, 255) if k % 5 == 0 else (130, 130, 140), width=1)
            if k % 5 == 0:
                dr.text((xp + 2, R - 14), f'{val:+.2f}', fill=(255, 255, 0))
        yv = C[1] + val
        yp = (0.5 - (yv - C[1]) / span) * R
        if 0 <= yp < R:
            dr.line([(0, yp), (R, yp)], fill=(255, 255, 255) if round(yv * 100) % 5 == 0 else (130, 130, 140), width=1)
            if round(yv * 100) % 5 == 0:
                dr.text((2, yp + 1), f'{yv:.2f}', fill=(255, 255, 0))
    dr.text((6, 4), f'{v} (h axis {ax.round(2).tolist()})', fill=(255, 255, 0))
    tiles.append(im)
o = Image.new('RGB', (R * len(tiles), R))
for i, t in enumerate(tiles):
    o.paste(t, (i * R, 0))
o.save(out)
print('WROTE', out)
