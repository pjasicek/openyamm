"""lod_fix_picture.py [prefix of the new shots]: review/lod_fix_before_after.png, one frozen frame of the run, the attack and the death in the game (scripts/froz.py): LOD0 beside LOD1 to LOD3 before (fz_a*) and after."""
import sys; from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; G = P / 'review/ingame'; n = sys.argv[1] if len(sys.argv) > 1 else 'c'; W = 760; rows = []
for clip, name, box in (('jog', 'run', (330, 460, 1260, 800)), ('att', 'attack', (340, 460, 1290, 807)), ('dea', 'death', (180, 590, 1400, 850))):
    for l in '123':
        r = []
        for run, t in ((f'fz_a{clip}_L0', 'LOD0'), (f'fz_a{clip}_L{l}', f'LOD{l} before'), (f'fz_{n}{clip}_L{l}', f'LOD{l} after')):
            im = Image.open(G / run / '01-close.png').convert('RGB').crop(box); im = im.resize((W, round(W * im.height / im.width)), Image.LANCZOS); ImageDraw.Draw(im).text((8, 6), f'{name}, {t}', fill=(255, 255, 120), font_size=24, stroke_width=2, stroke_fill=(0, 0, 0)); r.append(im)
        rows.append(r)
o = Image.new('RGB', (3 * W + 12, sum(r[0].height + 6 for r in rows))); y = 0
for r in rows:
    for i, im in enumerate(r): o.paste(im, (i * (W + 6), y))
    y += r[0].height + 6
o.save(P / 'review/lod_fix_before_after.png'); print(P / 'review/lod_fix_before_after.png', o.size)
