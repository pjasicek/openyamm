"""Same-height comparison: master front/side, native stand, detailed mesh, game mesh. cmp.py out.png"""
import sys; from pathlib import Path; from PIL import Image; import numpy as np
P = Path(__file__).resolve().parents[1]; H = 1100
def cut(im, bg=None, tol=22):
    a = np.array(im.convert('RGBA')).astype(int); m = a[..., 3] > 40 if (a[..., 3] < 40).any() else (np.abs(a[..., :3] - a[3, 3, :3]).max(-1) > tol); r = np.nonzero(m.sum(1) > 6)[0]; c = np.nonzero(m.sum(0) > 6)[0]; return im.convert('RGBA').crop((c[0], r[0], c[-1] + 1, r[-1] + 1))
row = []
for f in sys.argv[2:]: p, _, b = f.partition(':'); im = Image.open(P / p); row.append(cut(im.crop(tuple(map(int, b.split(',')))) if b else im))
row = [i.resize((round(i.width * H / i.height), H), Image.LANCZOS) for i in row]; W = sum(i.width + 40 for i in row); o = Image.new('RGB', (W, H + 40), (70, 75, 85)); x = 20
for i in row: o.paste(i, (x, 20), i); x += i.width + 40
o.save(P / sys.argv[1]); print(o.size, 'WROTE')
