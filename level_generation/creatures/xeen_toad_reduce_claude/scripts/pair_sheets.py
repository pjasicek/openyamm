#!/usr/bin/env python3
"""Before/after sheets from render_pair.py output: one sheet per skin, a row per shot, before | after (| 4x abs diff).
Usage: pair_sheets.py <before_prefix> <after_prefix> <out_prefix> <skins,...> <shots,...> [--diff]"""
import sys
import numpy as np
from PIL import Image, ImageDraw
bp, ap, op, skins, shots = sys.argv[1:6]; diff = '--diff' in sys.argv
W = 420
for skin in skins.split(','):
    rows = shots.split(',')
    cols = 3 if diff else 2
    sheet = Image.new('RGB', (W * cols, (W + 20) * len(rows)), (16, 16, 16)); d = ImageDraw.Draw(sheet)
    for i, s in enumerate(rows):
        a = Image.open(f'{bp}_{skin}_{s}.png').convert('RGB'); b = Image.open(f'{ap}_{skin}_{s}.png').convert('RGB')
        y = i * (W + 20)
        sheet.paste(a.resize((W, W)), (0, y + 20)); sheet.paste(b.resize((W, W)), (W, y + 20))
        d.text((4, y + 4), f'{skin} {s}: installed', fill=(230, 230, 230)); d.text((W + 4, y + 4), 'reduced', fill=(255, 220, 120))
        if diff:
            x = np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16)).max(2)
            sheet.paste(Image.fromarray(np.clip(x * 4, 0, 255).astype(np.uint8)).convert('RGB').resize((W, W)), (2 * W, y + 20))
            d.text((2 * W + 4, y + 4), 'abs diff x4', fill=(180, 180, 255))
    sheet.save(f'{op}_{skin}.jpg', quality=90)
    print('SHEET', f'{op}_{skin}.jpg')
