"""Which colours each tier has in the native palettes. python3 tiers.py -> work/clay/tiers.png: the standing sprite in palettes 50, 220, 221, enlarged, and the palette entries that differ."""
from pathlib import Path
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[1]; T = P.parents[2] / 'assets_source/textures/native_mm6_mm8/mm7/textures'; pal = {k: np.frombuffer((T / f'pal{k}.act').read_bytes()[:768], np.uint8).reshape(-1, 3).astype(int) for k in ('050', '220', '221')}
rows = []
for n in ('sa0', 'sa1', 'sa4'):
    im = np.array(Image.open(P.parent / f'mm7_m218/native/m218{n}.png').convert('RGBA')).astype(int); d = np.abs(im[..., None, :3] - pal['220'][None, None]).sum(-1); ix = d.argmin(-1); print(n, 'colours not in palette 220 (the one it was saved in):', int(((d.min(-1) > 0) & (im[..., 3] > 0)).sum())); out = []
    for k in pal: q = np.where(im[..., 3:] > 0, pal[k][ix], [92, 98, 106]); out.append(Image.fromarray(q.astype('uint8')).resize((im.shape[1] * 5, im.shape[0] * 5), 0))
    rows.append(out); b = ix[im[..., 3] > 0]
    for k in ('050', '221'): ch = np.flatnonzero(np.abs(pal[k] - pal['220']).sum(1) > 0); print(k, 'entries that differ', len(ch), 'pixels', int(np.isin(b, ch).sum()), 'of', len(b), 'rows of the picture', np.flatnonzero((np.isin(ix, ch) & (im[..., 3] > 0)).any(1))[[0, -1]].tolist())
w = sum(max(r[i].width for r in rows) for i in range(3)); s = Image.new('RGB', (w * 1, sum(r[0].height for r in rows)), (92, 98, 106)); y = 0
for r in rows:
    x = 0
    for i, im in enumerate(r): s.paste(im, (x, y)); x += w // 3
    y += r[0].height
s.save(P / 'work/clay/tiers.png'); print(s.size)
ix = np.abs(np.array(Image.open(P.parent / 'mm7_m218/native/m218sa1.png').convert('RGB')).astype(int)[..., None, :] - pal['220']).sum(-1).argmin(-1); ch = np.flatnonzero(np.abs(pal['050'] - pal['220']).sum(1) + np.abs(pal['221'] - pal['220']).sum(1)); print('entries', ch.tolist())
for k in pal: print(k, 'mean of the changed entries', pal[k][ch].mean(0).round(0).tolist(), 'brightest', pal[k][ch][pal[k][ch].sum(1).argmax()].tolist())
