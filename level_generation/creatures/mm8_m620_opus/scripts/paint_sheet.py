"""Painted pictures above their renders, one sheet per call: paint_sheet.py out.png set [set ...]"""
import sys, json
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; V = json.loads((P / 'work/repaint/views.json').read_text()); sets = sys.argv[2:]; w = 620; o = Image.new('RGB', (max(len(V[s]['views']) for s in sets) * w, len(sets) * 2 * w))
for j, s in enumerate(sets):
    for i, v in enumerate(V[s]['views']):
        for k, d in enumerate(('references_repaint', 'work/repaint')):
            f = P / d / f'{s}_{v}.png'
            if f.exists(): o.paste(Image.open(f).convert('RGB').resize((w, w), Image.LANCZOS), (i * w, (2 * j + k) * w))
o.save(sys.argv[1])
