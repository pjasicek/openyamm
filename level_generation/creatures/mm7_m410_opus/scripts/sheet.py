"""sheet.py out.png columns size file...: pictures side by side"""
import sys
from PIL import Image
o, n, s = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); F = sys.argv[4:]; im = [Image.open(f).convert('RGB') for f in F]; h = max(round(i.height * s / i.width) for i in im); S = Image.new('RGB', (n * s, h * ((len(F) + n - 1) // n)))
for k, i in enumerate(im): S.paste(i.resize((s, round(i.height * s / i.width)), Image.LANCZOS), (k % n * s, k // n * h))
S.save(o)
