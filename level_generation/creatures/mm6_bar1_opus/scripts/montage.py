"""montage.py out.png cell cols pictures...: a plain contact sheet"""
import sys; from PIL import Image
o, c, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); f = sys.argv[4:]; W = Image.new('RGB', (c * n, c * (-(-len(f) // n))), (40, 40, 40))
for i, x in enumerate(f): a = Image.open(x).convert('RGB'); a.thumbnail((c, c), Image.LANCZOS); W.paste(a, (i % n * c, i // n * c))
W.save(o)
