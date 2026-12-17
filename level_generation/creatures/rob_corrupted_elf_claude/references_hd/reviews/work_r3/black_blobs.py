"""List opaque near-black blobs (alpha > 200, max RGB < 14) of 15+ px in each master: fill or conform holes."""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

for p in sys.argv[1:]:
    im = np.asarray(Image.open(p).convert("RGBA"))
    blk = (im[..., 3] > 200) & (im[..., :3].max(axis=2) < 14)
    lab, n = ndimage.label(blk)
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        size = int((lab[sl] == i).sum())
        if size >= 15:
            out.append((size, sl[1].start, sl[0].start, sl[1].stop, sl[0].stop))
    out.sort(reverse=True)
    print(p.split("creatures/")[-1], "black_px", int(blk.sum()), "blobs", out[:8])
