"""Lane B2 (T->R): review/before_after_t2r.png for a family: per tier two rows, the installed T (work/before_t2r/review/
shots) above the R candidate (review/shots), same shot names: standing front / quarter / right and head quarter (the
bat: its fly_* views). Usage: before_after.py <family>"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

CREATURES = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
f = sys.argv[1]
P = CREATURES / f'rob_{f}_claude'
views = ['fly_front', 'fly_quarter', 'fly_right', 'head_quarter'] if f == 'bat' else \
    ['standing_front', 'standing_quarter', 'standing_right', 'head_quarter']
W, H, LBL = 420, 420, 22
rows = []
for t in 'abc':
    for tag, d in (('T (installed)', P / 'work' / 'before_t2r' / 'review' / 'shots'), ('R candidate', P / 'review' / 'shots')):
        rows.append((f'{t.upper()} {tag}', [d / f'{f}_{t}_{v}.png' for v in views]))
sheet = Image.new('RGB', (W * len(views), (H + LBL) * len(rows)), (40, 40, 40))
dr = ImageDraw.Draw(sheet)
for r, (label, files) in enumerate(rows):
    y = r * (H + LBL)
    dr.text((6, y + 4), f'{label}: ' + ', '.join(views), fill=(255, 255, 255))
    for c, p in enumerate(files):
        if p.exists():
            im = Image.open(p).convert('RGB')
            im.thumbnail((W, H), Image.LANCZOS)
            sheet.paste(im, (c * W + (W - im.width) // 2, y + LBL + (H - im.height) // 2))
out = P / 'review' / 'before_after_t2r.png'
sheet.save(out)
print('WROTE', out)
