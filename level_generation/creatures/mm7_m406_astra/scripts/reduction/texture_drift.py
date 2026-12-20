"""Texture drift of a decimated mesh: each face's base colour (sampled at its UVs) against the source's colour at the
same rest-pose points (nearest source sample with a similar normal). Prints the worst clusters; writes
work/drift_<tag>.npy (per-face mean colour difference, 0-255). Usage: texture_drift.py <tag, e.g. r60>"""
import sys
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

tag = sys.argv[1]
from pathlib import Path
P=Path(__file__).resolve().parents[2]
work=P/'work/s5'
images=[np.asarray(Image.open(P/f'textures/s4c/m406{part}_basecolor.png').convert('RGB'),np.float32) for part in ('','_head')]
rng = np.random.default_rng(1)
B = rng.dirichlet((1, 1, 1), 12)  # barycentric sample points per face


def samples(path):
    d = np.load(path); v, f, uv = d['verts'], d['faces'], d['wuv'].reshape(-1, 3, 2)
    tri = v[f]; nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
    pos = np.einsum('sk,fkc->fsc', B, tri); u = np.einsum('sk,fkc->fsc', B, uv)
    rgb=np.zeros_like(pos)
    for i,img in enumerate(images):
        H,W=img.shape[:2]
        sel=(uv[:,0,0]>1.5)==i
        x=np.clip((u[sel,:,0]%1)*W,0,W-1).astype(int)
        y=np.clip((1-u[sel,:,1]%1)*H,0,H-1).astype(int)
        rgb[sel]=img[y,x]
    return pos,nrm,rgb,tri


sp, sn, sc, _ = samples(work/'mesh_in.npz')
cp, cn, cc, ctri = samples(work/f'mesh_{tag}.npz')
tree = cKDTree(sp.reshape(-1, 3))
k = 8
dist, idx = tree.query(cp.reshape(-1, 3), k)
srcn = np.repeat(sn, len(B), 0)[idx]  # (N, k, 3)
cnr = np.repeat(cn, len(B), 0)[:, None]
ok = np.abs((srcn * cnr).sum(-1)) > .5  # two-sided cards: either orientation
dist = np.where(ok, dist, np.inf)
best = idx[np.arange(len(idx)), dist.argmin(1)]
diff = np.abs(cc.reshape(-1, 3) - sc.reshape(-1, 3)[best]).mean(1).reshape(len(cn), len(B))
face = np.median(diff, 1)
np.save(work/f'drift_{tag}.npy', face)
area = np.linalg.norm(np.cross(ctri[:, 1] - ctri[:, 0], ctri[:, 2] - ctri[:, 0]), axis=1) / 2
bad = face > 40
print(tag, 'faces', len(face), 'drift>40:', int(bad.sum()), 'area cm2', round(float(area[bad].sum() * 1e4), 1),
      'p99', round(float(np.percentile(face, 99)), 1))
large=np.flatnonzero(bad&(area>3e-4))
import json
(P/f'review/s5/drift_{tag}.json').write_text(json.dumps(dict(over40=int(bad.sum()),area_cm2=float(area[bad].sum()*1e4),p99=float(np.percentile(face,99)),large=large.tolist())))
print('over 3 cm2',large)
cen = ctri.mean(1)
for i in np.argsort(-face * area)[:12]:
    print(f'  face {i} drift {face[i]:.0f} area {area[i]*1e4:.2f}cm2 at {np.round(cen[i], 3)}')
