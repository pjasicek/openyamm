"""gutter_check.py: on the maps, how many texels of the two-texel rim outside the UV islands lie more than 16 levels outside the range of the painted texels within three texels (a gap or a foreign colour that filtering would pull in), and which maps the export really carries."""
import sys; from pathlib import Path; import numpy as np; from PIL import Image
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, uv_triangles; from scipy import ndimage
import os; G = P / os.environ.get('GLB', 'export/mm8_m456_opus.glb'); MP = P / os.environ.get('MAPS', 'work/maps'); raw = G.read_bytes()
for mat, maps in (('M456_A', ('m456_basecolor', 'm456_normal', 'm456_orm', 'm456_region_mask')), ('M456Head', ('m456_head_basecolor', 'm456_head_normal', 'm456_head_orm'))):
    uv = uv_triangles(str(G), mat)
    for m in maps:
        f = MP / f'{m}.png'; a = np.asarray(Image.open(f)); c = coverage(uv, *a.shape[:2]); b = a.reshape(*a.shape[:2], -1).astype(int); rim = ndimage.binary_dilation(c, iterations=2) & ~c; o = np.zeros(c.shape, int)
        for k in range(b.shape[2]): hi = ndimage.maximum_filter(np.where(c, b[..., k], -999), 7); lo = ndimage.minimum_filter(np.where(c, b[..., k], 999), 7); o = np.maximum(o, np.maximum(b[..., k] - hi, lo - b[..., k]))
        print(m, a.shape, 'covered %.1f%%' % (100 * c.mean()), 'rim', int(rim.sum()), 'off', int(((o > 16) & rim).sum()), 'worst', int(o[rim].max()), 'in the export:', f.read_bytes() in raw)
