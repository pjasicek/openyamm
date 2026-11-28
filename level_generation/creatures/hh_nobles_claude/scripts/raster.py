"""Texel -> triangle raster of a locked layout (what compose_new.py reads as <approved>_raster<size>.npz), for sets
without an approved old map to resample (combined multi-GLB sets). Usage: raster.py <layout npz> <out prefix> <size>..."""
import sys

import numpy as np

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import texlib  # noqa: E402

layout = np.load(sys.argv[1])
for size in map(int, sys.argv[3:]):
    tri_id, bary = texlib.raster(layout['uv'], size)
    np.savez_compressed(f'{sys.argv[2]}_raster{size}.npz', tri_id=tri_id, bary=bary)
    print('RASTER', size, f'{(tri_id >= 0).mean():.1%} covered')
