#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (druid B review): remove a pale halo around a figure. Pixels with alpha below 16 become fully
transparent; the semi-transparent edge pixels (alpha 16-229) take the colour of the nearest solid pixel (alpha >= 230),
so the pale fringe Codex painted along the outline goes, the outline (alpha) stays. The previous file goes to
<dir>/raw/pre_halo/<name>.

    l1_edge_decontam.py <png> ...
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

for p in map(Path, sys.argv[1:]):
    keep = p.parent / "raw/pre_halo" / p.name
    keep.parent.mkdir(parents=True, exist_ok=True)
    if not keep.exists():
        shutil.copy2(p, keep)
    im = np.asarray(Image.open(keep).convert("RGBA")).copy()
    a = im[..., 3]
    solid = a >= 230
    edge = (a >= 16) & ~solid
    idx = ndimage.distance_transform_edt(~solid, return_distances=False, return_indices=True)
    im[edge, :3] = im[idx[0][edge], idx[1][edge], :3]
    im[a < 16] = 0
    Image.fromarray(im).save(p)
    print(f"{p.name}: {int(edge.sum())} edge px recoloured from the solid paint, {int(((a > 0) & (a < 16)).sum())} faint px cleared")
