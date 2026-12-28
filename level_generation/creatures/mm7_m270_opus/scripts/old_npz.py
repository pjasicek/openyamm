"""The installed model, standing, as a mesh file for clay.py: old_npz.py [clip:frame ...] -> work/s_old.npz (read only from assets_dev)."""
import sys; from pathlib import Path; P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts/mt'))
import numpy as np, fk
M = '/home/pjasicek/github/OpenYAMM/assets_dev/worlds/mm7/models/'; g = fk.G('', M + 'mm7_m270.glb'); C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]])
def posed(clip, f):
    t, W = g.world(clip); sk = g.j['skins'][0]; ib = g.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); k = np.abs(t - f / 30).argmin(); J = np.stack([W[g.n[n]['name']][k] @ ib[i] for i, n in enumerate(sk['joints'])]); q = g.j['meshes'][0]['primitives'][0]; a = q['attributes']; v = g.acc(a['POSITION']).astype(float); w = g.acc(a['WEIGHTS_0']).astype(float); w /= w.sum(1)[:, None]; X = np.einsum('vk,vkij,vj->vi', w, J[g.acc(a['JOINTS_0']).astype(int)], np.c_[v, np.ones(len(v))])[:, :3]; F = g.acc(q['indices']).reshape(-1, 3).astype(int)
    s = fk.G('', M + 'mm7_m270_staff.glb'); q = s.j['meshes'][0]['primitives'][0]; vs = s.acc(q['attributes']['POSITION']).astype(float); fs = s.acc(q['indices']).reshape(-1, 3).astype(int); m = W['Staff'][k]; m = m.copy(); m[:3, :3] /= np.linalg.norm(m[:3, :3], axis=0); vs = (np.c_[vs, np.ones(len(vs))] @ m.T)[:, :3]; return X @ C.T, F, vs @ C.T, fs
def weld(v, f): u, i = np.unique(np.round(v, 5), axis=0, return_inverse=True); return u, i.reshape(-1)[f]
if __name__ == '__main__':
    X, F, vs, fs = posed('Standing', 0); X, F = weld(X, F); vs, fs = weld(vs, fs); print('installed height', X[:, 2].max().round(3), 'floor', X[:, 2].min().round(3)); np.savez(P / 'work/s_old.npz', names=np.array(['Body', 'Pole']), Body_v=X, Body_f=np.c_[F, -np.ones(len(F), int)], Pole_v=vs, Pole_f=np.c_[fs, -np.ones(len(fs), int)])
