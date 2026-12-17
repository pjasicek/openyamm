"""Reviewer notes (round 2): alpha < 16 -> 0, alpha >= 240 -> 255, RGB zeroed under alpha 0.
Also reports (and drops) small components left after the threshold that are detached from the figure.
Usage: clean_masters.py <references_hd dir>  -> writes <dir>/clean/<name>.png and prints stats."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

src = Path(sys.argv[1])
out = src / 'clean'
out.mkdir(exist_ok=True)
for name in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
    im = np.array(Image.open(src / f'{name}.png').convert('RGBA'))
    a = im[..., 3].astype(np.int32)
    faint = int(((a > 0) & (a < 16)).sum())
    a[a < 16] = 0
    a[a >= 240] = 255
    lab, n = ndi.label(a > 0)
    sizes = ndi.sum(a > 0, lab, range(1, n + 1)) if n else np.array([])
    keep = np.zeros(n + 1, bool)
    if n:
        big = sizes.max()
        keep[1:] = sizes >= max(200, 0.002 * big)
    dropped = int(sizes[~keep[1:]].sum()) if n else 0
    a[~keep[lab]] = 0
    im[..., 3] = a.astype(np.uint8)
    im[a == 0, :3] = 0
    Image.fromarray(im).save(out / f'{name}.png')
    print(name, 'faint px', faint, 'components', n, 'kept', int(keep.sum()), 'dropped px', dropped,
          'opaque', int((a == 255).sum()), 'partial', int(((a > 0) & (a < 255)).sum()))
