"""paint_sheet.py <out.png> <cols> <cell px> set_view ...: painted pictures and, with r:set_view, their renders side by side."""
import sys
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; out, cols, k = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); n = sys.argv[4:]; im = Image.new('RGB', (cols * k, -(-len(n) // cols) * k))
for i, x in enumerate(n): f = P / 'work/repaint' / f'{x[2:]}.png' if x.startswith('r:') else P / 'references_repaint' / f'{x}.png'; im.paste(Image.open(f).convert('RGB').resize((k, k), Image.LANCZOS), (i % cols * k, i // cols * k))
im.save(P / out)
