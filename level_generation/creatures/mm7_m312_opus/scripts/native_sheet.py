"""Native m312 sprites: five views of the stand, all action frames from the front and side."""
from pathlib import Path
from PIL import Image
import numpy as np
P = Path(__file__).resolve().parents[1]; N = P.parent / 'mm7_m312/native'
names = sorted(p.stem for p in N.glob('m312*.png')); print(len(names), sorted({n[4:6] for n in names}))
def spr(n):
    im = Image.open(N / f'{n}.png')
    if im.mode == 'P': a = np.array(im); return np.array(im.convert('RGB')), a != 0
    a = np.array(im.convert('RGBA')); return a[..., :3], a[..., 3] > 0
def sheet(tag, cells, cols, S):
    ims = []
    for n in cells:
        rgb, m = spr(n); im = Image.fromarray(np.where(m[..., None], rgb, (70, 74, 80)).astype('u1'))
        ims.append(im.resize((im.width * S, im.height * S), Image.LANCZOS))
    w, h = max(i.width for i in ims), max(i.height for i in ims); o = Image.new('RGB', (cols * w, (len(ims) + cols - 1) // cols * h), (70, 74, 80))
    for i, im in enumerate(ims): o.paste(im, (i % cols * w + (w - im.width) // 2, (i // cols + 1) * h - im.height))
    o.save(P / f'review/inputs/native_{tag}.png'); print(tag, len(ims), o.size)
sheet('views', [f'm312sa{v}' for v in range(5)], 5, 4)
sheet('actions', [n for n in names if n[4] in 'afn' and n[-1] == '0'] + [n for n in names if n[4] == 'd' or n[4] == 'x'], 8, 2)
sheet('side', [n for n in names if n[4] in 'afnw' and n[-1] == '2'], 8, 2)
