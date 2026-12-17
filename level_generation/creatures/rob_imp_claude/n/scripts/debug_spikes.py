"""Where are the pale dorsal spikes? Lists face groups behind the head (by part and head flag) with their mean colour
in the raw and final paints of both sets."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parents[1]; T = HERE / 'textures'
D = np.load(HERE / 'work/uv_v4_uv.npz')
hj = json.load(open(HERE / 'work/fit_v4.json'))['joints']['Bip01 Head']['world_blender']
co, tri, head, fpart = D['co'], D['tri'], D['head'], D['fpart']
c = co[tri].mean(1)
print('head joint', np.round(hj, 3))
sel = (c[:, 1] > hj[1] + 0.0) & (c[:, 2] > hj[2] - 0.05)
imgs = {k: np.asarray(Image.open(T / f).convert('RGB')) for k, f in
        (('braw', 'imp_raw_graded.png'), ('bfin', 'imp_basecolor.png'), ('hraw', 'imp_head_raw_graded.png'),
         ('hfin', 'imp_head_basecolor.png'))}


def sample(img, uv):
    s = img.shape[0]
    x = np.clip((uv[:, 0] * s).astype(int), 0, s - 1); y = np.clip(((1 - uv[:, 1]) * s).astype(int), 0, s - 1)
    return img[y, x].mean(0).round()


for p in np.unique(fpart[sel]):
    for h in (False, True):
        f = np.nonzero(sel & (fpart == p) & (head == h))[0]
        if len(f) == 0: continue
        uvb = D['UV'][f].mean(1); uvh = D['HU'][f].mean(1)
        print('part', p, 'head' if h else 'body', len(f), 'faces; z %.2f..%.2f' % (c[f, 2].min(), c[f, 2].max()),
              'body raw', sample(imgs['braw'], uvb), 'body final', sample(imgs['bfin'], uvb),
              'head raw', sample(imgs['hraw'], uvh), 'head final', sample(imgs['hfin'], uvh))
# pale faces in the final paints (per-face centroid sample)
for key, uvk, mask in (('bfin', 'UV', ~head), ('hfin', 'HU', head)):
    img = imgs[key]; s = img.shape[0]; uv = D[uvk].mean(1)
    x = np.clip((uv[:, 0] * s).astype(int), 0, s - 1); y = np.clip(((1 - uv[:, 1]) * s).astype(int), 0, s - 1)
    col = img[y, x].astype(float); pale = mask & (col.max(1) > 120)
    f = np.nonzero(pale)[0]
    print(key, 'pale faces', len(f), 'parts', np.unique(fpart[f], return_counts=True),
          'centroid ranges x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (*(c[f, 0].min(), c[f, 0].max()), *(c[f, 1].min(), c[f, 1].max()), *(c[f, 2].min(), c[f, 2].max())) if len(f) else '')
    bk = f[c[f, 1] > hj[1]]
    print('  behind head joint:', len(bk), np.round(c[bk][:8], 2).tolist(), img[y[bk], x[bk]][:8].tolist())
