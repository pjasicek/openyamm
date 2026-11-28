"""Meshy-ready copies of Codex masters: alpha thresholded at 128 (Codex returns alpha <= 254 and a dark halo in the
transparent RGB), RGB outside set to neutral grey. Usage: clean_alpha.py <out dir> <png...>"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
for p in sys.argv[2:]:
    a = np.array(Image.open(p).convert('RGBA'))
    keep = a[..., 3] >= 128
    a[..., 3] = np.where(keep, 255, 0)
    a[~keep, :3] = 128
    Image.fromarray(a).save(out / Path(p).name)
    print(Path(p).name, f'{keep.mean():.1%} opaque')
