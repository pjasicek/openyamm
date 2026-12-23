"""lod_fix_picture.py: review/lod_fix_before_after.png, LOD3 with the arm raised: LOD0 | LOD3 before (open arm hole) | LOD3 after (dark niche back). Frames of froz.py; the last two columns' lower halves are at the size where LOD3 starts."""
from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; G = P / 'review/ingame'; W, H = 1000, 500; rows = []
for t, n in (('att1', 'Attack .50 s'), ('att2', 'Attack .63 s, blow'), ('die1', 'Death .38 s'), ('cast', 'Cast .63 s, release')):
    for small in (0, 1):
        r = []
        for f, s in ((f'fz_{t}_L0', 'LOD0'), (f'fz_{t}_L3', 'LOD3 before'), (f'fz_{t}n_L3', 'LOD3 after')):
            i = Image.open(G / f / '01-close.png').convert('RGB').crop((320, 270, 1320, 770)); i = i.resize((240, 120), Image.LANCZOS).resize((W, H), Image.NEAREST) if small else i
            ImageDraw.Draw(i).text((10, 6), f'{n}, {s}' + (', at 80 px' if small else ''), fill=(255, 255, 120), font_size=26, stroke_width=2, stroke_fill=(0, 0, 0)); r.append(i)
        rows.append(r)
o = Image.new('RGB', (3 * W + 12, len(rows) * (H + 6)))
for y, r in enumerate(rows): [o.paste(i, (k * (W + 6), y * (H + 6))) for k, i in enumerate(r)]
o.save(P / 'review/lod_fix_before_after.png'); print(P / 'review/lod_fix_before_after.png', o.size)
