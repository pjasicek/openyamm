"""Paths of both hands on the mesh, a dot per frame, from the front and the side: trace.py <out.png> <clip:impact time> ...; the blow is ringed. The figure
stands behind the path at the blow. Dot colour runs dark to bright with time, the number is the frame."""
import sys, math, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = dict(np.load(P / 'work/clips.npz')); NM = [str(x) for x in g['names']]; S = 620; SZ = 2.9; AT = np.array([0, -.35, 1.05]); rows = []
for spec in sys.argv[2:]:
    cl, t = spec.split(':'); f0 = round(float(t) * 30); ims = []
    for vw, r, u in (('0/0', np.array([1., 0, 0]), np.array([0, 0, 1.])), ('90/0', np.array([0, 1., 0]), np.array([0, 0, 1.]))):
        o = P / f'review/tmp_trace_{cl}.png'; subprocess.run([sys.executable, str(P / 'scripts/strip.py'), str(o), f'{cl}:{f0 / 30}:{vw}:{AT[0]},{AT[1]},{AT[2]}:{SZ}', f'res={S}', 'cols=1'], check=True, stdout=subprocess.DEVNULL); im = Image.open(o).convert('RGB'); im = Image.blend(im, Image.new('RGB', im.size, (107, 112, 117)), .45); o.unlink(); d = ImageDraw.Draw(im)
        for s, col in (('Left', (255, 90, 40)), ('Right', (60, 170, 255))):
            p = c[cl + '|p'][:, NM.index(f'Socket_Palm_{s}')]; q = np.c_[(p - AT) @ r, -(p - AT) @ u] / SZ * S + S / 2; d.line([tuple(x) for x in q], fill=tuple(int(x * .6) for x in col), width=1)
            for i, x in enumerate(q):
                k = .35 + .65 * i / (len(q) - 1); d.ellipse([x[0] - 3, x[1] - 3, x[0] + 3, x[1] + 3], fill=tuple(int(v * k) for v in col))
                if i % 5 == 0: d.text((x[0] + 5, x[1] - 5), str(i), fill=(235, 235, 235))
            x = q[f0]; d.ellipse([x[0] - 9, x[1] - 9, x[0] + 9, x[1] + 9], outline=(255, 255, 0), width=2)
        d.text((8, 8), f'{cl} {"front" if vw[0] == "0" else "his left side"}  left hand orange, right hand blue, ring = blow at {f0 / 30:.2f} s', fill=(255, 255, 255)); ims.append(np.array(im))
    sp = Image.new('RGB', (S, S), (24, 26, 28)); d = ImageDraw.Draw(sp); T = len(c[cl + '|p']); d.text((8, 8), 'hand speed m/s', fill=(255, 255, 255)); ym = 14
    for v in range(0, 15, 2): y = S - 40 - v / ym * (S - 90); d.line([(40, y), (S - 10, y)], fill=(50, 54, 58)); d.text((10, y - 6), str(v), fill=(170, 170, 170))
    for s, col in (('Left', (255, 90, 40)), ('Right', (60, 170, 255))): v = np.linalg.norm(np.diff(c[cl + '|p'][:, NM.index(f'Socket_Palm_{s}')], axis=0), axis=1) * 30; d.line([(40 + (i + .5) / T * (S - 50), S - 40 - x / ym * (S - 90)) for i, x in enumerate(v)], fill=col, width=2)
    x = 40 + f0 / T * (S - 50); d.line([(x, 40), (x, S - 40)], fill=(255, 255, 0)); d.text((x + 4, 30), f'blow {f0 / 30:.2f}', fill=(255, 255, 0)); ims.append(np.array(sp)); rows.append(np.concatenate(ims, 1))
Image.fromarray(np.concatenate(rows)).save(sys.argv[1]); print('TRACE', sys.argv[1])
