"""belly_outside.py [picture]: every map against the installed state (work/before_belly/project/maps): how many texels differ, and how many of them lie outside the belly; a picture of the differences."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd
P = Path(__file__).resolve().parents[1]; m = np.load(P / 'work/belly/mask.npy') | nd.binary_dilation(np.load(P / 'work/belly/paint.npz')['w'] > 0, iterations=5); own = np.load(P / 'work/raster_Body_2048.npz')['face'] >= 0; tiles = []
for f in sorted((P / 'work/before_belly/project/maps').glob('*.png')):
    a, b = (np.asarray(Image.open(q).convert('RGBA'), int) for q in (f, P / 'work/maps' / f.name)); d = np.abs(a - b).max(2); k = 2048 // len(d); q = m.reshape(len(d), k, len(d), k).any((1, 3)) if 'head' not in f.name and 'eye' not in f.name else np.zeros(d.shape, bool); u = own.reshape(len(d), k, len(d), k).any((1, 3)) if q.any() else d >= 0; gut = int(((d > 0) & ~q & ~u).sum()); o = (d > 0) & ~q & u; e = nd.distance_transform_edt(~q)[o] if q.any() else np.array([0]); print(f'{f.name:42s} differ {int((d > 0).sum()):7d}  outside {int(o.sum()):5d}  max there {int(d[o].max()) if o.any() else 0}, texels from the belly at most {e.max() if o.any() else 0:.1f}; empty gutter {gut}')
    if f.name in ('m472_basecolor.png', 'm472_normal.png', 'm472_orm.png'): t = np.zeros((*d.shape, 3), 'u1'); t[..., 0] = np.clip(d * 6, 0, 255); t[..., 1] = t[..., 2] = np.asarray(Image.open(f).convert('L')) // 4; ed = nd.binary_dilation(q) & ~q; t[ed] = [0, 160, 255]; t[o] = [255, 255, 0]; tiles.append(Image.fromarray(t).resize((1000, 1000)))
if len(sys.argv) > 1: s = Image.new('RGB', (3000, 1000)); [s.paste(t, (1000 * i, 0)) for i, t in enumerate(tiles)]; s.save(sys.argv[1])
