"""Head in grey beside the native bitmaps at one scale: headtest.py out.png [lo]"""
import sys
from hair import *
from headpic import colours, eyes
from PIL import Image
lo = 'lo' in sys.argv; K = Skin(2); H = Hair(K); f = tris(K.F); c0 = K.X[f].mean(1); f = f[(c0[:, 2] > 1.42) & (np.abs(c0[:, 0]) < .14)]; col = colours(K.X, f, K.C, K.eye); rad = np.median(np.linalg.norm(K.C[np.unique(np.concatenate(face.ID['LID'][:2]))] - K.eye, axis=1)) - .0003; ev, ef, ec = eyes(K.eye, rad); SN = normals(K.X, K.F); V, F, _ = H.grid() if lo else dense(H)
vv = np.vstack([K.X, ev, V]); ff = np.vstack([f, ef + len(K.X), F + len(K.X) + len(ev)]); cc = np.vstack([col, ec, np.tile([.62, .62, .63], (len(F), 1))]); nn = np.vstack([SN, geom.tri_normals(ev, ef), H.N]); at = np.array([0, K.eye[1] + .07, K.eye[2] + .010]); S = .30; n = 512; mm = .00836; N = P.parent / 'mm7_m214/native'; w = S / mm; rows = [[], []]
for k, az, ey, dx in (('sa0', 0, 64.5, 8), ('sa1', -45, 64.5, 11), ('sa2', -90, 64.5, 5), ('aa3', -135, 65.0, -16), ('sa4', 180, 64.5, -12)):
    i = Image.open(N / f'm214{k}.png').convert('RGBA'); a = np.array(i).astype(int); wh = (a[..., 3] > 0) & (a[..., :3].min(-1) > 100); wh[74:] = 0; wh[:45] = 0; xs = np.nonzero(wh)[1]; cx = (np.percentile(xs, 3) + np.percentile(xs, 97)) / 2 + dx; b = Image.new('RGBA', i.size, (88, 95, 104, 255)); b.alpha_composite(i); y0 = ey + .5 - (w / 2 - .010 / mm); rows[0].append(np.array(b.convert('RGB').transform((n, n), Image.AFFINE, (w / n, 0, cx + .5 - w / 2, 0, w / n, y0), 0)) / 255.)
    rows[1].append(fast.draw(vv, ff, cc, az, 0, at, S, n, 2, N=nn))
fast.save(rows, sys.argv[1]); print('crown', V[:, 2].max().round(4))
