"""The native standing frame in its three palettes (tiers A, B, C) and the colours of the recoloured cloth -> review/inputs/native_tiers.png"""
import json, numpy as np
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; C = P.parent; REPO = C.parents[1]; src = json.load(open(C / 'mm7_m294/sources.json'))['sources']; ID = json.load(open(C / 'mm7_m294/variants.json'))['regions'][0]['palette_indices']; T = []
pal = {p: np.frombuffer(open(REPO / f'assets_dev/worlds/mm7/textures/pal{p}.act', 'rb').read()[:768], np.uint8).reshape(256, 3) for p in (295, 296, 297)}
for t, p in zip('ABC', pal):
    q = []
    for v in (0, 1): ix = np.asarray(Image.open(REPO / 'assets_legacy/sprites_mm7_monsters_20261021' / src[f'm294sa{v}']['path'])); im = pal[p][ix].copy(); im[ix == 0] = (96, 104, 112); T.append(Image.fromarray(im).resize((im.shape[1] * 4, im.shape[0] * 4), Image.NEAREST)); q.append(pal[p][ix[np.isin(ix, ID)]])
    q = np.concatenate(q); o = np.argsort(q.sum(1)); print(t, p, 'median', np.median(q, 0), *(f'{k} %: {q[o[int(len(o) * k / 100)]]}' for k in (10, 50, 80, 95)))
o = Image.new('RGB', (sum(x.width for x in T), max(x.height for x in T)), (96, 104, 112)); x = 0
for i in T: o.paste(i, (x, o.height - i.height)); x += i.width
o.save(P / 'review/inputs/native_tiers.png'); print(o.size)
