"""H-73 silhouette sheet: black silhouettes (front, three-quarter, side) of each entry at its binding scale, on one
common ground and scale. Usage: silhouette_sheet.py <out.png> "label|body.glb|clip|scale|att.glb:node,..." ..."""
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import texview as T  # noqa: E402

out, specs = sys.argv[1], sys.argv[2:]
entries = []
for s in specs:
    label, body, clip, scale, atts = (s.split('|') + [''])[:5]
    parts = T.build(body, None, clip, 0.0, [a for a in atts.split(',') if a], float(scale) / 100)
    entries.append((label, parts))
H = max(max(p[0][:, 1].max() for p in parts) for _, parts in entries) * 1.08
size = 300
yaws = [0, 35, 90]
sheet = Image.new('RGB', (size * len(yaws), (size + 20) * len(entries)), 'white')
d = ImageDraw.Draw(sheet)
for r, (label, parts) in enumerate(entries):
    for c, yaw in enumerate(yaws):
        a = np.radians(yaw)
        R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
        cx = float(np.mean(np.concatenate([p[0] for p in parts]) @ R.T, 0)[0])
        tile = T.render(parts, yaw, size, zoom=[0, 0, 0, 0], silhouette=True) if False else None
        img = T.render([(p[0] - [0, 0, 0],) + p[1:] for p in parts], yaw, size,
                       zoom=None, silhouette=True, span=H, ground=0.0)
        sheet.paste(img, (c * size, r * (size + 20) + 20))
    d.text((4, r * (size + 20) + 4), label, fill=(0, 0, 0))
sheet.save(out)
print('SHEET', out)
