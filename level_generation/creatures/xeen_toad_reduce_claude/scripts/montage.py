#!/usr/bin/env python3
"""montage.py out.png cols img... [--w 400] [--labels]: grid of images with file-name captions."""
import sys
from PIL import Image, ImageDraw
args = sys.argv[1:]; W = 400
if '--w' in args:
    i = args.index('--w'); W = int(args[i + 1]); del args[i:i + 2]
out, cols, imgs = args[0], int(args[1]), args[2:]
ims = [Image.open(p).convert('RGB') for p in imgs]
H = max(int(W * im.height / im.width) for im in ims)
rows = (len(ims) + cols - 1) // cols
sheet = Image.new('RGB', (cols * W, rows * (H + 18)), (20, 20, 20)); d = ImageDraw.Draw(sheet)
for k, (p, im) in enumerate(zip(imgs, ims)):
    x, y = k % cols * W, k // cols * (H + 18)
    sheet.paste(im.resize((W, int(W * im.height / im.width))), (x, y + 18)); d.text((x + 4, y + 3), p.split('/')[-1], fill=(230, 230, 230))
sheet.save(out)
