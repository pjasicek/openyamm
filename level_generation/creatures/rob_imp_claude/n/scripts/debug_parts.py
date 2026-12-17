"""Mesh parts of the cleaned Imp (the 'part' attribute): faces, head share, centroid box, connected pieces, and the
mean raw paint colour of each set over the part."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
HERE = Path(__file__).resolve().parents[1]; T = HERE / 'textures'
D = np.load(HERE / 'work/uv_v4_uv.npz')
co, tri, head, fpart = D['co'], D['tri'], D['head'], D['fpart']
c = co[tri].mean(1)
braw = np.asarray(Image.open(T / 'imp_raw_graded.png').convert('RGB'))
hraw = np.asarray(Image.open(T / 'imp_head_raw_graded.png').convert('RGB'))


def samp(img, uv):
    s = img.shape[0]
    x = np.clip((uv[:, 0] * s).astype(int), 0, s - 1); y = np.clip(((1 - uv[:, 1]) * s).astype(int), 0, s - 1)
    return img[y, x]


for p in np.unique(fpart):
    f = np.nonzero(fpart == p)[0]
    t = tri[f]; nv = co.shape[0]
    a = np.r_[t[:, 0], t[:, 1], t[:, 2]]; b = np.r_[t[:, 1], t[:, 2], t[:, 0]]
    n, lab = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(nv, nv)), directed=False)
    used = np.unique(t); pieces = len(np.unique(lab[used]))
    cb = samp(braw, D['UV'][f].mean(1)).mean(0).round(); ch = samp(hraw, D['HU'][f].mean(1)).mean(0).round()
    print('part', p, len(f), 'faces, head %d, pieces %d' % (head[f].sum(), pieces),
          'x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (c[f, 0].min(), c[f, 0].max(), c[f, 1].min(), c[f, 1].max(),
                                                     c[f, 2].min(), c[f, 2].max()), 'raw body', cb, 'raw head', ch)
