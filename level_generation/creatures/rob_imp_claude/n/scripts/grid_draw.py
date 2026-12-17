"""Draw the metric grid (and markers) on grid_views.py renders. Args: <out stem> [step m]"""
import sys, json
import numpy as np
from PIL import Image, ImageDraw
stem = sys.argv[1]; step = float(sys.argv[2]) if len(sys.argv) > 2 else 0.1
m = json.load(open(stem + '_meta.json'))
C = np.array(m['centre']); S = m['size']; R = m['res']
outs = []
for name, v in m['views'].items():
    im = Image.open(f'{stem}_{name}.png').convert('RGB'); d = ImageDraw.Draw(im)
    r = np.array(v['right']); u = np.array(v['up'])

    def px(p):
        q = np.array(p) - C
        return (R / 2 + q @ r / S * R, R / 2 - q @ u / S * R)
    # grid along the world axes that the view shows
    ra = int(np.argmax(np.abs(r))); ua = int(np.argmax(np.abs(u)))
    lo_r, hi_r = C[ra] - S / 2, C[ra] + S / 2; lo_u, hi_u = C[ua] - S / 2, C[ua] + S / 2
    for g in np.arange(np.floor(lo_r / step) * step, hi_r, step):
        p0 = C.copy(); p0[ra] = g; x, _ = px(p0)
        major = abs(g / 0.5 - round(g / 0.5)) < 1e-6
        d.line([(x, 0), (x, R)], fill=(255, 80, 80) if major else (120, 60, 60), width=1)
        d.text((x + 2, 2), f'{g:.1f}', fill=(255, 200, 200))
    for g in np.arange(np.floor(lo_u / step) * step, hi_u, step):
        p0 = C.copy(); p0[ua] = g; _, y = px(p0)
        major = abs(g / 0.5 - round(g / 0.5)) < 1e-6
        d.line([(0, y), (R, y)], fill=(80, 80, 255) if major else (60, 60, 120), width=1)
        d.text((2, y + 2), f'{g:.1f}', fill=(200, 200, 255))
    for k, p in m['markers'].items():
        x, y = px(p)
        d.ellipse([x - 4, y - 4, x + 4, y + 4], outline=(255, 255, 0), width=2)
        d.text((x + 5, y - 5), k, fill=(255, 255, 0))
    d.text((R - 120, R - 20), f'{name} {"xyz"[ra]}/{"xyz"[ua]}', fill=(255, 255, 255))
    im.save(f'{stem}_{name}_grid.png'); outs.append(f'{stem}_{name}_grid.png')
print('DRAWN', outs)
