"""Stick figures of donor clips (work/donors): sticks.py out.png key... ; per clip a front and a side row, 12 frames."""
import sys, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; out, *keys = sys.argv[1:]; N, H = 13, 190; im = Image.new('RGB', (N * 170 + 90, 2 * H * len(keys)), (30, 32, 36)); d = ImageDraw.Draw(im)
for r, k in enumerate(keys):
    g = np.load(P / f'work/donors/{k}.npz'); nm = [str(x) for x in g['names']]; p = g['p']; par = g['parent']; s = (H - 25) / np.ptp(g['p0'][:, 2]) ; flip = -1 if k.startswith('h_') else 1; hi = next(i for i, n in enumerate(nm) if 'Pelvis' in n or 'Hips' in n or n == 'Bip01 Spine' and not any('Pelvis' in m for m in nm)); d.text((4, r * 2 * H + 4), f'{k}\n{g["t"][-1]:.2f} s', fill=(255, 255, 90)); skip = [i for i, n in enumerate(nm) if n[0] in 'xXY' or any(x in n for x in ('Finger1', 'Finger2', 'Finger3', 'Finger4', 'Hair', 'hair', 'pony', 'Pony', 'Bone', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky', 'Armour', 'Eye', 'Jaw', 'Scene', 'Motion', 'bang'))]
    for c in range(N):
        f = round(c * (len(p) - 1) / (N - 1)); x0 = p[0, hi]
        for v in (0, 1):
            ox, oy = 90 + c * 170 + 85, (r * 2 + v + 1) * H - 8; q = p[f] * [flip, flip, 1]; b = x0 * [flip, flip, 1]; u = (q[:, 0] - b[0]) if v == 0 else (q[:, 1] - b[1]); X = ox + u * s; Y = oy - q[:, 2] * s
            for i, n in enumerate(nm):
                if i in skip or par[i] < 0 or par[i] in skip: continue
                col = (120, 170, 255) if (' L ' in n or 'Left' in n or '_L_' in n) else (255, 130, 110) if (' R ' in n or 'Right' in n or '_R_' in n) else (220, 220, 220); d.line([X[par[i]], Y[par[i]], X[i], Y[i]], fill=col, width=3)
        d.text((90 + c * 170 + 4, r * 2 * H + 4), f'{g["t"][f]:.2f}', fill=(150, 150, 150))
im.save(out)
