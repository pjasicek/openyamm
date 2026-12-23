"""Painted pictures over their renders, side by side for checking: pair.py <set> [view ...] -> work/tmp/pair_<set>.png"""
import sys
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; s = sys.argv[1]; vs = sys.argv[2:] or sorted(p.stem.split('_', 1)[1] for p in (P / 'references_repaint').glob(f'{s}_*.png')); k = 720; o = Image.new('RGB', (k * len(vs), 2 * k))
for i, v in enumerate(vs): o.paste(Image.open(P / f'work/repaint/{s}_{v}.png').convert('RGB').resize((k, k), 1), (i * k, 0)); o.paste(Image.open(P / f'references_repaint/{s}_{v}.png').convert('RGB').resize((k, k), 1), (i * k, k))
o.save(P / f'work/tmp/pair_{s}.png')
