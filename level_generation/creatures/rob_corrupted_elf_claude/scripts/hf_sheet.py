"""Head-fix lane: before/after head sheet per tier at full render size: row 1 the installed copy, row 2 the candidate
(front, three-quarter, profile, back, 1024 px each), and Maestro's sprite sheet for the tier beside them (scaled to the
sheet height, nearest-neighbour).
Usage: hf_sheet.py <renders dir> <candidate tag> <out dir>  ->  <out>/<tag>_head_<tier>.png"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

rd, tag, od = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
od.mkdir(parents=True, exist_ok=True)
NAT = Path(__file__).resolve().parents[2] / 'rise_of_baa' / 'native'
SETS = {'a': 'xm1049', 'b': 'xm1050', 'c': 'xm1051'}
VIEWS = ['front', 'q', 'left', 'back']
LAB = 44
for t, s in SETS.items():
    rows = []
    for g, label in (('inst', 'installed (before)'), (tag, f'{tag} (after)')):
        ims = [Image.open(rd / f'{g}_{t}' / f'{v}.png').convert('RGB') for v in VIEWS]
        w, h = ims[0].size
        row = Image.new('RGB', (w * len(ims), h + LAB), (30, 30, 34))
        d = ImageDraw.Draw(row)
        d.text((12, 12), f'tier {t.upper()} - {label} - front, three-quarter, profile (his left), back', fill=(240, 240, 240))
        for i, im in enumerate(ims):
            row.paste(im, (i * w, LAB))
        rows.append(row)
    H = sum(r.height for r in rows)
    nat = Image.open(NAT / s / 'standing_views.png').convert('RGBA')
    k = H / nat.height
    nat = nat.resize((max(1, int(nat.width * k)), H), Image.NEAREST)
    bg = Image.new('RGBA', nat.size, (60, 60, 66, 255))
    nat = Image.alpha_composite(bg, nat).convert('RGB')
    sheet = Image.new('RGB', (rows[0].width + 16 + nat.width, H), (30, 30, 34))
    y = 0
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height
    sheet.paste(nat, (rows[0].width + 16, 0))
    ImageDraw.Draw(sheet).text((rows[0].width + 28, 12), f'Maestro {s}', fill=(240, 240, 240))
    out = od / f'{tag}_head_{t}.png'
    sheet.save(out)
    print('WROTE', out, sheet.size)
