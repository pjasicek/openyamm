"""map.py <glb> <out.png> <LOD> clip:sec:az:el ... : per view LOD0 | LODk | marks (red = lining or inner robe where LOD0 has cloth, yellow = hole)"""
import sys; from pathlib import Path; AR = sys.argv[:]; sys.argv = ["dash.py", AR[1], AR[3]]; sys.path.insert(0, str(Path(__file__).parent)); from dash import *; from PIL import Image
COL = dict(Skirt=(200, 60, 60), Top=(225, 110, 80), Patch=(225, 110, 80), Cape=(110, 40, 160), SkirtIn=(20, 70, 160), Inner=(0, 160, 160), InnerBack=(0, 90, 60), CapeIn=(60, 60, 60), SleeveIn=(90, 110, 0), Belt=(210, 190, 60), Mantle=(210, 190, 60), Mantle_rim=(180, 160, 40), Collar=(150, 60, 190), Collar_rim=(210, 190, 60))
M = mesh(AR[3]); R = []
def paint(M, q, i, az, el):
    V, F, J, W, lab = M; X = np.einsum('vk,vkab,vb->va', W, q[J][:, :, :3], np.c_[V, np.ones(len(V))]); n = nor(X[F]); z, e = math.radians(az), math.radians(el); D = np.array([math.sin(z - .5) * .8, .6, math.cos(z - .5) * .8]); c = np.array([COL.get(x, (170, 170, 170)) for x in lab], float) * (.55 + .45 * np.clip(n @ D, 0, 1))[:, None]; o = np.full((H, H, 3), 235.); o[i >= 0] = c[i[i >= 0]]; return o
for s in AR[4:]:
    c, t, az, el = s.split(':'); az, el = int(az), int(el); q = pose(An[c], float(t)); o, k, i0, i1 = marks(M, q, az, el); x, y = paint(M0, q, i0, az, el), paint(M, q, i1, az, el); m = y * .35 + 150; m[k] = (255, 0, 0); m[k & (i1 < 0)] = (240, 200, 0); R.append(np.concatenate([x, y, m], 1)[::-1]); print(s, k.sum())
R = R + [np.full_like(R[0], 255)] * (len(R) % 2); Image.fromarray(np.concatenate([np.concatenate(R[i:i + 2], 1) for i in range(0, len(R), 2)]).astype('u1')).save(AR[2])
