"""stack.py out.png a.png b.png ...: pictures under each other, same width."""
import sys
from PIL import Image
a = [Image.open(x).convert('RGB') for x in sys.argv[2:]]; W = min(2400, max(i.width for i in a)); a = [i.resize((W, i.height * W // i.width)) for i in a]
o = Image.new('RGB', (W, sum(i.height for i in a))); y = 0
for i in a: o.paste(i, (0, y)); y += i.height
o.save(sys.argv[1])
