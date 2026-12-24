"""sheet.py <out.png> <cell px> <picture ...>: pictures side by side, up to four in a row"""
import sys
from PIL import Image
o, s, f = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; n = min(len(f), 4); r = -(-len(f) // n); im = Image.new('RGB', (n * s, r * s), (60, 60, 60))
for i, q in enumerate(f): a = Image.open(q).convert('RGB'); a.thumbnail((s, s)); im.paste(a, (i % n * s, i // n * s))
im.save(o); print(im.size)
