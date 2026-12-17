#!/usr/bin/env python3
"""Stack the per-set rows into one sheet per model: <model>_detail_sheet.png in the audit folder."""
from pathlib import Path

from PIL import Image

A = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/audit_detail_20261211')
MODELS = {'archpriest': ['archpriest'], 'devil': ['devil', 'devil_head'],
          'horned_demon': ['horned_demon', 'horned_demon_head'], 'magog': ['magog'], 'spider': ['spider']}
for model, rows in MODELS.items():
    ims = [Image.open(A / 'rows' / f'{r}.png') for r in rows]
    W = max(i.width for i in ims); H = sum(i.height for i in ims)
    sheet = Image.new('RGB', (W, H), (30, 30, 30)); y = 0
    for i in ims:
        sheet.paste(i, (0, y)); y += i.height
    sheet.save(A / f'{model}_detail_sheet.png')
    print(model, sheet.size)
