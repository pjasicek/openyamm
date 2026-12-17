"""Tile phase correlation of gradient magnitude, base vs tier: where does the inner paint sit off the base?"""
import sys
import numpy as np
from PIL import Image

C = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'


def grad(p):
    x = np.array(Image.open(p).convert('RGBA')).astype(float)
    g = x[..., :3].mean(axis=2)
    a = x[..., 3] / 255
    gx = np.zeros_like(g)
    gy = np.zeros_like(g)
    gx[:, 1:-1] = g[:, 2:] - g[:, :-2]
    gy[1:-1] = g[2:] - g[:-2]
    m = np.hypot(gx, gy)
    # suppress outline edges: zero where alpha low or near its edge
    inner = a > 0.9
    from PIL import ImageFilter
    er = np.array(Image.fromarray((inner * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(9))) > 127
    return m * er, er


def phase(a, b):
    fa = np.fft.fft2(a - a.mean())
    fb = np.fft.fft2(b - b.mean())
    r = fa * np.conj(fb)
    r /= np.abs(r) + 1e-9
    c = np.real(np.fft.ifft2(r))
    i = np.unravel_index(np.argmax(c), c.shape)
    dy, dx = i
    if dy > a.shape[0] // 2:
        dy -= a.shape[0]
    if dx > a.shape[1] // 2:
        dx -= a.shape[1]
    return dx, dy, c.max()


def main():
    bp, tp = sys.argv[1], sys.argv[2]
    T = int(sys.argv[3]) if len(sys.argv) > 3 else 128
    gb, mb = grad(bp)
    gt, mt = grad(tp)
    h, w = gb.shape
    res = []
    for y in range(0, h - T + 1, T // 2):
        for x in range(0, w - T + 1, T // 2):
            cov = mb[y:y + T, x:x + T].mean()
            if cov < 0.5:
                continue
            dx, dy, pk = phase(gt[y:y + T, x:x + T], gb[y:y + T, x:x + T])
            res.append((x, y, dx, dy, pk))
    big = [r for r in res if np.hypot(r[2], r[3]) >= 6 and r[4] > 0.08]
    shifts = np.array([np.hypot(r[2], r[3]) for r in res if r[4] > 0.08])
    print(tp.split('creatures/')[-1], 'tiles', len(res), 'confident', len(shifts),
          'median_shift', round(float(np.median(shifts)), 1) if len(shifts) else None,
          'n>=6px', len(big))
    for r in big:
        print('   tile x%d y%d shift (%d,%d) peak %.2f' % r)


main()
