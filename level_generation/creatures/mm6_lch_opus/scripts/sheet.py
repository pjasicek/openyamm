"""sheet.py <out.png> <height> <cols> <images...>"""
import sys
from PIL import Image
o, h, c = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); I = [Image.open(x).convert('RGB') for x in sys.argv[4:]]; I = [i.resize((round(i.width * h / i.height), h), Image.LANCZOS) for i in I]; w = max(i.width for i in I); S = Image.new('RGB', (w * c, h * -(-len(I) // c)), (60, 60, 60)); [S.paste(i, (k % c * w, k // c * h)) for k, i in enumerate(I)]; S.save(o)
