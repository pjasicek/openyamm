"""Head-fix lane: clay views of npz meshes (P, T; optional 'label' per triangle coloured) with hf_raster.
Usage: hf_npz_view.py <out png> <npz>[:r,g,b] [...] [--views front,q,left,back] [--res 500] [--span 0.3]
       [--centre x,y,z]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hf_raster as HR  # noqa: E402

args = sys.argv[1:]
opts = {'--views': 'front,q,left,back', '--res': '500', '--span': '0.3', '--centre': '-0.007,1.45,0.0'}
for k in list(opts):
    if k in args:
        i = args.index(k)
        opts[k] = args[i + 1]
        del args[i:i + 2]
out, specs = args[0], args[1:]
PAL = np.array([[120, 120, 120], [205, 180, 120], [220, 140, 120], [120, 170, 220], [150, 210, 120], [200, 120, 200],
                [230, 230, 120]], float)
items = []
for s in specs:
    path, _, c = s.partition(':')
    d = np.load(path, allow_pickle=True)
    it = {'P': d['P'], 'T': d['T'].astype(int), 'ds': True}
    if c:
        it['col'] = tuple(float(v) for v in c.split(','))
    elif 'label' in d.files:
        it['tcol'] = PAL[np.asarray(d['label']) % len(PAL)]
    items.append(it)
R = int(opts['--res'])
tiles = []
for v in opts['--views'].split(','):
    im = Image.fromarray(HR.render(items, v, R, float(opts['--span']),
                                   [float(x) for x in opts['--centre'].split(',')]))
    ImageDraw.Draw(im).text((6, 4), v, fill=(255, 255, 0))
    tiles.append(im)
o = Image.new('RGB', (R * len(tiles), R))
for i, t in enumerate(tiles):
    o.paste(t, (i * R, 0))
o.save(out)
print('WROTE', out)
