"""Contact sheet of viewer shots. Args: <out png> <cols> <width per tile> <png...>"""
import sys
from PIL import Image, ImageDraw
out, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fs = sys.argv[4:]
ims = [Image.open(f).convert('RGB') for f in fs]; h = int(w * ims[0].height / ims[0].width)
rows = (len(ims) + cols - 1) // cols; S = Image.new('RGB', (cols * w, rows * (h + 16)), (24, 24, 24)); d = ImageDraw.Draw(S)
for i, (f, im) in enumerate(zip(fs, ims)):
    x, y = (i % cols) * w, (i // cols) * (h + 16); S.paste(im.resize((w, h), Image.LANCZOS), (x, y + 16)); d.text((x + 4, y + 2), f.split('/')[-1], fill=(230, 230, 230))
S.save(out); print('SHEET', out, S.size)
