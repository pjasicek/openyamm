"""Paths of the dagger tip and both hands over the mesh at the blow, front and right side: traj.py <clip> <blow frame> <pic from strip.py with rows=bf,br and one frame> <out.png>"""
import sys, math, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; clip, blow, pic, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]; c = np.load(P / 'work/clips.npz'); g = np.load(P / 'work/rig.npz'); ix = {str(n): i for i, n in enumerate(g['names'])}; R, p = c[clip + '|R'], c[clip + '|p']; im = Image.open(pic).convert('RGB'); S = im.width; D = ImageDraw.Draw(im); F = ImageFont.load_default(18)
tr = {'dagger tip': (p[:, ix['Dagger']] + R[:, ix['Dagger']] @ np.array([0, .375, 0]), (255, 210, 60)), 'right hand': (p[:, ix['Dagger']], (255, 90, 70)), 'left hand': (p[:, ix['B_L_Finger3']], (90, 160, 255))}; at = np.array([*p[blow, ix['B_Pelvis']][:2], .93]); sz = 2.15
for r, az in enumerate((0, -90)):
    z, e = math.radians(az), math.radians(6); q = np.array([math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e)]); rt = np.array([math.cos(z), math.sin(z), 0]); up = np.cross(q, rt) * 1.0; up = up if up[2] > 0 else -up
    for n, (x, col) in tr.items():
        u = (x - at) @ rt / sz * S + S / 2; v = S / 2 - (x - at) @ up / sz * S + r * S; pts = list(zip(u, v)); D.line(pts, fill=col, width=2)
        for f, (a, b) in enumerate(pts): k = 9 if f == blow else 4; D.ellipse([a - k, b - k, a + k, b + k], fill=col, outline=(255, 255, 255) if f == blow else None); (f % 5 == 0) and D.text((a + 6, b - 18), str(f), fill=col, font=F)
    for i, (n, (_, col)) in enumerate(tr.items()): D.text((10, r * S + 10 + 22 * i), n, fill=col, font=F)
    D.text((10, r * S + 80), ('front' if r == 0 else 'from her right') + f', {clip}, 30 fps, blow at frame {blow}', fill=(230, 230, 230), font=F)
im.save(out); s = np.linalg.norm(np.diff(tr['dagger tip'][0], axis=0), axis=1) * 30; print('tip speed m/s', s.round(1).tolist())
