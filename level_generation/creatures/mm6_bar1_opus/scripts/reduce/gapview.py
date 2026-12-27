"""gapview.py <level> <clip:frame> <out.png> <glb> ...: front faces of a level (shaded by their normal, parts tinted), where one sees the ground through her more than two screen pixels of the level inside LOD0's outline = magenta; rows = files, columns = 12 directions with their gap count"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
sys.argv[1:1] = []; A = sys.argv[1:]; H = Path(__file__).resolve().parent; P = H.parents[1]; sys.path.insert(0, str(H.parent)); from glblib import Glb; from scipy.ndimage import binary_erosion
lv, cf, out, *files = A; clip, k = cf.split(':'); er = {'1': 3, '2': 5, '3': 10}[lv]; s = .004
DI = [(a, e) for e in (-20, 10, 40) for a in (0, 90, 180, 270)]
def mesh(g, name):
    m = next(x for x in g.d['meshes'] if x['name'] == name); X, F, J, W, o = [], [], [], [], 0
    for p in m['primitives']: a = p['attributes']; x = g.acc(a['POSITION']); X.append(x); F.append(g.acc(p['indices']).reshape(-1, 3).astype(int) + o); J.append(g.acc(a['JOINTS_0']).astype(int)); W.append(g.acc(a['WEIGHTS_0']).astype(float)); o += len(x)
    X, F, J, W = map(np.concatenate, (X, F, J, W)); return np.c_[X, np.ones(len(X))], F, J, W / W.sum(1, keepdims=True)
def ras(Q, F, box):
    x0, y0, w, h = box; z = np.full((h, w), 1e9); im = np.full((h, w, 3), 30, 'u1'); T = Q[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])      # Q: right, up, away; front faces have n.z < 0 for away = depth
    A_ = (T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0])
    for t in np.nonzero(A_ > 1e-12)[0]:
        q = T[t]; a = np.maximum(np.floor((q[:, :2].min(0) - [x0, y0]) / s).astype(int), 0); b = np.minimum(np.ceil((q[:, :2].max(0) - [x0, y0]) / s).astype(int) + 1, (w, h))
        if (b <= a).any(): continue
        X, Y = np.meshgrid(x0 + (np.arange(a[0], b[0]) + .5) * s, y0 + (np.arange(a[1], b[1]) + .5) * s); u = ((q[1, 0] - X) * (q[2, 1] - Y) - (q[1, 1] - Y) * (q[2, 0] - X)) / A_[t]; v = ((q[2, 0] - X) * (q[0, 1] - Y) - (q[2, 1] - Y) * (q[0, 0] - X)) / A_[t]; r = 1 - u - v; d = u * q[0, 2] + v * q[1, 2] + r * q[2, 2]; m = (u >= -1e-9) & (v >= -1e-9) & (r >= -1e-9) & (d < z[a[1]:b[1], a[0]:b[0]]); z[a[1]:b[1], a[0]:b[0]][m] = d[m]; nn = np.abs(n[t]) / (np.linalg.norm(n[t]) + 1e-12); im[a[1]:b[1], a[0]:b[0]][m] = (70 + 150 * nn[2]) * np.array([1, .93, .85])
    return im, z < 1e8
rows = []
for f in files:
    g = Glb(f); M = g.pose(g.frame(clip, int(k) / 30))[0]; R, Q = mesh(g, 'Barbarian'), mesh(g, f'Barbarian_LOD{lv}'); pv = lambda m: np.einsum('vk,vkab,vb->va', m[3], M[m[2]][:, :, :3], m[0]); a, b = pv(R), pv(Q); r = []
    for az, el in DI:
        z, e = np.radians(az), np.radians(el); D = -np.array([np.sin(z) * np.cos(e), np.sin(e), np.cos(z) * np.cos(e)]); u = np.cross(D, [0, 1, 0]); u /= np.linalg.norm(u); B = np.stack([u, np.cross(u, D), D]); qa, qb = a @ B.T, b @ B.T; lo = qa[:, :2].min(0) - .02; w, h = (np.ceil((qa[:, :2].max(0) + .02 - lo) / s)).astype(int); box = (*lo, w, h); _, c0 = ras(qa, R[1], box); im, c1 = ras(qb, Q[1], box); gap = binary_erosion(c0, np.ones((2 * er + 1,) * 2)) & ~c1; im[gap] = [255, 0, 255]; i = Image.fromarray(im[::-1]); j = Image.new('RGB', (i.width, 540), (30, 30, 30)); j.paste(i, (0, 14)); ImageDraw.Draw(j).text((2, 1), f'{Path(f).parent.name}/{Path(f).stem} {az}/{el}: {gap.sum()}', fill='yellow'); r.append(j)
    rows.append(r)
W = max(sum(i.width + 4 for i in r) for r in rows); o = Image.new('RGB', (W, 544 * len(rows)))
for y, r in enumerate(rows):
    x = 0
    for i in r: o.paste(i, (x, 544 * y)); x += i.width + 4
o.save(out); print(out, o.size)
