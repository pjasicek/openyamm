"""bend_sheet.py <out.png> [suffix] : the frozen frames of froz.py, one pose per row, LOD0 to LOD3 side by side (each: front, side, back)"""
import sys; from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; s = sys.argv[2] if len(sys.argv) > 2 else ''; W = 1000; rows = []
for t, n in (('run1', 'Running .33 s'), ('run2', 'Running .70 s'), ('att1', 'Attack .50 s'), ('att2', 'Attack .63 s, blow'), ('cast', 'Cast .63 s, release'), ('die1', 'Death .38 s'), ('die2', 'Death 1.25 s')):
    r = []
    for l in range(4):
        f = P / f'review/ingame/fz_{t}{s}_L{l}/01-close.png'; im = Image.open(f).convert('RGB').crop((100, 480, 1500, 900) if t == 'die2' else (100, 200, 1500, 900)); im = im.resize((W, round(W * im.height / im.width)), Image.LANCZOS); ImageDraw.Draw(im).text((10, 6), f'{n}, LOD{l}', fill=(255, 255, 120), font_size=28, stroke_width=2, stroke_fill=(0, 0, 0)); r.append(im)
    rows.append(r)
o = Image.new('RGB', (4 * W + 18, sum(r[0].height + 6 for r in rows))); y = 0
for r in rows:
    for k, i in enumerate(r): o.paste(i, (k * (W + 6), y))
    y += r[0].height + 6
o.save(sys.argv[1]); print(sys.argv[1], o.size)
