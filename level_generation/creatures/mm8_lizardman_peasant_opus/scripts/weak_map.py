"""weak_map.py: share of the visible-chart texels that no painted view sees well (weight under .35) per material, and work/weak/ as a texture for tshot.py (red = weak, green = seen well, blue = feathers,
which are mapped quill to quill from one clean painted feather and need no projection). Also work/weak/pose_<set>.npz, the painted mesh in the first frame of Standing."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
import sys; P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); from sets import SETS, fam
O = P / 'work/weak'; O.mkdir(exist_ok=True); rig = np.load(P / 'work/rig.npz'); names = [str(x) for x in rig['parts']]; pose = np.load(P / 'work/mesh_clips.npz')['Standing'][0]; tree = cKDTree(rig['v'])
for w, stem in (('Head', 'm400_head'), ('Body', 'm400')):
    part = np.load(P / f'work/raster_{w}.npz')['part']; N = part.shape[0]; see = np.zeros(N * N, 'f4')
    for s, v in SETS.items():
        if v[0] == w: z = np.load(P / f'work/repaint/proj_{s}.npz'); see[z['ids']] = z['W'].max(1)
    see = see.reshape(N, N); f = np.array([fam(n) for n in names] + ['']); F = f[part]; im = np.full((N, N, 3), 90, 'u1'); on = F != ''; im[on & (see >= .35)] = (60, 150, 70); im[on & (see < .35)] = (220, 40, 30); im[np.isin(F, ['Fringe', 'Ruff', 'Gorget'])] = (60, 90, 200); Image.fromarray(im).save(O / f'{stem}_basecolor.png')
    for k in np.unique(F[on]): m = F == k; print(f'{w} {k:10s} {m.sum():8d} texels, weak {100 * (see[m] < .35).mean():5.1f} %')
    Image.new('RGB', (8, 8), (255, 220, 0)).save(O / f'{stem}_orm.png'); Image.new('RGB', (8, 8), (128, 128, 255)).save(O / f'{stem}_normal.png'); q = dict(np.load(P / f'work/geo_{w}.npz')); d, i = tree.query(q['v']); print(w, 'pose match mm', (d.max() * 1000).round(3)); q['v'] = pose[i]; e = q['v'][q['f']]; nn = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]); nn /= np.maximum(np.linalg.norm(nn, axis=1)[:, None], 1e-9); q['n'] = np.repeat(nn[:, None], 3, 1); np.savez(O / f'pose_{w}.npz', **q)
