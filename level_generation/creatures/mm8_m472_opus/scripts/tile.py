"""tile.py <out> <cols> <png>...: pictures side by side."""
import sys; from PIL import Image
I = [Image.open(x).convert('RGB') for x in sys.argv[3:]]; c = int(sys.argv[2]); h = max(i.height for i in I); w = max(i.width for i in I); r = (len(I) + c - 1) // c; o = Image.new('RGB', (w * c, h * r)); [o.paste(i, (k % c * w, k // c * h)) for k, i in enumerate(I)]; o.save(sys.argv[1]); print(o.size)
