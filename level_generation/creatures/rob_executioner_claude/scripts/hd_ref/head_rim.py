#!/usr/bin/env python3
"""Head-set faces the head paint left black (Meshy's unseen background at the neck rim, shown as dark shards against
the pauldrons): sampled on the raw head paint at the face centroid and corners (HeadUV); a face below the neck top
(rest z < 0.78) whose mean sample is near black goes back to the body set (export_hd.py reads the list; the body paint
covers every face). Writes work/head_rim_faces.npy. Run in the project folder."""
import numpy as np
from PIL import Image
D = np.load('work/uv_v1_uv.npz')
im = np.asarray(Image.open('meshy/retexture_head_v1/texture_urls_0_base_color.png').convert('RGB')).astype(float) / 255
S = im.shape[0]
lum = ((im ** 2.2) @ [0.2126, 0.7152, 0.0722])
hf = np.nonzero(D['head'])[0]
uv = D['HU'][hf]
pts = np.concatenate([uv, uv.mean(1, keepdims=True)], 1)               # 3 corners + centroid
pts = pts * 0.9 + uv.mean(1, keepdims=True) * 0.1                      # corners pulled in a little
x = np.clip((pts[..., 0] * S).astype(int), 0, S - 1); y = np.clip(((1 - pts[..., 1]) * S).astype(int), 0, S - 1)
m = lum[y, x].mean(1)
rim = hf[(m < 0.004) & (D['cz'][hf] < 0.78)]
np.save('work/head_rim_faces.npy', rim)
print('RIM', len(rim), 'of', len(hf), 'head faces; z range', np.round([D['cz'][rim].min(), D['cz'][rim].max()], 3).tolist() if len(rim) else None)
