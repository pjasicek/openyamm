"""teeth_sheet.py <out.png>: the pictures of teeth_round.sh, old above new, front, both three-quarters, side; by day, in the tomb as the game shows it and the same tomb pictures brightened four times"""
import sys; from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; I = P / 'review/ingame'; rows = []; B = 440
for l, g in (('day', 1), ('dark', 1), ('dark', 4)):
    for s in ('old', 'new'):
        r = Image.new('RGB', (B * 4, B))
        for i, t in enumerate((0, 40, -40, 90)):
            q = Image.open(next((I / f'tt_{s}_{l}{t}').glob('*face_1*.png'))).convert('RGB'); x, y = q.width // 2, int(q.height * .42); c = q.crop((x - 150, y - 150, x + 150, y + 150)).resize((B, B), 3); r.paste(Image.fromarray(np.clip(np.asarray(c, float) * g, 0, 255).astype('u1')), (i * B, 0))
        ImageDraw.Draw(r).text((8, 8), f'{"before" if s == "old" else "NOW"}, {"day" if l == "day" else "tomb" if g == 1 else "tomb, brightened x4"}, 1 m, in the game', fill=(255, 255, 0)); rows.append(r)
o = Image.new('RGB', (B * 4, B * 6)); [o.paste(r, (0, i * B)) for i, r in enumerate(rows)]; o.save(sys.argv[1]); print(o.size)
