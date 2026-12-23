"""The standing sprite in its three native palettes (37, 38, 39 = tiers A, B, C): review/inputs/native_tiers.png and the colour ramps of robe and banners
(palette entries used by the standing views, by brightness) in work/native_ramps.json; colours of gold, skin and collar for grading."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[1]; C = P.parent; R = P.parents[2]; pal = [np.fromfile(R / f'assets_dev/worlds/mm7/textures/pal{k:03d}.act', 'u1')[:768].reshape(256, 3) for k in (37, 38, 39)]; L = np.array([.2126, .7152, .0722])
var = {r['channel']: r['native_indices'] for r in json.loads((C / 'mm7_m170/variants.json').read_text())['variants'][0]['regions']}; ims = []; cnt = np.zeros(256, int); W = []
for v in range(5):
    a = np.array(Image.open(C / f'mm7_m170/native/m170sa{v}.png').convert('RGBA')); m = a[..., 3] > 0; i = ((a[..., None, :3].astype(int) - pal[0][None, None]) ** 2).sum(-1).argmin(-1); cnt += np.bincount(i[m], minlength=256)
    if v in (0, 1, 4): W.append((i, m))
for p in pal: ims.append(np.concatenate([np.where(m[..., None], p[i], (70, 74, 80)).astype('u1') for i, m in W], 1))
Image.fromarray(np.kron(np.concatenate(ims, 1), np.ones((2, 2, 1), 'u1'))).save(P / 'review/inputs/native_tiers.png'); out = {}
for ch, ids in var.items():
    ids = np.array(ids); o = ids[np.argsort(pal[0][ids] @ L)]; print('region', ch, 'indices', ids.min(), ids.max(), 'pixels', cnt[ids].sum())
    for t, p in zip('abc', pal):
        c = np.repeat(p[o], np.maximum(cnt[o], 0), 0); print(' ', t, [np.percentile(c, k, axis=0).round().astype(int).tolist() for k in (5, 25, 50, 75, 95)]); out[f'{ch}{t}'] = p[o].tolist()
    out[f'{ch}n'] = cnt[o].tolist()
(P / 'work/native_ramps.json').write_text(json.dumps(out)); a, m = W[0]; H = np.nonzero(m.any(1))[0]; print('front rows', H.min(), H.max(), 'cols', np.nonzero(m.any(0))[0][[0, -1]]); print('changed entries', [int(k) for k in np.nonzero((pal[0] != pal[1]).any(1) | (pal[0] != pal[2]).any(1))[0]])
