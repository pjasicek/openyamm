"""How two RGBA master PNGs differ: sizes, alpha IoU, mean RGB difference on shared visible pixels, bbox of changes.
Usage: diff_masters.py <a.png> <b.png> [<a2.png> <b2.png> ...]"""
import sys

import numpy as np
from PIL import Image

args = sys.argv[1:]
for a_path, b_path in zip(args[0::2], args[1::2]):
    A = Image.open(a_path).convert('RGBA')
    B = Image.open(b_path).convert('RGBA')
    print(a_path.split('/')[-1], A.size, '|', b_path.split('/')[-1], B.size)
    if A.size != B.size:
        B = B.resize(A.size, Image.Resampling.LANCZOS)
    a = np.asarray(A).astype(np.int32)
    b = np.asarray(B).astype(np.int32)
    va, vb = a[..., 3] > 127, b[..., 3] > 127
    iou = (va & vb).sum() / max((va | vb).sum(), 1)
    both = va & vb
    d = np.abs(a[..., :3] - b[..., :3]).mean(-1)
    changed = both & (d > 24)
    ys, xs = np.nonzero(changed | (va ^ vb))
    box = (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None
    print(f'  alpha IoU {iou:.4f}, mean |rgb| on shared {d[both].mean():.2f}, changed px {int(changed.sum())},'
          f' alpha-only px {int((va ^ vb).sum())}, change bbox {box}')
