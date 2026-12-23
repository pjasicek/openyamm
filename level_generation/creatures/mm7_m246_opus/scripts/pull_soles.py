"""pull_soles.py: moves each sole vertex that sticks out past the outline of its boot (seen from below) onto the outline. Positions in work/rig.npz only: the UVs and the baked maps
belong to work/v_bake.npy and stay. Run once after rig_mesh.py; the rig before it is kept in work/rig_before_soles.npz."""
import shutil; from pathlib import Path; import numpy as np; from scipy.ndimage import distance_transform_edt
P = Path(__file__).resolve().parents[1]; r = P / 'work/rig.npz'; b = P / 'work/rig_before_soles.npz'
if not b.exists(): shutil.copy2(r, b)
g = dict(np.load(b)); v = g['v'].copy(); pn = np.array([str(x) for x in g['parts']])[g['part']]; H = .0005; IN = .0015
for s in 'LR':
    F = g['f'][pn[g['f'][:, 0]] == 'Boot.' + s]; t = v[F]; t = t[t[:, :, 2].min(1) < .07][:, :, :2]; o = t.reshape(-1, 2).min(0) - .03; n = np.ceil((t.reshape(-1, 2).max(0) + .03 - o) / H).astype(int); m = np.zeros(n, bool)
    for a in t:
        q = (a - o) / H; lo, hi = np.floor(q.min(0)).astype(int), np.ceil(q.max(0)).astype(int) + 1; X, Y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]), indexing='ij'); e, f = q[1] - q[0], q[2] - q[0]; d = e[0] * f[1] - e[1] * f[0]
        if abs(d) < 1e-9: continue
        x, y = X - q[0, 0], Y - q[0, 1]; b1 = (x * f[1] - y * f[0]) / d; b2 = (e[0] * y - e[1] * x) / d; i = (b1 >= -.01) & (b2 >= -.01) & (b1 + b2 <= 1.01); m[X[i], Y[i]] = True
    core = distance_transform_edt(m) * H >= IN; _, (ix, iy) = distance_transform_edt(~core, return_indices=True); k = np.flatnonzero(pn == 'Sole.' + s); c = np.rint((v[k, :2] - o) / H).astype(int).clip(0, n - 1); out = ~core[c[:, 0], c[:, 1]]; new = np.c_[ix[c[:, 0], c[:, 1]], iy[c[:, 0], c[:, 1]]] * H + o; mv = np.where(out[:, None], new - v[k, :2], 0); v[k, :2] += mv; print('Sole.' + s, 'moved', int(out.sum()), 'of', len(k), 'vertices, at most', round(np.linalg.norm(mv, axis=1).max() * 1000, 1), 'mm')
g['v'] = v; np.savez_compressed(P / 'work/rig_new.npz', **g); (P / 'work/rig_new.npz').replace(r)
