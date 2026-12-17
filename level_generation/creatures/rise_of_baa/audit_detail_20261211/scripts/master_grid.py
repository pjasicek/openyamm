#!/usr/bin/env python3
"""Preview of the masters with a 10 % grid (to pick crop boxes by hand). Writes scratch previews into the audit folder."""
from pathlib import Path

from PIL import Image, ImageDraw

C = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
A = C / 'rise_of_baa/audit_detail_20261211'
items = [('archpriest', 'rob_archpriest_claude/references_hd/00_three_quarter.png'),
         ('devil', 'rob_devil_claude/references_hd/00_three_quarter.png'),
         ('horned_demon', 'rob_horned_demon_claude/references_hd/00_three_quarter.png'),
         ('magog', 'rob_magog_claude/references_hd/00_three_quarter.png'),
         ('spider', 'rob_spider_claude/references_hd/00_three_quarter.png')]
H = 600
panels = []
for name, p in items:
    im = Image.open(C / p).convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255)); bg.alpha_composite(im)
    w = int(im.width * H / im.height)
    pv = bg.convert('RGB').resize((w, H), Image.LANCZOS)
    d = ImageDraw.Draw(pv)
    for k in range(1, 10):
        x = int(w * k / 10); y = int(H * k / 10)
        d.line([(x, 0), (x, H)], fill=(0, 255, 255), width=1); d.line([(0, y), (w, y)], fill=(0, 255, 255), width=1)
        d.text((x + 2, 2), str(k), fill=(255, 255, 0)); d.text((2, y + 2), str(k), fill=(255, 255, 0))
    d.text((4, H - 14), name, fill=(255, 255, 255))
    panels.append(pv)
W = sum(p.width for p in panels) + 10 * (len(panels) - 1)
sheet = Image.new('RGB', (W, H), (40, 40, 40)); x = 0
for p in panels:
    sheet.paste(p, (x, 0)); x += p.width + 10
sheet.save(A / 'scripts' / '_master_grid_preview.png')
print(sheet.size)
