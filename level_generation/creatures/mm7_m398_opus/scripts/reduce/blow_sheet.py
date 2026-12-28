"""blow_sheet.py <tag> <out.png>: the blow in motion, one row per level at the size at which the game shows it (film.py with SET=motion): LOD0 and 1 at 550 px (halved), 1 and 2 at 220, 2 and 3 at 88 (enlarged 2.5 times)"""
import sys; from pathlib import Path; from PIL import Image, ImageDraw
D = Path(__file__).resolve().parents[2] / 'work/reduce/film' / sys.argv[1]; vs = sorted({f.name.split('_')[0] for f in D.glob('a??_550_L0.png')}); rows = []
for px, q, k in ((550, 0, .4), (550, 1, .4), (220, 1, 1), (220, 2, 1), (88, 2, 2.5), (88, 3, 2.5)):
    r = []
    for v in vs:
        p = Image.open(D / f'{v}_{px}_L{q}.png').convert('RGB'); w = p.width; s = int(px * .42); p = p.crop((w // 2 - s, w // 2 - s, w // 2 + s, w // 2 + s)); r.append(p.resize((round(p.width * k),) * 2, Image.LANCZOS if k < 1 else Image.NEAREST))
    im = Image.new('RGB', (sum(p.width + 2 for p in r), r[0].height + 14)); x = 0
    for v, p in zip(vs, r): im.paste(p, (x, 14)); ImageDraw.Draw(im).text((x + 2, 1), f'LOD{q} at {px} px, f{v[1:]}', fill='yellow'); x += p.width + 2
    rows.append(im)
o = Image.new('RGB', (max(r.width for r in rows), sum(r.height for r in rows))); y = 0
for r in rows: o.paste(r, (0, y)); y += r.height
o.save(sys.argv[2]); print(o.size)
