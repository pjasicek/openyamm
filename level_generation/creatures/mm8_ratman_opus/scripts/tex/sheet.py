"""sheet.py <out> <px> <columns> <file ...>: pictures side by side"""
import sys
from PIL import Image
o, n, c, *f = sys.argv[1:]; n, c = int(n), int(c); s = Image.new('RGB', (c * n, -(-len(f) // c) * n))
for i, x in enumerate(f): s.paste(Image.open(x).convert('RGB').resize((n, n), Image.LANCZOS), (i % c * n, i // c * n))
s.save(o)
