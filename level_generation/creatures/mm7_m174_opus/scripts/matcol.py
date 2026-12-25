"""matcol.py <set>: material of every texel from the id bake (linings and parts without detail from the mesh) -> work/<set>_mat.npz and work/<set>_flat.png, the plain colours of the paint views."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import raster
P = Path(__file__).resolve().parents[1]; which = sys.argv[1]; N = 2048; q = np.load(P / f'work/frozen/geo_{which}.npz'); R = raster.load(which, N)
COL = {'cap': (.42, .42, .44), 'cord': (.66, .52, .28), 'groove': (.42, .13, .02), 'stripe': (.46, .15, .015), 'stud': (.70, .42, .08), 'cream': (.66, .60, .44), 'dark': (.02, .015, .012), 'dress': (.45, .028, .020), 'dressin': (.16, .012, .010), 'edge': (.62, .44, .34), 'eye': (.55, .53, .50), 'gold': (.66, .40, .09), 'green': (.035, .20, .10), 'iris': (.16, .10, .05), 'lining': (.30, .16, .045), 'lip': (.42, .17, .12), 'mantle': (.72, .44, .08), 'shoe': (.03, .024, .022), 'skin': (.46, .25, .16), 'strap': (.30, .17, .05)}
M = json.loads((P / f'work/{which}_id.json').read_text()); names = sorted(set(M) | set(COL)); own = R['face'] >= 0; mat = np.where(own, np.array([names.index(str(x)) for x in q['mat']])[R['face']], -1)
im = np.asarray(Image.open(P / f'work/{which}_id.png').convert('L').resize((2 * N, 2 * N), Image.NEAREST), int)[1::2, 1::2]; b = np.round(im / 6).astype(int) - 1; ok = own & (np.abs(im - 6 * (b + 1)) <= 1) & (b >= 0) & (b < len(M)) & ~q['lin'][R['face']]; 
al = np.zeros((len(names_ := [str(x) for x in np.load(P / 'work/frozen/rig.npz')['parts']]), len(M) + 1), bool)      # a part only has the materials of its own detailed mesh
for f_ in ('arms', 'garments', 'headgear', 'mantle'):
    z_ = np.load(P / f'work/frozen/high_{f_}.npz')
    for n_ in {k.split('|')[0] for k in z_.files}: al[names_.index(n_), [M.index(str(x)) for x in np.unique(z_[n_ + '|m'])] if n_ + '|m' in z_.files else M.index('mantle')] = True
ok &= al[np.maximum(R['part'], 0), np.clip(b, 0, len(M))]; mat = np.where(ok, np.array([names.index(m) for m in M] + [0])[np.clip(b, 0, len(M))], mat)
if which == 'Body':
    import lines; a = lines.mantle_lines(R, q); b = lines.dress_lines(R, q); mat = np.where((mat == names.index('cream')) & (lines.strip_line(R, q) > .5), names.index('green'), mat); mat = np.where((mat == names.index('mantle')) & (a > .5), names.index('groove'), mat); mat = np.where((mat == names.index('dress')) & (b > .5), names.index('stripe'), mat); np.savez(P / 'work/Body_lines.npz', mantle=a, dress=b)
print({n: int((mat == i).sum()) for i, n in enumerate(names) if (mat == i).any()}); np.savez(P / f'work/{which}_mat.npz', mat=mat.astype('i2'), names=names); near = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); c = np.array([COL[n] for n in names])[mat[tuple(near)]]
Image.fromarray((np.where(c < .0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - .055) * 255).round().astype('u1')).save(P / f'work/{which}_flat.png'); print('FLAT', which)
