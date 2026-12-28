"""Pictures old over/beside new with a label: pair.py out.png columns width x0,y0,x1,y1 label:file ..."""
import sys; from PIL import Image, ImageDraw
o, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); b = [float(x) for x in sys.argv[4].split(',')]; I = []
for a in sys.argv[5:]:
    l, f = a.split(':', 1); i = Image.open(f).convert('RGB'); W, H = i.size; i = i.crop((int(W * b[0]), int(H * b[1]), int(W * b[2]), int(H * b[3]))); i = i.resize((w, round(i.height * w / i.width)), Image.LANCZOS); ImageDraw.Draw(i).text((6, 4), l, fill=(255, 230, 90)); I.append(i)
h = I[0].height; S = Image.new('RGB', (c * (w + 6), ((len(I) + c - 1) // c) * (h + 6))); [S.paste(i, (k % c * (w + 6), k // c * (h + 6))) for k, i in enumerate(I)]; S.save(o)
