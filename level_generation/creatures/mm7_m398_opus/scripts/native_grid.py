"""Native stand sprites enlarged with a pixel grid (y counted up from the soles, x from the middle of the picture): review/inputs/grid_<view>.png."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; N = P.parent / 'mm7_m398/native'; K = 7
for n in sys.argv[1:] or ['sa0', 'sa1', 'sa2', 'sa3', 'sa4']:
    im = Image.open(N / f'm398{n}.png').convert('RGBA'); a = np.array(im); m = a[..., 3] > 0; ys, xs = np.nonzero(m); y1, x0 = ys.max(), xs.min()
    im = im.crop((x0, ys.min(), xs.max() + 1, y1 + 1)); a = np.array(im).astype(float); a[..., :3] = 255 * (a[..., :3] / 255) ** .72; a[a[..., 3] == 0] = (105, 105, 105, 255)
    im = Image.fromarray(a.astype('uint8')).convert('RGB').resize((im.width * K, im.height * K), 0); H = im.height; o = Image.new('RGB', (im.width + 40, H + 20), (20, 20, 20)); o.paste(im, (40, 0)); d = ImageDraw.Draw(o)
    for y in range(0, H // K + 1, 10): d.line([(36, H - y * K), (o.width, H - y * K)], fill=(0, 255, 255) if y % 50 == 0 else (0, 110, 110)); d.text((4, H - y * K - 10), str(y), fill=(255, 255, 0))
    for x in range(0, im.width // K + 1, 10): d.line([(40 + x * K, 0), (40 + x * K, H)], fill=(120, 60, 120)); d.text((40 + x * K, H + 4), str(x), fill=(255, 255, 0))
    o.save(P / f'review/inputs/grid_{n}.png'); print(n, im.width // K, H // K)
