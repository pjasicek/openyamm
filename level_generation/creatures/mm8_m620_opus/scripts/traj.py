"""Trajectory plot of both fists: front and side view, a dot per frame, the blow marked, plus the speed over time. gltf_venv.  traj.py <out.png> clip:blow_second ..."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}
F = ImageFont.load_default(15); rows = []
for spec in sys.argv[2:]:
    clip, b = spec.split(':'); b = round(float(b) * 30); R, p = c[clip + '|R'], c[clip + '|p']; im = Image.new('RGB', (1500, 560), (246, 246, 244)); d = ImageDraw.Draw(im); fist = {s: (p[:, ix[f'B_{s}_Finger31']] + p[:, ix[f'B_{s}_Finger32']]) / 2 for s in 'LR'}; col = {'L': (40, 100, 190), 'R': (200, 70, 30)}
    for v, (cx, title) in enumerate(((240, 'front (his right is left here)'), (740, 'from his right side (forward = right)'))):
        T = (lambda q: (cx + q[0] * 290, 500 - q[2] * 270)) if v == 0 else (lambda q: (cx - 40 - q[1] * 290, 500 - q[2] * 270))
        d.text((cx - 200, 8), f'{clip}: {title}', fill=(20, 20, 20), font=F); d.line((cx - 230, 500, cx + 230, 500), fill=(160, 160, 160), width=2)
        for f, sh in ((0, (205, 205, 205)), (b, (150, 150, 150))):
            for ch in (['B_Head', 'B_Neck', 'B_Spine2', 'B_Pelvis'], *[[f'B_{s}_UpperArm', f'B_{s}_Forearm', f'B_{s}_Hand'] for s in 'LR'], *[['B_Pelvis', f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', f'B_{s}_Toe0'] for s in 'LR']): d.line([T(p[f, ix[n]]) for n in ch], fill=sh, width=3)
        for s in 'LR':
            q = [T(x) for x in fist[s]]; d.line(q, fill=col[s], width=2)
            for i, (x, y) in enumerate(q):
                d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=col[s])
                if i % 5 == 0: d.text((x + 5, y - 8), str(i), fill=(90, 90, 90), font=ImageFont.load_default(11))
        x, y = T(fist['R' if np.ptp(fist['R'][:, 1]) > np.ptp(fist['L'][:, 1]) else 'L'][b]); d.ellipse((x - 9, y - 9, x + 9, y + 9), outline=(0, 0, 0), width=3)
    x0, y0, w, h = 1040, 480, 420, 400; d.text((x0, 8), 'fist speed m/s, forward reach m (thin)', fill=(20, 20, 20), font=F); n = len(R); d.line((x0, y0, x0 + w, y0), fill=(160, 160, 160)); d.line((x0 + b / (n - 1) * w, y0, x0 + b / (n - 1) * w, y0 - h), fill=(0, 0, 0))
    for s in 'LR':
        sp = np.linalg.norm(np.gradient(fist[s], axis=0), axis=1) * 30; fw = -(fist[s][:, 1] - p[0, 0, 1]); d.line([(x0 + i / (n - 1) * w, y0 - v / 12 * h) for i, v in enumerate(sp)], fill=col[s], width=3); d.line([(x0 + i / (n - 1) * w, y0 - max(v, 0) / 1.2 * h) for i, v in enumerate(fw)], fill=col[s], width=1); print(clip, s, f'peak speed {sp.max():.1f} m/s at f{sp.argmax()}, furthest forward {fw.max():.2f} m at f{fw.argmax()}, height there {fist[s][fw.argmax(), 2]:.2f}, x {fist[s][fw.argmax(), 0]:.2f}; blow f{b}: speed {sp[b]:.1f}, forward {fw[b]:.2f}')
    for i in range(0, n, 5): d.text((x0 + i / (n - 1) * w - 4, y0 + 5), str(i), fill=(90, 90, 90), font=ImageFont.load_default(11))
    rows.append(im)
o = Image.new('RGB', (1500, 560 * len(rows)));  [o.paste(r, (0, 560 * i)) for i, r in enumerate(rows)]; o.save(sys.argv[1]); print(sys.argv[1])
