"""patch_head.py: wipes the ends of the hanging fangs that the picture model painted onto the lower lip (four beige blobs) and the pale scratches on jaw and throat out of the head's base
colour: found by their colour against the skin round them, filled with scales copied from close by. Runs after compose.py; a second run finds nothing."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, binary_dilation, label, find_objects, median_filter
P = Path(__file__).resolve().parents[1]; f = P / 'work/maps/m400_head_basecolor.png'; im = np.asarray(Image.open(f).convert('RGB')).astype(float); a = im / 255; z = np.zeros(a.shape[:2], bool); warm = a[..., 0] - a[..., 2]; luma = a @ [.3, .59, .11]; base = gaussian_filter(luma, 9); near = lambda y0, y1, x0, x1: (slice(y0, y1), slice(x0, x1)); out = im.copy()
lip = near(350, 490, 765, 868); z[lip] = warm[lip] > -.01                       # blobs on the lower lip
for r in (near(370, 545, 640, 868), near(690, 800, 505, 602)): q = np.zeros_like(z); q[r] = (luma[r] > base[r] + .13) & (warm[r] > np.median(warm[r]) + .03); z |= q
z[350:372, 765:868] &= warm[350:372, 765:868] > .02; z = binary_dilation(z, iterations=3); lab, n = label(z); print('patches', n)
for i, s in enumerate(find_objects(lab)):
    m = lab == i + 1; h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
    if m.sum() < 25: continue
    y0, y1, x0, x1 = (383, 500, 660, 845) if s[0].start < 600 else (690, 860, 470, 590)      # fresh scales only from the middle of the same chart
    Y, X = np.nonzero(m); best = None; yy, xx = np.nonzero(binary_dilation(m, iterations=5) & ~z)
    for dy in range(-90, 91, 5):
        for dx in range(-90, 91, 5):
            if abs(dy) < h + 4 and abs(dx) < w + 4: continue
            u, v = Y + dy, X + dx
            if u.min() < y0 or v.min() < x0 or u.max() > y1 or v.max() > x1 or z[u, v].any() or (warm[u, v] > -.01).any(): continue
            c = np.abs(im[np.clip(yy + dy, 0, 1023), np.clip(xx + dx, 0, 1023)] - im[yy, xx]).mean() + .02 * (abs(dy) + abs(dx))
            if best is None or c < best[0]: best = (c, dy, dx)
    if best is None: print('no source for', s); continue
    k = gaussian_filter(binary_dilation(m, iterations=2).astype(float), 1.5)[..., None]; out = out * (1 - k) + np.roll(im, (-best[1], -best[2]), (0, 1)) * k; print(s[1].start, s[0].start, int(m.sum()), 'from', best[2], best[1])
Image.fromarray(out.round().clip(0, 255).astype('u1')).save(P / 'work/tmp/head_patched.png'); (P / 'work/tmp/head_patched.png').replace(f)
Image.fromarray(np.hstack([im[340:560, 560:880], out[340:560, 560:880], im[660:880, 440:640], out[660:880, 440:640]]).clip(0, 255).astype('u1')).resize((2080, 440)).save(P / 'work/tmp/patch_view.png')
