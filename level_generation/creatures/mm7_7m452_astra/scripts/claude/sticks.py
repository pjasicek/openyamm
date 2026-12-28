"""sticks.py <out.png> <cell> <key,...> [frames]: donor clips as stick men with the line through both hands, side view and front view, 12 moments"""
import sys, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[2]; out, S, keys = sys.argv[1], int(sys.argv[2]), sys.argv[3].split(','); N = int(sys.argv[4]) if len(sys.argv) > 4 else 12
rows = []
for k in keys:
    d = np.load(P / f'work/claude/donors/{k}.npz'); n = [str(x) for x in d['names']]; p = d['p']; g = lambda s: p[:, next(i for i, x in enumerate(n) if x.replace('Bip01 ', 'B_').replace(' ', '_') == s)]
    q = {s: g(s) for s in ['B_Pelvis', 'B_Neck', 'B_Head'] + [f'B_{a}_{b}' for a in 'LR' for b in ['UpperArm', 'Forearm', 'Hand', 'Thigh', 'Calf', 'Foot', 'Toe0']]}; sc = 1.7 / (q['B_Head'][:, 2].max() + .17) if not (.8 < q['B_Head'][0, 2] < 1.7) else 1; face = -1 if k[:2] in ('ax', 'sw', 'st', 'sp') else 1
    for view in (0, 1):
        im = Image.new('RGB', (S * N, S), (28, 32, 38)); dr = ImageDraw.Draw(im)
        for c, f in enumerate(np.linspace(0, len(p) - 1, N).round().astype(int)):
            o = q['B_Pelvis'][0]
            def X(a):
                a = (a - [o[0], o[1], 0]) * sc * [face, face, 1]; h = -a[1] if view == 0 else a[0]; return (c * S + S / 2 + h * S / 2.6, S * .93 - a[2] * S / 2.6)
            L = lambda a, b, col, w=2: dr.line([X(a), X(b)], fill=col, width=w)
            L(q['B_Pelvis'][f], q['B_Neck'][f], (200, 200, 200), 3); L(q['B_Neck'][f], q['B_Head'][f], (200, 200, 200), 3); x = X(q['B_Head'][f]); dr.ellipse([x[0] - S * .03, x[1] - S * .06, x[0] + S * .03, x[1] + S * .02], outline=(220, 220, 220))
            for s, col in (('L', (90, 200, 110)), ('R', (230, 130, 80))):
                a = [q[f'B_{s}_{b}'][f] for b in ['UpperArm', 'Forearm', 'Hand']]; L(q['B_Neck'][f], a[0], col); L(a[0], a[1], col); L(a[1], a[2], col, 3); a = [q[f'B_{s}_{b}'][f] for b in ['Thigh', 'Calf', 'Foot', 'Toe0']]; L(q['B_Pelvis'][f], a[0], col); [L(a[i], a[i + 1], col) for i in range(3)]
            l, r = q['B_L_Hand'][f], q['B_R_Hand'][f]; u = r - l; w = np.linalg.norm(u) + 1e-9; u /= w; L(l - u * .1, l + u * 1.1, (240, 230, 90), 1)
            dr.text((c * S + 3, 2), f'{k} {d["t"][f]:.2f}s {w * sc * 100:.0f}cm', fill=(255, 255, 0))
        rows.append(np.array(im))
Image.fromarray(np.vstack(rows)).save(out); print(out)
