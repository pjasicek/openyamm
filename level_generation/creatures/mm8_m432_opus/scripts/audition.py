"""Stick figures of donor clips, front row and side row (his right side), with the line through both hands drawn on as the weapon -> work/tmp/aud_<name>.png.  audition.py <name> <frames> <key> ..."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; name, N = sys.argv[1], int(sys.argv[2]); H = 330; W_ = 230; rows = []
for key in sys.argv[3:]:
    z = np.load(P / f'work/donors/{key}.npz'); nm = [str(x) for x in z['names']]; par = z['parent']; p = z['p']; s = 1.65 / np.ptp(z['p0'][:, 2]) if np.ptp(z['p0'][:, 2]) > .1 else 1; p = p * s; t = z['t']
    j = lambda *c: next(i for i, n in enumerate(nm) if any(n.endswith(x) for x in c))
    L, R = j('LeftHand', 'L Hand', 'L_Hand'), j('RightHand', 'R Hand', 'R_Hand'); hip = j('Hips', 'Pelvis', 'B_Pelvis'); q = p - np.r_[p[0, hip, :2], 0]
    lat = z['p0'][L, 0] - z['p0'][R, 0]; sx = 1 if lat > 0 else -1; q = q * [sx, sx, 1]      # his left at +x: he faces -y
    lh, rh = q[:, L], q[:, R]; img = Image.new('RGB', (W_ * N, 2 * H + 16), (235, 235, 235)); d = ImageDraw.Draw(img)
    for c, k in enumerate(np.linspace(0, len(t) - 1, N).round().astype(int)):
        for r in range(2):
            def pt(x): u = x[0] if r == 0 else x[1]; return (c * W_ + W_ / 2 + u * 150, 16 + (r + 1) * H - 14 - x[2] * 150)
            for i, a in enumerate(par):
                if a < 0: continue
                n = nm[i]; col = (200, 60, 40) if 'Right' in n or ' R ' in n or '_R_' in n else (40, 80, 200) if 'Left' in n or ' L ' in n or '_L_' in n else (40, 40, 40); d.line([pt(q[k, a]), pt(q[k, i])], fill=col, width=3)
            v = rh[k] - lh[k]; v = v / (np.linalg.norm(v) + 1e-9); d.line([pt(rh[k]), pt(rh[k] + v * 1.15)], fill=(0, 150, 60), width=3)
        d.text((c * W_ + 4, 2), f'{key} {t[k]:.2f}s' if c else f'{key} dur {t[-1]:.2f} hands {np.linalg.norm(rh - lh, axis=1).mean():.2f}', fill=(0, 0, 0))
    rows.append(np.array(img))
Image.fromarray(np.vstack(rows)).save(P / f'work/tmp/aud_{name}.png'); print(P / f'work/tmp/aud_{name}.png')
