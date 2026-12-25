"""native_sheet.py: raw sprites enlarged, with height ticks in metres (1.693 m tall), -> work/tmp/nat_*.png"""
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; N = P.parent / 'mm6_bar1/native'; K = 9
def load(n): im = Image.open(N / f'bar1{n}.png').convert('RGBA'); return im
def box(im): a = np.asarray(im)[..., 3] > 0; y = np.nonzero(a.any(1))[0]; x = np.nonzero(a.any(0))[0]; return x[0], y[0], x[-1] + 1, y[-1] + 1
if __name__ == '__main__':
    b = box(load('sta0')); print('sta0', load('sta0').size, b); mm = 1.693 / (b[3] - b[1]); print('m per px', mm)
    for v in range(5):
        im = load(f'sta{v}'); q = box(im); print(v, im.size, q); a = np.asarray(im.convert('RGBA')).astype(float); c = np.clip((a[..., :3] / 255) ** (1 / 1.35), 0, 1); m = a[..., 3:] > 0; c = np.where(m, c, .42); o = Image.fromarray((c * 255).astype('u1')).crop(q).resize(((q[2] - q[0]) * K, (q[3] - q[1]) * K), Image.NEAREST); g = ImageDraw.Draw(o)
        for h in np.arange(0, 1.75, .05): y = (1.693 - h) / mm * K + (q[3] - b[3]) * 0; g.line([(0, y), (12 if round(h * 20) % 2 else 26, y)], fill=(255, 255, 0)); round(h * 20) % 2 == 0 and g.text((28, y - 6), f'{h:.1f}', fill=(255, 255, 0))
        o.save(P / f'work/tmp/nat_sta{v}.png')
