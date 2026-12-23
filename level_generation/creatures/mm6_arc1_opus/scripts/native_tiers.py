"""Native colours of the dyed cloth (sleeves, trousers) of the three tiers, from the native standing and walking frames in the palettes 660, 661, 662: percentiles by brightness."""
from pathlib import Path
from PIL import Image
import numpy as np
P = Path(__file__).resolve().parents[1]; N = P.parent / 'mm6_arc1/native_variants'; q = {k: [[], [], []] for k in ('sleeve', 'trousers', 'choker')}
for f in sorted(N.glob('arc1*_660.png')):
    im = [np.asarray(Image.open(str(f).replace('_660', f'_{t}')).convert('RGBA')).astype(int) for t in (660, 661, 662)]
    if f.stem[4:6] != 'st' and f.stem[4:5] not in 's': continue
    a = im[0]; m = (np.abs(a[..., :3] - im[1][..., :3]).max(2) > 8) & (a[..., 3] > 0)
    if m.sum() < 50: continue
    ys = np.nonzero(a[..., 3])[0]; top, h = ys.min(), np.ptp(ys) + 1; y = (np.mgrid[:a.shape[0], :a.shape[1]][0] - top) / h
    for k, (lo, hi) in dict(choker=(.12, .16), sleeve=(.17, .36), trousers=(.40, .60)).items():
        s = m & (y >= lo) & (y < hi); [q[k][i].append(im[i][..., :3][s]) for i in range(3)]
for k, v in q.items():
    v = [np.concatenate(x) if x else np.zeros((0, 3)) for x in v]
    if not len(v[0]): print(k, 'none'); continue
    o = np.argsort(v[0].sum(1)); print(k, len(o), *['ABC'[i] + ' ' + str([v[i][o[int(p * (len(o) - 1))] if False else o[int(p * len(o)) : max(int(p * len(o)) + 1, int((p + .1) * len(o)))]].mean(0).round().astype(int).tolist() for p in (.05, .3, .45, .7, .88)]) for i in range(3)])
