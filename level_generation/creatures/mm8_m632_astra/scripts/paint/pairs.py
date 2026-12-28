"""Painted pictures under their renders: pairs.py <set ...> -> work/tmp/pairs_<set>.png"""
import sys
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[2]; import sets
for s in sys.argv[1:]:
    v = list(sets.SETS[s]['views']); w = Image.new('RGB', (620 * len(v), 1240))
    for i, q in enumerate(v):
        for j, d in enumerate(('work/repaint', 'references_repaint')):
            f = P / d / f'{s}_{q}.png'
            if f.exists(): w.paste(Image.open(f).convert('RGB').resize((620, 620), Image.LANCZOS), (620 * i, 620 * j))
    w.save(P / f'work/tmp/pairs_{s}.png')
