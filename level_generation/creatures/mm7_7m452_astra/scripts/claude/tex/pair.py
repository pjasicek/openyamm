"""pair.py out.png width <set_view> ...: render above, painting below"""
from PIL import Image
import sys
from pathlib import Path
P = Path(__file__).resolve().parents[3]; w = int(sys.argv[2]); n = sys.argv[3:]; o = Image.new('RGB', (w * len(n), 2 * w))
for i, s in enumerate(n):
    for r, d in enumerate((P / 'work/tex/views', P / 'references_repaint')):
        f = d / (s + '.png')
        if f.exists(): o.paste(Image.open(f).convert('RGB').resize((w, w), Image.LANCZOS), (i * w, r * w))
o.save(sys.argv[1])
