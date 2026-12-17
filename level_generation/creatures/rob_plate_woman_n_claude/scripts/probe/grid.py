"""Master crops with a pixel grid (every 25 px, labelled every 100) for reading landmarks. Args: <out> <png>..."""
import sys
from PIL import Image, ImageDraw
out = sys.argv[1]; ims = []
for p in sys.argv[2:]:
    im = Image.open(p).convert('RGB').crop((250, 250, 774, 774)); d = ImageDraw.Draw(im)
    for k in range(0, 524, 25):
        c = (255, 0, 0) if (k + 250) % 100 == 0 else (90, 90, 90)
        d.line([(k, 0), (k, 523)], fill=c); d.line([(0, k), (523, k)], fill=c)
        if (k + 250) % 100 == 0: d.text((k + 2, 2), str(k + 250), fill=(255, 255, 0)); d.text((2, k + 2), str(k + 250), fill=(255, 255, 0))
    ims.append(im.resize((786, 786)))
W = Image.new('RGB', (786 * len(ims), 786))
for i, im in enumerate(ims): W.paste(im, (786 * i, 0))
W.save(out)
