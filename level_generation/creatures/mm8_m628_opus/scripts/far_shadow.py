"""far_shadow.py: how far the shadow copies stick out of the surface of LOD0, at rest, mm (partuv_venv): a shadow surface outside the seen one puts dark spots on it."""
import numpy as np, igl
from pathlib import Path
P = Path(__file__).resolve().parents[1]; R0 = np.load(P / 'work/frozen/rig.npz', allow_pickle=True); V, F = np.asfortranarray(R0['v'].astype(float)), np.asfortranarray(np.concatenate([np.load(P / f'work/frozen/geo_{g}.npz')['f'] for g in ('Body', 'Head', 'Bow')]).astype(np.int32)); rng = np.random.default_rng(0)
for l in ('s0', 's1', 's2', 's3'):
    z = np.load(P / f'work/reduce/geo_{l}.npz'); t = z['v'][z['f']]; a = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1); i = rng.choice(len(t), 20000, p=a / a.sum()); r = rng.random((20000, 2)); r[r.sum(1) > 1] = 1 - r[r.sum(1) > 1]; x = np.asfortranarray(t[i, 0] * (1 - r.sum(1))[:, None] + t[i, 1] * r[:, :1] + t[i, 2] * r[:, 1:])
    d = np.sqrt(np.asarray(igl.point_mesh_squared_distance(x, V, F)[0])) * 1000; out = np.asarray(igl.winding_number(V, F, x)).ravel() < .5; e = np.where(out, d, 0); lab = np.array([n.split('|')[0] for n in z['lab'].astype(str)])[i]
    print(l, len(t), f'outside {100 * out.mean():.0f} % of the surface, 95 % within {np.percentile(e, 95):.1f} mm, most {e.max():.1f}', {str(q): round(float(np.percentile(e[lab == q], 95)), 1) for q in np.unique(lab)})
