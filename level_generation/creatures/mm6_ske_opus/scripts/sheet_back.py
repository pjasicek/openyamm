"""sheet_back.py [out.png] [body.npz]: the back of the mouth from behind, below and three-quarter back in four clips, seen as the game draws it (front faces only), the head held upright in the picture. Rows: Standing 0, Attack 14, Hit 6, Death 24. Bone grey, jaw greenish, teeth yellow, dark of the mouth blue, background magenta."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from far_view import *
import rig
out = sys.argv[1] if len(sys.argv) > 1 else str(P / 'work/head/back.png'); z = np.load(sys.argv[2] if len(sys.argv) > 2 else P / 'work/frozen/body.npz'); pn = z['parts'].astype(str); fp = np.array([x.split('.')[0] for x in pn[z['part'][z['f'][:, 0]]]]); keep = np.isin(fp, ('Teeth', 'Eye', 'Dark', 'Skull', 'Jaw', 'Neck')); f, fp = z['f'][keep], fp[keep]; at, N_, JX, SWJ = poser(('Standing', 'Attack', 'Hit', 'Death')); HD = rig.JI['Head']
col = {'Teeth': (230, 200, 60), 'Eye': (255, 60, 40), 'Dark': (40, 60, 200), 'Skull': (170, 165, 155), 'Jaw': (130, 150, 130), 'Neck': (90, 90, 90)}; K = np.array([col[x] for x in fp], float); N = 330; S = .13; C = np.array([0, -.105, 1.435]); VIEWS = ((110, 0), (135, 0), (160, 0), (180, 0), (135, -25), (180, -30), (150, -55), (0, -55), (45, -40)); rows = []
for clip, fr in (('Standing', 0), ('Attack', 14), ('Hit', 6), ('Death', 24)):
    R, p = at(clip, fr); A = np.einsum('vj,jab->vab', z['w'], R); x = np.einsum('vab,vb->va', A, z['v']) + z['w'] @ (p - np.einsum('jab,jb->ja', R, JX)); v = (x - p[HD]) @ R[HD] + JX[HD]; row = []
    for az, el in VIEWS:
        d, r, u = axes(az, el); q = np.c_[(v - C) @ r / S * N + N / 2, N / 2 - (v - C) @ u / S * N, (v - C) @ d]; t = q[f]; ar = (t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 1, 1] - t[:, 0, 1]) * (t[:, 2, 0] - t[:, 0, 0]); n = un(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])); im = np.full((N, N, 3), (255., 0, 255)); zb = np.full((N, N), -9.)
        for i in np.flatnonzero(ar < -1e-9):
            T = t[i]; lo = np.maximum(np.floor(T[:, :2].min(0)).astype(int), 0); hi = np.minimum(np.ceil(T[:, :2].max(0)).astype(int) + 1, N)
            if (hi <= lo).any(): continue
            gx, gy = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5); w1 = ((gx - T[0, 0]) * (T[2, 1] - T[0, 1]) - (gy - T[0, 1]) * (T[2, 0] - T[0, 0])) / ar[i]; w2 = ((T[1, 0] - T[0, 0]) * (gy - T[0, 1]) - (T[1, 1] - T[0, 1]) * (gx - T[0, 0])) / ar[i]; de = T[0, 2] * (1 - w1 - w2) + T[1, 2] * w1 + T[2, 2] * w2; b = zb[lo[1]:hi[1], lo[0]:hi[0]]; ok = (w1 >= 0) & (w2 >= 0) & (w1 + w2 <= 1) & (de > b); b[ok] = de[ok]; im[lo[1]:hi[1], lo[0]:hi[0]][ok] = K[i] * (.45 + .55 * max(n[i] @ (d * .6 + r * .5 + u * .6), 0))
        row.append(im)
    rows.append(np.concatenate(row, 1))
Image.fromarray(np.concatenate(rows).astype('u1')).save(out); print(out)
