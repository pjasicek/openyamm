"""native_sheet.py out scale gamma name[:x0-y0-x1-y1] ... : raw bitmaps enlarged (nearest), cropped to their alpha or to a box, brightened by gamma; grid lines every 10 px if GRID in ARG."""
import sys, os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
C = Path(__file__).resolve().parents[2]; P = Path(__file__).resolve().parents[1]; o, k, g = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); ims = []
for a in sys.argv[4:]:
    n, *b = a.split(':'); im = Image.open(C / f'mm6_natm/native/natm{n}.png').convert('RGBA'); A = np.asarray(im); al = A[..., 3] > 0; y, x = np.nonzero(al.any(1))[0], np.nonzero(al.any(0))[0]; bx = tuple(map(int, b[0].split('-'))) if b else (x[0] - 2, y[0] - 2, x[-1] + 3, y[-1] + 3); print(n, im.size, 'alpha box', x[0], y[0], x[-1], y[-1])
    q = im.crop(bx); B = np.asarray(q).astype(float); B[..., :3] = 255 * (B[..., :3] / 255) ** (1 / g); bg = np.full(B.shape[:2] + (3,), 105.); bg = np.where(B[..., 3:] > 0, B[..., :3], bg); q = Image.fromarray(bg.astype('u1')).resize((bg.shape[1] * k, bg.shape[0] * k), Image.NEAREST); d = ImageDraw.Draw(q); d.text((4, 3), a, fill=(255, 255, 0))
    if 'GRID' in os.environ.get('ARG', ''):
        for t in range(bx[0] + -bx[0] % 10, bx[2], 10): d.line([((t - bx[0]) * k, 0), ((t - bx[0]) * k, q.height)], fill=(0, 90, 160)); d.text(((t - bx[0]) * k + 1, 14), str(t), fill=(0, 255, 255))
        for t in range(bx[1] + -bx[1] % 10, bx[3], 10): d.line([(0, (t - bx[1]) * k), (q.width, (t - bx[1]) * k)], fill=(0, 90, 160)); d.text((1, (t - bx[1]) * k), str(t), fill=(0, 255, 255))
    ims.append(q)
W = sum(i.width + 6 for i in ims); H = max(i.height for i in ims); S = Image.new('RGB', (W, H)); x = 0
for i in ims: S.paste(i, (x, H - i.height)); x += i.width + 6
S.save(P / o); print(S.size)
