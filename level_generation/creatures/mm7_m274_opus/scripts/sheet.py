"""sheet.py <out.jpg> <columns> <height> <picture ...> : pictures side by side"""
import sys
from PIL import Image
n, h = int(sys.argv[2]), int(sys.argv[3]); I = [Image.open(p).convert('RGB') for p in sys.argv[4:]]; I = [i.resize((round(i.width * h / i.height), h), Image.LANCZOS) for i in I]; w = max(i.width for i in I); S = Image.new('RGB', (w * n, h * ((len(I) + n - 1) // n)), (40, 40, 40))
for k, i in enumerate(I): S.paste(i, (k % n * w, k // n * h))
S.save(sys.argv[1], quality=92); print(sys.argv[1], S.size)
