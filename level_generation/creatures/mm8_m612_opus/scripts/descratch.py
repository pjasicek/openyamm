"""descratch.py [set_view ...]: removes the thin pale scratch lines the painter strewed over the green and grey skin (each view has its own, so they would add up to dozens of parallel ones). Reads
references_repaint/<name>.png (kept once in references_repaint/raw/), fills each line from the skin beside it, with the grain of a place next to it. Bone, teeth, eyes and the pale skin are left alone."""
import shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd
P = Path(__file__).resolve().parents[1]; R = P / 'references_repaint'; (R / 'raw').mkdir(exist_ok=True); G = nd.gaussian_filter
for n in (sys.argv[1:] or sorted(p.stem for s in ('trunk', 'legs', 'arms', 'feet', 'tail', 'hands', 'face') for p in R.glob(s + '_*.png'))):
    src = R / f'raw/{n}.png'
    if not src.exists() or (R / f'{n}.png').stat().st_mtime > src.stat().st_mtime + 1 and '--raw' not in sys.argv: shutil.copy(R / f'{n}.png', src)
    a = np.asarray(Image.open(src).convert('RGB'), 'f4'); med = np.stack([nd.median_filter(a[..., c], 21) for c in range(3)], -1); d = a - med; green = (med[..., 1] > med[..., 0] + 14) & (med[..., 1] > med[..., 2] - 4)
    rr = a[..., 0] / np.maximum(a[..., 1], 20); mr = med[..., 0] / np.maximum(med[..., 1], 20); hit = green & (d[..., 0] > 18) & (rr > mr + np.where(mr > .62, .11, .2)); hit &= ~nd.binary_dilation(a[..., 2] > a[..., 1] + 14, iterations=14); big = nd.binary_closing(hit, iterations=2); lab, k = nd.label(big, np.ones((3, 3))); m = np.zeros(hit.shape, bool)
    for i, s in enumerate(nd.find_objects(lab), 1):
        q = lab[s] == i; y, x = np.nonzero(q); c = np.linalg.eigvalsh(np.cov(np.stack([y, x]))) if len(y) > 8 else [1, 1]; L = 3.5 * np.sqrt(max(c[1], 0)); w = 3.5 * np.sqrt(max(c[0], .05))
        if L > 11 and L > 3.2 * w: m[s] |= q
    m = nd.binary_dilation(m, np.ones((3, 3)), iterations=3); ok = ~m & (np.abs(d).max(2) < 60)
    if m.any():
        base = np.stack([G(a[..., c] * ok, 6) / np.maximum(G(ok.astype('f4'), 6), 1e-3) for c in range(3)], -1); hi = a - base; t = np.stack([nd.shift(hi[..., c], (17, -13), order=0, mode='nearest') for c in range(3)], -1); u = np.stack([nd.shift(hi[..., c], (-19, 15), order=0, mode='nearest') for c in range(3)], -1); mt = nd.shift(m, (17, -13), order=0) | (np.abs(t).max(2) > 45); f = np.where(mt[..., None], np.where((np.abs(u).max(2) > 45)[..., None], 0, u), t); al = G(m.astype('f4'), .8)[..., None]; a = a * (1 - al) + (base + f) * al
    out = R / f'{n}.png'; Image.fromarray(a.clip(0, 255).astype('u1')).save(out); shutil.copystat(out, src); print(n, 'lines', int(nd.label(m)[1]), 'texels', int(m.sum()))
