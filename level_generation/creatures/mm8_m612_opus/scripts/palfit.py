"""palfit.py: the native palettes against each other: every palette entry of the standing pictures in tiers a, b, c, by brightness -> which entries keep their colour and what the changing ones become (work/palfit.json)"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[1]; R = P / 'review/lead_native/raw'; A = {}
for v in range(5):
    im = [np.asarray(Image.open(R / f'm612sa{v}_{t}.png').convert('RGBA')) for t in 'abc']; m = im[0][..., 3] > 0; ys, xs = np.nonzero(m); y0, y1 = ys.min(), ys.max(); h = (y1 - ys) / (y1 - y0)
    for y, x, q in zip(ys, xs, h): k = tuple(int(c) for i in im for c in i[y, x, :3]); A.setdefault(k, []).append(q)
K = np.array(list(A)); n = np.array([len(x) for x in A.values()]); low = np.array([np.mean(np.array(x) < .16) for x in A.values()]); L = K[:, :3] @ [.2126, .7152, .0722]; o = np.argsort(L); same = np.abs(K[:, :3] - K[:, 3:6]).max(1) + np.abs(K[:, :3] - K[:, 6:]).max(1) < 12
print(len(K), 'entries, unchanged', int(same.sum()))
for i in o[::max(1, len(o) // 70)]: print(K[i, :3], K[i, 3:6], K[i, 6:], n[i], round(float(low[i]), 2), '=' if same[i] else '')
json.dump(dict(K=K.tolist(), n=n.tolist(), low=low.tolist()), open(P / 'work/palfit.json', 'w'))
