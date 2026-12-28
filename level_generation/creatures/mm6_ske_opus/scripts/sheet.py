"""sheet.py <set> [painted]: the renders of one set in a row, below them the painted pictures -> work/tmp/sheet_<set>.png"""
import sys
from PIL import Image
import sets
P = sets.P; s = sys.argv[1]; V = list(sets.SETS[s]['views']); K = 640; r = 2 if len(sys.argv) > 2 else 1; o = Image.new('RGB', (K * len(V), K * r))
for i, v in enumerate(V):
    for j, d in enumerate(('work/repaint', 'references_repaint')[:r]):
        f = P / d / f'{s}_{v}.png'
        if f.exists(): o.paste(Image.open(f).convert('RGB').resize((K, K), Image.LANCZOS), (K * i, K * j))
f = P / f'work/tmp/sheet_{s}.png'; o.save(f); print(f, o.size)
