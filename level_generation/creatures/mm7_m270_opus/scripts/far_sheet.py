"""far_sheet.py [run ...]: the forced levels in the real game side by side: each switch at its largest size (level above over level below), cut out of the game's own pictures, enlarged without smoothing -> review/far/game_<run>.png"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; I = P / 'review/ingame'; BOX = {'00345': (250, 340, 1450, 900), '00855': (520, 360, 1100, 660), '02130': (680, 385, 930, 505)}; SW = (('01-d00345', 0, 1), ('02-d00855', 1, 2), ('03-d02130', 2, 3))
for r in sys.argv[1:] or ['far', 'farattack', 'farjog', 'farcorpse']:
    rows = []
    for n, a, b in SW:
        x, y = (np.asarray(Image.open(I / f'{r}_{l}/{n}.png').convert('RGB')).astype(int) for l in (a, b)); h, w = x.shape[:2]; d = np.abs(x - y).max(2); print(r, n, x.shape, 'changed pixels', int((d > 24).sum()))
        x0, y0, x1, y1 = BOX[n[4:]]
        k = max(1, int(1500 / (x1 - x0)))
        for l, q in ((a, x), (b, y)):
            i = Image.fromarray(q[y0:y1, x0:x1].astype('u1')); i = i.resize((i.width * k, i.height * k), 0); ImageDraw.Draw(i).text((6, 6), f'{r} LOD{l} {n[4:]} units x{k}', fill=(255, 255, 0)); rows.append(i)
    W = max(i.width for i in rows); s = Image.new('RGB', (W, sum(i.height for i in rows))); y = 0
    for i in rows: s.paste(i, (0, y)); y += i.height
    s.save(P / f'review/far/game_{r}.png')
