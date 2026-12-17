#!/usr/bin/env python3
"""Shipped base colours at 560 px with a 10 % grid and the region-mask main channel outlined, to pick UV windows."""
from pathlib import Path

from PIL import Image, ImageDraw

A = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/audit_detail_20261211')
X = A / 'extracted'
items = [('archpriest', 'archpriest__Archpriest_A__img1.png'), ('devil', 'devil__BaaDevil_A__img1.png'),
         ('devil_head', 'devil__BaaDevilHead_A__img4.png'), ('horned_demon', 'horned_demon__HornedDemon_A__img1.png'),
         ('hd_head', 'horned_demon__HornedDemonHead_A__img4.png'), ('spider', 'spider__Spider_A__img1.png')]
S = 560
panels = []
for name, f in items:
    pv = Image.open(X / f).convert('RGB').resize((S, S), Image.LANCZOS)
    d = ImageDraw.Draw(pv)
    for k in range(1, 20):
        c = (0, 255, 255) if k % 2 == 0 else (0, 120, 120)
        x = int(S * k / 20)
        d.line([(x, 0), (x, S)], fill=c, width=1); d.line([(0, x), (S, x)], fill=c, width=1)
        if k % 2 == 0:
            d.text((x + 2, 2), str(k // 2), fill=(255, 255, 0)); d.text((2, x + 2), str(k // 2), fill=(255, 255, 0))
    d.text((4, S - 14), name, fill=(255, 255, 255))
    panels.append(pv)
sheet = Image.new('RGB', (3 * S + 20, 2 * S + 10), (40, 40, 40))
for i, p in enumerate(panels):
    sheet.paste(p, ((i % 3) * (S + 10), (i // 3) * (S + 10)))
sheet.save(A / 'scripts' / '_atlas_grid_preview.png')
print(sheet.size)
