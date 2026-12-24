"""lod1.py <target,target,...> [<glb with the heavy LOD1> <its tris.npz> <out folder>]: the first installed LOD1 (work/before_reduce) taken further down by scripts/qem.py -> work/reduce/tris1_<target>.npz (corners are LOD0's, as in work/lod/tris.npz).
Face, eyes, hair, ponytail, fingers, belt and boot buckles, horns, spikes and studs keep every triangle; the saving comes from cloth, boots, straps, the plate's flat parts and covered faces."""
import subprocess, sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[2]; W = P / 'work/reduce'; sys.path.insert(0, str(P / 'scripts')); import plug; from PIL import Image
PN = np.array([str(x) for x in np.load(P / 'work/frozen/rig.npz')['parts']]); SRC, TR, W = (Path(x) for x in sys.argv[2:5]) if len(sys.argv) > 4 else (P / 'work/before_reduce/source_mm7_m226.glb', P / 'work/before_reduce/lod/tris.npz', W); T = np.load(TR); T = T[sorted(T.files)[0]]; w = []; lock = []; U = []
HOLD = ('Skin', 'Eye', 'Hair', 'Lock', 'Tail', 'Hand', 'Buckle', 'Horn', 'Spike', 'Ystud', 'Plug', 'Sheath_', 'Knife', 'Boot.L_buckle', 'Boot.R_buckle'); V = dict(Rim=6, Yoke=2, Flap=1.5, Cowl=1.2, Bracer=1.5, Boot=3, Jerkin=1, Trousers=.9, Tie=.6, Belt=1, Hangbelt=1.2, Thighstrap=1)
for i, n in enumerate(('Body', 'Head')):
    h = plug.body(np.load(P / f'work/geo_{n}.npz'), n); p = PN[h['part']].astype(object); p[h['fid'] < 0] = 'Plug'; t = T[T[:, 0] == i]; q = p[t[:, 4]].astype(str); v = np.ones(len(t))
    for k, x in sorted(V.items(), key=lambda t: len(t[0])): v[np.char.startswith(q, k)] = x
    ao = np.asarray(Image.open(P / f'work/{n}_ao.png').convert('L'), float) / 255; s = len(ao); u = h['uv'][t[:, 4]].mean(1); a = ao[np.clip(((1 - u[:, 1]) * s).astype(int), 0, s - 1), np.clip((u[:, 0] * s).astype(int), 0, s - 1)]; v[a < .06] *= .15; w.append(v); lock.append(np.any([np.char.startswith(q, k) for k in HOLD], 0) & (a >= .03)); U.append(np.unique(t[:, 1:4]))
w, lock = np.concatenate(w), np.concatenate(lock); z = np.zeros(len(w), bool); np.savez(W / 'w1.npz', w=w, lock=lock, drop=z, free=z); print('locked', int(lock.sum()), 'of', len(w))
subprocess.run([sys.executable, '-W', 'ignore', '-B', str(P / 'scripts/qem.py'), str(SRC), 'M226_LOD1', str(W / 'q1.npz'), sys.argv[1], '--weights', str(W / 'w1.npz')], check=True); R = np.load(W / 'q1.npz'); T_ = np.r_[T[T[:, 0] == 0], T[T[:, 0] == 1]]; n0 = int((T[:, 0] == 0).sum())
for k in R.files:
    r = R[k]; o = r.copy()
    for i in (0, 1): m = r[:, 0] == i; o[m, 1:4] = U[i][r[m, 1:4]]; o[m, 4] = T_[r[m, 4] + n0 * i, 4]
    np.savez(W / f'tris1_{k.split("_")[1]}.npz', **{k: o}); print(k, len(o))
