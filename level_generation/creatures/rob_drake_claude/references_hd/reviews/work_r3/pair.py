import sys

from PIL import Image

# pair.py base master fill_map dst x0 y0 x1 y1 scale : base | master | master with fill map tinted
base, master, fill, dst = sys.argv[1:5]
x0, y0, x1, y1 = (int(v) for v in sys.argv[5:9])
scale = float(sys.argv[9])


def grey(p):
    im = Image.open(p).convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    return bg


b = grey(base).crop((x0, y0, x1, y1))
m = grey(master).crop((x0, y0, x1, y1))
f = Image.open(fill).convert('RGBA').crop((x0, y0, x1, y1))
mf = m.copy()
fr = f.convert('RGB')
mask = fr.getchannel('G').point(lambda v: 170 if v > 150 else 0)
tint = Image.new('RGBA', f.size, (255, 0, 255, 0))
tint.putalpha(mask)
mf.alpha_composite(tint)
w, h = b.size
out = Image.new('RGB', (w * 3 + 20, h), (255, 0, 255))
out.paste(b.convert('RGB'), (0, 0))
out.paste(m.convert('RGB'), (w + 10, 0))
out.paste(mf.convert('RGB'), (2 * w + 20, 0))
out = out.resize((int(out.width * scale), int(out.height * scale)), Image.LANCZOS)
out.save(dst)
