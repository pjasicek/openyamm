import sys

from PIL import Image

# bm.py base master dst x0 y0 x1 y1 [scale]: base above master, cropped, on grey
base, master, dst = sys.argv[1:4]
x0, y0, x1, y1 = (int(v) for v in sys.argv[4:8])
scale = float(sys.argv[8]) if len(sys.argv) > 8 else 1.0


def grey(p):
    im = Image.open(p).convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    return bg.crop((x0, y0, x1, y1)).convert('RGB')


b = grey(base)
m = grey(master)
out = Image.new('RGB', (b.width, b.height * 2 + 6), (255, 0, 255))
out.paste(b, (0, 0))
out.paste(m, (0, b.height + 6))
if scale != 1.0:
    out = out.resize((int(out.width * scale), int(out.height * scale)), Image.LANCZOS)
out.save(dst)
