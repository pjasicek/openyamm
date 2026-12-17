#!/usr/bin/env python3
"""Lane L6: a zoomed head sheet (front, quarter, left) from a family's head shots, centre crop.
Usage: l6_zoom.py <family> <tier letter>   -> review/paint/head_zoom_<t>.png"""
import subprocess
import sys
from pathlib import Path

from PIL import Image

CREATURES = Path(__file__).resolve().parents[2]
f, t = sys.argv[1], sys.argv[2]
P = CREATURES / f'rob_{f}_claude' / 'review'
outs = []
for v in ('front', 'quarter', 'left'):
    im = Image.open(P / 'shots' / f'{t}_head_{v}.png')
    w, h = im.size
    o = P / 'paint' / f'zoom_{t}_{v}.png'
    o.parent.mkdir(parents=True, exist_ok=True)
    im.crop((int(w * 0.25), int(h * 0.12), int(w * 0.75), int(h * 0.88))).save(o)
    outs.append(str(o))
subprocess.run([sys.executable, str(Path(__file__).with_name('shots_sheet.py')), str(P / 'paint' / f'head_zoom_{t}.png'),
                '3', '520', *outs], check=True)
