"""Save alpha masks side by side (half size). Usage: amask.py <out> <img>..."""
import sys
from PIL import Image

ims = [Image.open(p).convert("RGBA").getchannel("A") for p in sys.argv[2:]]
w, h = ims[0].size
out = Image.new("L", (len(ims) * (w // 2 + 8), h // 2), 128)
for i, a in enumerate(ims):
    out.paste(a.resize((w // 2, h // 2)), (i * (w // 2 + 8), 0))
out.save(sys.argv[1])
