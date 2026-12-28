"""Plain colours that only tell the materials apart for the painter: work/uv2/<set>_flat.png. flat.py [set ...]"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
import geo
COL = dict(skin=(150, 86, 56), hair=(176, 172, 160), eye=(190, 180, 166), iris=(96, 72, 48), pupil=(24, 20, 18), gold=(168, 124, 62), steel=(74, 70, 68), horn=(168, 134, 92), hide=(104, 86, 70), mail=(112, 98, 80), leather=(70, 46, 38), ring=(150, 122, 82), linen=(204, 196, 176), violet=(78, 58, 98), bracer=(48, 112, 62), silver=(168, 170, 168), iron=(92, 88, 86), boot=(68, 54, 48), cord=(56, 50, 54), shaft=(96, 66, 46), wood=(172, 126, 84), yew=(190, 146, 88))
if __name__ == '__main__':
    for w in sys.argv[1:] or geo.SETS:
        q = geo.load(w); R = geo.raster(w, 2 * geo.SIZE[w] if w != 'Body' else 2048); own = R['face'] >= 0; near = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); c = np.array([COL[m] for m in q['mat']], 'u1')[R['face']]; Image.fromarray(c[tuple(near)]).save(geo.U / f'{w}_flat.png'); print('FLAT', w, 'texels used', round(float(own.mean()), 3))
