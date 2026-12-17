"""Print a sword GLB's materials, meshes (vertex bounds per primitive) and images; with an out dir, write its base
colour images as PNG and a UV-space rasterisation of each primitive's triangles coloured by their mean height (the
blade's long axis), to make a blade mask. Read only.

    sword_info.py <sword.glb> [out dir]"""
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'xeen_tiers_claude'))
import add_region as ar  # noqa: E402
import xeen_tiers as xt  # noqa: E402

doc, binary = xt.read(sys.argv[1])
out = Path(sys.argv[2]) if len(sys.argv) > 2 else None
for i, m in enumerate(doc['materials']):
    print('mat', i, m.get('name'), {k: v for k, v in m.items() if k not in ('name',)})
for i, img in enumerate(doc.get('images', [])):
    data = ar.image_bytes(doc, binary, i)
    im = Image.open(io.BytesIO(data))
    print('image', i, img.get('name'), img.get('mimeType'), im.size, im.mode)
    if out:
        out.mkdir(parents=True, exist_ok=True)
        im.save(out / f'image{i}.png')
for mi, mesh in enumerate(doc['meshes']):
    for pi, prim in enumerate(mesh['primitives']):
        pos = ar.accessor(doc, binary, prim['attributes']['POSITION'])
        print('mesh', mi, mesh.get('name'), 'prim', pi, 'material', prim.get('material'), 'verts', len(pos),
              'min', pos.min(0).round(3), 'max', pos.max(0).round(3), 'attrs', sorted(prim['attributes']))
        if out and 'TEXCOORD_0' in prim['attributes'] and 'indices' in prim:
            uv = ar.accessor(doc, binary, prim['attributes']['TEXCOORD_0'])
            idx = ar.accessor(doc, binary, prim['indices']).reshape(-1, 3)
            axis = int(np.argmax(pos.max(0) - pos.min(0)))
            lo, hi = pos[:, axis].min(), pos[:, axis].max()
            S = 1024
            im = Image.new('RGB', (S, S), (0, 0, 0))
            d = ImageDraw.Draw(im)
            for t in idx:
                h = (pos[t, axis].mean() - lo) / max(hi - lo, 1e-6)
                c = (int(255 * h), int(255 * (1 - h)), 80)
                d.polygon([(uv[k, 0] * S, uv[k, 1] * S) for k in t], fill=c)
            im.save(out / f'uv_mesh{mi}_prim{pi}_axis{axis}.png')
for ni, n in enumerate(doc['nodes']):
    print('node', ni, n.get('name'), 'mesh', n.get('mesh'), {k: n[k] for k in ('translation', 'rotation', 'scale') if k in n})
print('extensionsUsed', doc.get('extensionsUsed'))
