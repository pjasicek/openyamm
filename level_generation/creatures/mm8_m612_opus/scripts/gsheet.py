"""gsheet.py <out> <columns> <width> [crop l,t,r,b in 0..1] pictures...: contact sheet of game pictures"""
import sys
from PIL import Image
o, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); a = sys.argv[4:]; box = (0, 0, 1, 1)
if ',' in a[0] and '/' not in a[0]: box = [float(x) for x in a.pop(0).split(',')]
I = [Image.open(f).convert('RGB') for f in a]; I = [i.crop([int(i.width * box[0]), int(i.height * box[1]), int(i.width * box[2]), int(i.height * box[3])]) for i in I]; I = [i.resize((w, round(w * i.height / i.width)), Image.LANCZOS) for i in I]; h = I[0].height
s = Image.new('RGB', (c * w, -(-len(I) // c) * h)); [s.paste(i, (k % c * w, k // c * h)) for k, i in enumerate(I)]; s.save(o, quality=92); print(o, s.size)
