"""Meshy uploads from the passed Imp masters (coordinator's notes, reviewers r2/r3): alpha >= 250 -> 255, <= 8 -> 0;
faint specks away from the body (alpha < 64 outside the body grown by 4 px) -> 0; RGB zeroed under alpha 0.
Masters are read only; uploads go to n/uploads/. Args: <masters dir> <uploads dir> <name.png> ..."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
src, dst = Path(sys.argv[1]), Path(sys.argv[2])
dst.mkdir(parents=True, exist_ok=True)
for name in sys.argv[3:]:
    a = np.array(Image.open(src / name).convert('RGBA'))
    al = a[..., 3].astype(np.int32)
    body = ndimage.binary_dilation(al >= 64, iterations=4)
    lab, n = ndimage.label(al >= 64)
    sizes = ndimage.sum(np.ones_like(al), lab, range(1, n + 1)) if n else []
    specks = int(((al > 0) & ~body).sum())
    al[~body] = 0
    al[al >= 250] = 255
    al[al <= 8] = 0
    a[..., 3] = al.astype(np.uint8)
    a[al == 0, :3] = 0
    Image.fromarray(a, 'RGBA').save(dst / name)
    big = sorted((int(s) for s in sizes), reverse=True)[:3]
    print('UPLOAD', name, 'opaque %.3f' % (al == 255).mean(), 'partial', int(((al > 0) & (al < 255)).sum()),
          'specks removed', specks, 'components>=64', n, 'largest', big)
