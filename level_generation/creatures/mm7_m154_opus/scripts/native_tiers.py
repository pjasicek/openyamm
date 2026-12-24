"""Native colours of the tunic in the three tiers: green entries of the native frames (palette 155) looked up in 156 (B) and 157 (C); percentiles by brightness of tier A. Everything else is the same in all tiers."""
from pathlib import Path
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; pal = [np.frombuffer((R / f'assets_source/textures/native_mm6_mm8/mm7/textures/pal{k}.act').read_bytes()[:768], 'u1').reshape(256, 3).astype(int) for k in (155, 156, 157)]
diff = np.flatnonzero((np.abs(pal[0] - pal[1]).max(1) > 6) | (np.abs(pal[0] - pal[2]).max(1) > 6)); print('entries that differ', len(diff), diff.min(), diff.max()); look = {tuple(c): i for i, c in reversed(list(enumerate(pal[0].tolist())))}; idx = []
for f in sorted((P.parent / 'mm7_m154/native').glob('m154a[a-f][0-4].png')):
    a = np.asarray(Image.open(f).convert('RGBA')).astype(int); c, n = np.unique(a[a[..., 3] > 0][:, :3], axis=0, return_counts=True); idx += [np.full(k, look[tuple(q)]) for q, k in zip(c.tolist(), n) if tuple(q) in look]
idx = np.concatenate(idx); t = idx[np.isin(idx, diff)]; print('tunic pixels', len(t)); L = pal[0][t] @ [.2126, .7152, .0722]; o = t[np.argsort(L)]
for q in (.05, .15, .3, .5, .7, .85, .95): k = o[int(q * len(o)): int(q * len(o)) + max(1, len(o) // 50)]; print(q, [p[k].mean(0).round().astype(int).tolist() for p in pal])
