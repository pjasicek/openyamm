"""matcol.py <set>: material of every texel at 2048 from the id bake (what no ray met takes the mesh's own), linings, and the plain colours for the painter -> work/uv/<set>_mat.npz (mat, names, lin) and <set>_flat.png."""
import json, sys
import numpy as np
from PIL import Image
from scipy import ndimage
import geo
U = geo.U; which = sys.argv[1]; N = 2048; q = geo.load(which); R = geo.raster(which, N); names = json.loads((U / f'bake/{which}_id.json').read_text()); Image.MAX_IMAGE_PIXELS = None
COL = dict(skin=(.46, .25, .16), hair=(.035, .032, .034), leather=(.24, .062, .034), gold=(.52, .33, .09), steel=(.34, .35, .38), boot=(.23, .055, .025), cuff=(.42, .24, .07), lace=(.020, .045, .020), sole=(.035, .022, .016), cloth=(.10, .24, .065), trimL=(.62, .56, .48), trimD=(.085, .045, .028), hose=(.035, .12, .115), eye=(.55, .53, .50), iris=(.10, .18, .06), pupil=(.012, .010, .010))
own = R['face'] >= 0; mesh = np.array([names.index(m) for m in q['mat']])[R['face']]; mat = np.where(own, mesh, -1); im = np.asarray(Image.open(U / f'{which}_id.png').convert('L').resize((2 * N, 2 * N), Image.NEAREST), int)
v = np.stack([im[i::2, j::2] for i in (0, 1) for j in (0, 1)], -1); b = np.round(v / 10).astype(int) - 1; ok4 = (np.abs(v - 10 * (b + 1)) <= 1) & (b >= 0) & (b < len(names)); b[~ok4] = -1      # the middle one of the four samples of a texel
srt = np.sort(b, -1); two = (srt[..., 1] == srt[..., 2]) & (srt[..., 1] >= 0); pick = np.where(two, srt[..., 1], srt[..., 3])
allow = {m: {m} for m in names}; allow['cloth'] = {'cloth', 'trimL', 'trimD', 'lace'}; allow['boot'] = {'boot', 'cuff'}; allow['eye'] = allow['iris'] = allow['pupil'] = {'eye', 'iris', 'pupil'}; A = np.array([[y in allow[x] for y in names] for x in names]); ok = own & (pick >= 0); ok &= A[np.maximum(mesh, 0), np.maximum(pick, 0)]; mat = np.where(ok, pick, mat)
V, F = q['v'], q['f']; c = V[F].mean(1); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); lin = np.zeros(len(F), bool); s = q['part'] == 'Skirt'; lin |= s & ((fn[:, :2] * (c[:, :2] - [0, -.005])).sum(1) < 0)
J = np.load(geo.P / 'work/rig.npz'); nm = [str(x) for x in J['names']]
for sd, k in (('L', 1), ('R', -1)): p0, p1 = J['pos'][nm.index(f'B_{sd}_UpperArm')], J['pos'][nm.index(f'B_{sd}_Forearm')]; a = (p1 - p0) / np.linalg.norm(p1 - p0); w = c - p0; r = w - np.outer(w @ a, a); lin |= (q['part'] == 'Tunic') & (c[:, 0] * k > .19) & (w @ a > .02) & ((fn * r).sum(1) < 0) & ~((fn[:, 0] * k > .5 * np.linalg.norm(fn, axis=1)) & (fn[:, 2] < .25 * np.linalg.norm(fn, axis=1)))      # not the flank below the armhole: it faces the arm too
L = own & lin[R['face']]; print(which, 'lining triangles', int(lin.sum()), {n: int(((mat == i) & own).sum()) for i, n in enumerate(names) if ((mat == i) & own).any()}); np.savez(U / f'{which}_mat.npz', mat=mat.astype('i2'), names=names, lin=L, flin=lin)
near = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); c = np.array([COL[n] for n in names])[mat[tuple(near)]]; Image.fromarray((np.where(c < .0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - .055) * 255).round().astype('u1')).save(U / f'{which}_flat.png'); print('FLAT', which)
