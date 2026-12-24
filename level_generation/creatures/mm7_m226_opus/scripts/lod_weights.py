"""lod_weights.py: face weights for qem.py (LOD1): Body first, then Head, in the order of the exported triangles. Rim, spikes, horns, face and fingers stay dense; hidden inner faces go first."""
import sys; from pathlib import Path; import numpy as np; sys.path.insert(0, str(Path(__file__).resolve().parent)); import plug; from PIL import Image
P = Path(__file__).resolve().parents[1]; PN = [str(x) for x in np.load(P / 'work/frozen/rig.npz')['parts']]; W = []
V = dict(Spike=30, Ystud=8, Horn=14, Buckle=6, Rim=5, Hand=8, Yoke=1.5, Flap=1.5, Skin=6, Eye=8, Hair=4, HairBurn=6, Lock=20, Tail=3, Tie=2, Bracer=2, Boot=1, Cowl=1.2, Jerkin=1, Trousers=.9, Sheath_g=4, Sheath_p=4, Knife=3)
for w in ('Body', 'Head'):
    h = plug.body(np.load(P / f'work/geo_{w}.npz'), w); n = np.array(PN)[h['part']]; v = np.ones(len(n))
    for k, x in sorted(V.items(), key=lambda t: len(t[0])): v[np.char.startswith(n, k)] = x
    c = h['v'][h['f']].mean(1); sk = n == 'Skin'; v[sk & (c[:, 1] < -.08) & (c[:, 2] > 1.52) & (np.abs(c[:, 0]) < .055)] = 12; v[sk & (c[:, 2] < 1.50)] = 1; ao = np.asarray(Image.open(P / f'work/{w}_ao.png').convert('L'), float) / 255; s = len(ao); u = h['uv'].mean(1); a = ao[np.clip(((1 - u[:, 1]) * s).astype(int), 0, s - 1), np.clip((u[:, 0] * s).astype(int), 0, s - 1)]; v[a < .06] *= .15; W.append(v)
W = np.concatenate(W); z = np.zeros(len(W), bool); np.savez(P / 'work/lod/w.npz', w=W, lock=z, drop=z, free=z); print('weights', len(W))
