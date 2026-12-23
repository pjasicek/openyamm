"""lod_fix_picture.py: review/lod_fix_before_after.png, one frozen frame of the run and of Death in the game (scripts/froz.py), LOD0 beside LOD1 to LOD3 before (c6) and after (c7)."""
from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; G = P / 'review/ingame'; W = 800; rows = []
for clip, box in (('jog', (780, 330, 1500, 870)), ('death', (560, 330, 1560, 870))):
    for l in '123':
        r = []
        for run, t in ((f'fz_c6{clip}_L0', 'LOD0'), (f'fz_c6{clip}_L{l}', f'LOD{l} before'), (f'fz_c7{clip}_L{l}', f'LOD{l} after')):
            im = Image.open(G / run / '01-close.png').convert('RGB').crop(box); im = im.resize((W, round(W * im.height / im.width)), Image.LANCZOS); ImageDraw.Draw(im).text((10, 8), {'jog': 'run, ', 'death': 'Death, '}[clip] + t, fill=(255, 255, 120), font_size=28, stroke_width=2, stroke_fill=(0, 0, 0)); r.append(im)
        rows.append(r)
o = Image.new('RGB', (3 * W + 12, sum(r[0].height + 6 for r in rows))); y = 0
for r in rows:
    for i, im in enumerate(r): o.paste(im, (i * (W + 6), y))
    y += r[0].height + 6
o.save(P / 'review/lod_fix_before_after.png'); print(o.size)
