"""The standing sprite in its three native palettes (621, 622, 623 = tiers A, B, C) -> review/inputs/native_tiers.png and the median colours of vest, trousers and skin."""
from pathlib import Path
from PIL import Image
import numpy as np, sys
P = Path(__file__).resolve().parents[1]; C = P.parent; N = P.parents[2] / 'assets_legacy/sprites_mm8_monsters_20261019/assets_dev/engine/sprites'
pal = [np.frombuffer((C / f'mm8_m620_claude/source/palettes/pal{k}.act').read_bytes()[:768], np.uint8).reshape(256, 3) for k in (621, 622, 623)]; n = sorted(p for p in N.glob('m620*.bmp') if p.stem[4] in 'sS' and p.stem[6] == '0')[0]; a = np.array(Image.open(n)); ys, xs = np.nonzero(a); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
vest = (np.abs(pal[0].astype(int) - pal[1]).max(1) > 8) | (np.abs(pal[0].astype(int) - pal[2]).max(1) > 8); ims = []
for t, p in zip('ABC', pal):
    im = p[a].copy(); im[a == 0] = (70, 74, 80); ims.append(np.kron(im, np.ones((4, 4, 1), 'u1'))); c = p[a[(a > 0) & vest[a]]]; h = a.shape[0]; low = np.zeros_like(a, bool); low[int(.45 * h):int(.75 * h)] = True; q = p[a[(a > 0) & ~vest[a] & low]]; hd = np.zeros_like(a, bool); hd[int(.2 * h):int(.45 * h)] = True; s = p[a[(a > 0) & ~vest[a] & hd]]; f = lambda x: [np.percentile(x, k, axis=0).round().astype(int).tolist() for k in (15, 50, 85)]
    print(t, 'vest', f(c), 'legs', f(q), 'chest and arms', f(s))
Image.fromarray(np.concatenate(ims, 1)).save(P / 'review/inputs/native_tiers.png')
