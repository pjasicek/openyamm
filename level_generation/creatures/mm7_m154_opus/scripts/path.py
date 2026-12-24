"""Trajectory picture of the attack: path.py <out.png> [clip] [release s]. One dot per frame, front and side; first/last frame ringed, release starred; the drawn figure is the joint skeleton at the release."""
import sys
from pathlib import Path
import numpy as np; from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); NM = [str(x) for x in g['names']]; par = g['parent'].astype(int); cl = sys.argv[2] if len(sys.argv) > 2 else 'Attack'; tr = float(sys.argv[3]) if len(sys.argv) > 3 else .8; R, p, s = c[cl + '|R'], c[cl + '|p'], c[cl + '|s']; f0 = round(tr * 30); ix = NM.index
b = lambda q: p[:, ix('Bow')] + np.einsum('nij,j->ni', R[:, ix('Bow')], np.array(q)); L = {'bow tip': (b([0, .178, .590]), '#b8860b'), 'right hand (grip)': (p[:, ix('B_R_Hand')], '#1f77b4'), 'left hand (draws)': (p[:, ix('B_L_Hand')], '#d62728'), 'string at the nock': (p[:, ix('BowNock')], '#555555')}
if s.max() > 0: a = p[:, ix('Arrow')] + np.einsum('nij,j->ni', R[:, ix('Arrow')], np.array([0, 0, .416])) * s[:, None]; a[s < .3] = np.nan; L['arrow tip'] = (a, '#2ca02c')
S, PAD = 520, 60; views = ((0, 2, 1, 1, 'front (his right is left)'), (1, 2, 1, 1, 'from his left (he faces left)'), (0, 1, 1, -1, 'from above (he faces down)')); im = Image.new('RGB', (2400, 1180), 'white'); D = ImageDraw.Draw(im); ft = ImageFont.load_default(22); fs = ImageFont.load_default(14); x0 = 20
for i, j, si, sj, n in views:
    q = np.concatenate([v[0][np.isfinite(v[0]).all(1)] for v in L.values()] + [p[f0]]); lo, hi = q[:, [i, j]].min(0), q[:, [i, j]].max(0); to = lambda a: (x0 + PAD + (a[i] - lo[0]) * S, (PAD + 60 + (hi[1] - a[j]) * S) if sj > 0 else (PAD + 60 + (hi[1] - a[j]) * S))
    D.text((x0 + 10, 14), f'{cl}, {n}', fill='black', font=ft); D.text((x0 + 10, 44), f'one dot per frame (30/s), star = release {tr:.2f} s, ring = start', fill='#444444', font=fs)
    for k in range(len(NM)):
        if par[k] >= 0 and NM[k].startswith('B_') and 'Finger' not in NM[k]: D.line([to(p[f0, k]), to(p[f0, par[k]])], fill='#c8c8c8', width=9)
    for n_, (v, col) in L.items():
        ok = [f for f in range(len(v)) if np.isfinite(v[f]).all()]
        for a, b_ in zip(ok, ok[1:]): D.line([to(v[a]), to(v[b_])], fill=col, width=1)
        for f in ok:
            x, y = to(v[f]); D.ellipse([x - 4, y - 4, x + 4, y + 4], fill=col)
            if f % 5 == 0: D.text((x + 6, y - 8), str(f), fill=col, font=fs)
        if f0 in ok: x, y = to(v[f0]); D.polygon([(x + (15 if h % 2 == 0 else 6) * np.sin(h * np.pi / 5), y - (15 if h % 2 == 0 else 6) * np.cos(h * np.pi / 5)) for h in range(10)], fill=col, outline='black')
        x, y = to(v[ok[0]]); D.ellipse([x - 10, y - 10, x + 10, y + 10], outline=col, width=2)
    x0 += int((hi[0] - lo[0]) * S + 2 * PAD + 30)
for r, (n_, (_, col)) in enumerate(L.items()): D.rectangle([30 + r * 260, 1145, 50 + r * 260, 1165], fill=col); D.text((58 + r * 260, 1140), n_, fill='black', font=ft)
im.save(sys.argv[1]); print('WROTE', sys.argv[1], 'width used', x0)
