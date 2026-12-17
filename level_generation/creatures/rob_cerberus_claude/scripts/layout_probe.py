"""Does Hesper's Cerberus body use the hound's repacked UV layout (the one hh_hound_claude's Meshy body job painted)?
Rasterises UV coverage of the hound upload and of the Cerberus LOD0 body primitive and reports their IoU, plus how
much of the Cerberus' UV area lies inside the hound's charts, and the Cerberus triangles' UV-overlap share (the extra
heads sharing texels). Usage: layout_probe.py <hound upload glb> <cerberus glb>"""
import sys

import numpy as np
from PIL import Image, ImageDraw

from glb import Glb

N = 1024


def prims(path, only_first_mesh):
    g = Glb(path)
    out = []
    for mi, m in enumerate(g.doc['meshes']):
        for pi, p in enumerate(m['primitives']):
            a = p['attributes']
            if 'TEXCOORD_0' not in a:
                continue
            uv = g.accessor(a['TEXCOORD_0'])
            idx = g.accessor(p['indices']).reshape(-1, 3)
            out.append((m.get('name'), pi, uv, idx, g.accessor(a['POSITION'])))
        if only_first_mesh:
            break
    return out


def raster(uv, idx):
    img = Image.new('I', (N, N), 0)
    d = ImageDraw.Draw(img)
    cnt = np.zeros((N, N), np.int32)
    for t in idx:
        pts = [(float(uv[k, 0] * N), float(uv[k, 1] * N)) for k in t]
        one = Image.new('L', (N, N), 0)
        ImageDraw.Draw(one).polygon(pts, fill=1)
        cnt += np.asarray(one, np.int32)
    return cnt


hound = prims(sys.argv[1], False)
cerb = prims(sys.argv[2], True)
for name, pi, uv, idx, pos in hound:
    print('hound', name, pi, 'tris', len(idx), 'uv range', uv.min(0).round(3), uv.max(0).round(3))
for name, pi, uv, idx, pos in cerb:
    print('cerberus', name, pi, 'tris', len(idx), 'uv range', uv.min(0).round(3), uv.max(0).round(3),
          'pos y range', pos[:, 1].min().round(3), pos[:, 1].max().round(3))
h = max(hound, key=lambda x: len(x[3]))
c = max(cerb, key=lambda x: len(x[3]))
hc = raster(h[2], h[3])
cc = raster(c[2], c[3])
hm, cm = hc > 0, cc > 0
print('IoU', round((hm & cm).sum() / (hm | cm).sum(), 4), 'cerberus inside hound', round((hm & cm).sum() / cm.sum(), 4),
      'hound atlas', round(hm.mean(), 4), 'cerberus atlas', round(cm.mean(), 4))
print('cerberus texels covered more than once', round((cc > 1).sum() / cm.sum(), 4),
      'hound', round((hc > 1).sum() / hm.sum(), 4))
