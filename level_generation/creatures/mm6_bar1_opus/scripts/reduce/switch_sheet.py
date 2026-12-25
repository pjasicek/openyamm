"""switch_sheet.py <out.png> <old tag> <new tag>: the level switches from the films of film.py: the upper and the lower level at the largest size at which the game shows the lower one, old model above, new below; shown size and enlarged"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
D = Path(__file__).resolve().parents[2] / 'work/reduce/film'; out, *tags = sys.argv[1:]; rows = []
for t in tags:
    x = []
    for px, a, b, k in ((550, 0, 1, 1), (220, 1, 2, 2), (88, 2, 3, 5)):
        for v in ('sq', 'sb', 'wk'):
            P_ = [Image.open(D / t / f'{v}_{px}_L{q}.png').convert('RGB') for q in (a, b)]; w, h = P_[0].size; c = (int(w * .29), int(h * .08), int(w * .71), int(h * .95)); P_ = [p.crop(c) for p in P_]
            for q, p in zip((a, b), P_): z = p.resize((p.width * k * 440 // (p.height * k), 440), Image.LANCZOS); i = Image.new('RGB', (z.width + 2, 456)); i.paste(z, (0, 16)); ImageDraw.Draw(i).text((2, 2), f'{t} LOD{q} at {px} px', fill='yellow'); x.append(i)
        x.append(Image.new('RGB', (14, 456), (90, 90, 90)))
    r = Image.new('RGB', (sum(i.width for i in x), 456)); o = 0
    for i in x: r.paste(i, (o, 0)); o += i.width
    rows.append(r)
s = Image.new('RGB', (rows[0].width, 456 * len(rows))); [s.paste(r, (0, 456 * i)) for i, r in enumerate(rows)]; s.save(out); print(out, s.size)
