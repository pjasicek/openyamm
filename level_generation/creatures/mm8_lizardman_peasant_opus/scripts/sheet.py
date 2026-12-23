import sys
from PIL import Image, ImageDraw
out, cols, crop, w = sys.argv[1], int(sys.argv[2]), [int(x) for x in sys.argv[3].split(',')], int(sys.argv[4]); fs = sys.argv[5:]; ims = []
for f in fs: im = Image.open(f).convert('RGB').crop(crop); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS); ImageDraw.Draw(im).text((5, 5), '/'.join(f.split('/')[-2:]), fill='white'); ims.append(im)
h = ims[0].height; r = -(-len(ims) // cols); S = Image.new('RGB', (cols * w, r * h))
for i, im in enumerate(ims): S.paste(im, (i % cols * w, i // cols * h))
S.save(out); print(S.size)
