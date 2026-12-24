"""paint_sheet.py <out.png> <set ...>: painted views (upper row of a set) above their renders."""
import sys; from pathlib import Path; from PIL import Image
P = Path(__file__).resolve().parents[1]; s = sys.argv[2:]; S = 480; o = Image.new('RGB', (4 * S, 2 * S * len(s)))
for i, n in enumerate(s):
    for j, v in enumerate(('front', 'left', 'back', 'right')):
        for k, d in enumerate(('references_repaint', 'work/repaint')):
            f = P / d / f'{n}_{v}.png'
            if f.exists(): o.paste(Image.open(f).convert('RGB').resize((S, S), Image.LANCZOS), (j * S, (2 * i + k) * S))
o.save(sys.argv[1]); print(sys.argv[1])
