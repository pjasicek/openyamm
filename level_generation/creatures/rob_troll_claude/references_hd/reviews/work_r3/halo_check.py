"""Where does low alpha lie: inside the base outline (see-through paint) or outside (halo)? Also writes a halo map."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

base_dir = Path(sys.argv[1])
work = Path(sys.argv[2])
for p in sys.argv[3:]:
    p = Path(p)
    img = np.asarray(Image.open(p).convert("RGBA")).astype(np.int32)
    a = img[..., 3]
    b = np.asarray(Image.open(base_dir / p.name).convert("RGBA"))[..., 3]
    bm = b > 127
    inner = ndimage.binary_erosion(bm, iterations=8)
    ring_out = ndimage.binary_dilation(bm, iterations=8) & ~bm
    far = ~ndimage.binary_dilation(bm, iterations=8)
    low = (a > 0) & (a < 250)
    lum = img[..., :3].mean(axis=2)
    for name, reg in [("inner(base eroded 8)", inner), ("edge ring in", bm & ~inner), ("ring out 8", ring_out),
                      ("far", far)]:
        sel = low & reg
        print(f"{p.parent.name}/{p.name} {name}: low px {int(sel.sum())}, a16+ {int((sel & (a >= 16)).sum())}, "
              f"mean a {a[sel].mean() if sel.any() else 0:.1f}, mean lum {lum[sel].mean() if sel.any() else 0:.0f}, "
              f"inner a<200 {int(((a < 200) & reg).sum())}")
    vis = np.zeros(a.shape + (3,), np.uint8)
    vis[bm] = (60, 60, 60)
    vis[low] = np.stack([np.clip(a[low] * 4, 0, 255), np.clip(lum[low], 0, 255), np.zeros(low.sum())], axis=1).astype(np.uint8)
    Image.fromarray(vis).save(work / f"halo_{p.parent.name}_{p.name}")
