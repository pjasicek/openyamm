"""stack.py out.png width a.png b.png ... : pictures under each other"""
import sys
from PIL import Image
a = [Image.open(x).convert('RGB') for x in sys.argv[3:]]; w = int(sys.argv[2]); a = [i.resize((w, i.height * w // i.width), 1) for i in a]; o = Image.new('RGB', (w, sum(i.height for i in a))); y = 0
for i in a: o.paste(i, (0, y)); y += i.height
o.save(sys.argv[1])
