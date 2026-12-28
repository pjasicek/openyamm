"""far_body.py (once): the accepted far levels without their old head -> work/reduce/body_<level>.npz, which far_head.py puts the new head on. Triangles, corners, normals and weights of the body stay as they were accepted."""
import numpy as np
from pathlib import Path
O = Path(__file__).resolve().parents[1] / 'work/reduce'
for l in ('1', '2', '3', 's0', 's1', 's2', 's3'):
    z = np.load(O / f'geo_{l}.npz'); lab = z['lab'].astype(str); h = np.isin([x.split('.')[0] for x in lab], ('Skull', 'Jaw', 'Teeth', 'Cheek', 'Eye', 'Dark')); assert (O / f'body_{l}.npz').exists() is False and h.any(); f = z['f'][~h]; u, i = np.unique(f, return_inverse=True)
    np.savez(O / f'body_{l}.npz', v=z['v'][u], f=i.reshape(-1, 3), n=z['n'][~h], src=z['src'][u], grp=z['grp'][~h], w=z['w'][u], lab=lab[~h]); print(l, len(lab), '-> body', (~h).sum())
