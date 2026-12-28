"""shadow_sheet.py <out.png>: films os0..os3 (one_shadow.py: LOD0 in colour, one shadow mesh at every level): each lighter shadow mesh against the heaviest, on ground and body, at the size where the game uses it; the sheet shows both"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
D = Path(__file__).resolve().parents[2] / 'work/reduce/film'; V = ('sf', 'ws', 'at', 'sp'); L = lambda p: np.asarray(Image.open(p).convert('RGB')).astype(int); rows = []
for px, s in ((550, 1), (220, 2), (88, 3), (550, 2), (550, 3)):
    o = []
    for v in V:
        a, b, M = L(D / f'os0/{v}_{px}_L1.png'), L(D / f'os{s}/{v}_{px}_L1.png'), L(D / f'os0/{v}_{px}_L1_m.png'); bg = np.median(M.reshape(-1, 3)[M.reshape(-1, 3).max(1) > 0][:3000], 0); B = abs(M - bg).max(2) > 12; H = a.shape[0]
        ys = np.where((B & (np.arange(H)[:, None] < H * .95)).any(1))[0]; g = ~B; g[:int(ys[0] + .6 * (ys[-1] - ys[0]))] = False; d = abs(a - b).mean(2); o.append(f'{v} ground {((d > 8) & g).sum()} px, body >8 {100 * ((d > 8) & B).sum() / B.sum():.1f}% >25 {100 * ((d > 25) & B).sum() / B.sum():.1f}%')
    print(f'shadow {s} against 0 at {px} px:', '; '.join(o))
for px, s in ((550, 1), (220, 2), (88, 3)):
    r = []
    for v in V:
        for t in (0, s): i = Image.open(D / f'os{t}/{v}_{px}_L1.png').convert('RGB'); w, h = i.size; q = px * .5; i = i.crop((int(w / 2 - q), int(h / 2 - q * .75), int(w / 2 + q), int(h / 2 + q))).resize((330, 289), Image.LANCZOS); ImageDraw.Draw(i).text((3, 2), f'{v} shadow mesh {t}, {px} px', fill='yellow'); r.append(np.asarray(i))
    rows.append(np.hstack(r))
Image.fromarray(np.vstack(rows)).save(sys.argv[1])
