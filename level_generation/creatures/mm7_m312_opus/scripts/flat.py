"""flat.py: plain colour per material (stripes, cords, eyelets, piping from the number bake) on the frozen UVs -> work/<set>_flat.png, the ground of the paint-over renders."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import raster
P = Path(__file__).resolve().parents[1]; IDS = json.loads((P / 'work/ids.json').read_text()); names = [str(x) for x in np.load(P / 'work/frozen/rig.npz')['parts']]; N = 2048
V, W_, SK, GO = (98, 45, 152), (206, 202, 194), (206, 152, 126), (190, 140, 50)
COL = dict(Skin=SK, Hand=SK, Eyes=(225, 222, 215), Mouth=(60, 20, 20), Hair=(222, 184, 96), Bun=(222, 184, 96), Ringlets=(222, 184, 96), Pearls=(232, 222, 226), Gold=GO, Bodice=V, Skirt=V, Gusset=V, Stripes=V, Cords=V, Piping=(84, 36, 134), Seam=(70, 30, 112), Sleeve=W_, Cuff=W_, Frill=W_, Apron=W_, Band=W_, Pocket=W_, Bow=W_, Lace=(84, 58, 38), Eyelets=GO, Scissors=(120, 118, 114), Shoe=(74, 50, 36), Leg=W_)
if __name__ == '__main__':
    for which in ('Head', 'Body'):
        R = raster.load(which, N); own = R['part'] >= 0; a = np.zeros((N, N, 3), 'f4'); base = np.array([COL[n.split('.')[0]] for n in names], 'f4'); a[own] = base[R['part'][own]]
        i = np.asarray(Image.open(P / f'work/{which}_id.png').convert('L').resize((2 * N, 2 * N), Image.NEAREST)).astype(int); out = np.zeros((*i.shape, 3), 'f4'); near = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); a = a[tuple(near)].repeat(2, 0).repeat(2, 1)
        k = np.round(i / 4).astype(int) - 1; tab = np.array([COL[n.split('.')[0]] for n in IDS], 'f4'); ok = (k >= 0) & (k < len(IDS)) & (np.abs(i - (k + 1) * 4) < 1); a[ok] = tab[k[ok]]
        Image.fromarray(a.astype('u1')).resize((N, N), Image.BOX).save(P / f'work/{which}_flat.png'); print(which, 'numbered', round(float(ok[own.repeat(2, 0).repeat(2, 1)].mean()), 3))
