"""Native frame and my model at equal height, magnified, with a fine ruler over one part: ruler.py <out.png> <0..4 view> <z low> <z high> <u centre mm from the picture's middle, sprite> <same, model> <width mm>. Grid 50 mm, numbers in mm. Pixels are the native ones, not smoothed."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from PIL import Image, ImageDraw
from native import sprite
from show import frame, draw
o, i, z0, z1, us, um, w = sys.argv[1], int(sys.argv[2]), *map(float, sys.argv[3:8]); s = sprite(f'sa{i}', 0); v, _ = frame('Standing', 0); H = 1400.6; px = H / s.height; K = 3.0        # picture pixels per mm
a = np.asarray(s.resize((round(s.width * px * K), round(H * K)), Image.NEAREST).convert('RGBA')); bg = np.full(a.shape[:2] + (3,), (112, 115, 118), 'u1'); bg[a[..., 3] > 0] = a[a[..., 3] > 0][:, :3]; bg = np.clip(bg * 1.7, 0, 255).astype('u1')
mid = (v[:, 1].max() + v[:, 1].min()) / 2; m = (np.clip(draw(v, [0, -45, -90, -135, 180][i], 0, [0, mid, 100], size=H, res=round(H * K), ss=1), 0, 1) * 255).astype('u1'); out = []
for im, u in ((bg, us), (m, um)):
    c = Image.fromarray(im); cx = c.width / 2 + u * K; c = c.crop((round(cx - w / 2 * K), round((H - z1) * K), round(cx + w / 2 * K), round((H - z0) * K))); d = ImageDraw.Draw(c)
    for x in range(0, int(w) + 1, 10): d.line((x * K, 0, x * K, c.height), fill=(255, 220, 90) if x % 50 == 0 else (90, 90, 90)); x % 50 or d.text((x * K + 2, 1), str(x), fill=(255, 255, 0))
    for z in range(int(np.ceil(z0 / 50)) * 50, int(z1) + 1, 50): d.line((0, (z1 - z) * K, c.width, (z1 - z) * K), fill=(255, 220, 90)); d.text((2, (z1 - z) * K + 1), str(z), fill=(255, 255, 0))
    out.append(np.asarray(c))
Image.fromarray(np.hstack(out)).save(o)
