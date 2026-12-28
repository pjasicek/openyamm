"""sheet.py out.png cell per_row file ...: pictures side by side for a look"""
import sys
from PIL import Image
o, s, k, *f = sys.argv[1:]; s, k = int(s), int(k); im = Image.new('RGB', (s * min(k, len(f)), s * -(-len(f) // k)))
for i, x in enumerate(f): a = Image.open(x).convert('RGB'); a.thumbnail((s, s), Image.LANCZOS); im.paste(a, (s * (i % k), s * (i // k)))
im.save(o)
