"""matcol.py <set>: material of every texel from the id bake (hollow sides, eyes and lids from the mesh) -> work/<set>_mat.npz (mat index into names, 2048) and work/<set>_flat.png, the plain sRGB colours of the paint views."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import raster, sets
P = Path(__file__).resolve().parents[1]; which = sys.argv[1]; N = 2048; q = np.load(P / f'work/frozen/geo_{which}.npz'); R = raster.load(which, N)
COL = {'skin': (.50, .33, .26), 'eye': (.55, .53, .50), 'iris': (.14, .20, .26), 'cap': (.045, .030, .085), 'mask': (.22, .010, .010), 'vest': (.115, .065, .215), 'stud': (.42, .42, .43), 'gold': (.42, .27, .07), 'belt': (.055, .035, .018), 'green': (.035, .125, .065), 'boot': (.085, .065, .025), 'sole': (.21, .065, .012), 'orange': (.42, .17, .02),
       'pouch': (.29, .22, .17), 'sack': (.42, .42, .43), 'cord': (.16, .13, .09), 'sheath': (.115, .075, .028), 'dark': (.03, .025, .02), 'leather': (.10, .070, .025), 'steel': (.42, .44, .47), 'grip': (.10, .045, .025), 'iron': (.20, .21, .23)}
if which == 'Dagger': M = []; own_names = ['steel', 'grip', 'iron']
else: M = json.loads((P / f'work/{which}_id.json').read_text()); own_names = [str(x) for x in np.load(P / 'work/frozen/rig.npz')['mats']]
names = sorted(set(M) | set(COL)); fm = np.array([x if isinstance(x, str) else own_names[int(x)] for x in q['mat'].tolist()]); fm = np.array([names.index(x) for x in fm]); own = R['face'] >= 0; mat = np.where(own, fm[R['face']], -1)
if M:
    im = np.asarray(Image.open(P / f'work/{which}_id.png').convert('L').resize((2 * N, 2 * N), Image.NEAREST), int)[1::2, 1::2]; b = np.round(im / 6).astype(int) - 1; ok = own & (np.abs(im - 6 * (b + 1)) <= 1) & (b >= 0) & (b < len(M)) & ~q['inner'][R['face']]; look = np.array([names.index(m) for m in M] + [0]); new = look[np.clip(b, 0, len(M))]
    MAY = dict(Vest=('vest', 'cord'), Belt=('belt', 'stud'), Cap=('vest', 'cord'), Cuff=('leather', 'cord'), Pouch=('pouch', 'stud'), Sack=('sack', 'cord'), Sheath=('sheath', 'dark', 'gold', 'belt'), Tab=('vest', 'gold', 'cord'))      # materials a part may show; everything else keeps the mesh's own
    may = np.zeros((len(sets.NAMES), len(names)), bool); [may.__setitem__((i, names.index(m)), True) for i, n in enumerate(sets.NAMES) if 'pipe' not in n for m in MAY.get(sets.FAM[i], ())]; mat = np.where(ok & may[np.maximum(R['part'], 0), new], new, mat)
print(which, '; '.join(f'{n} {int((mat == i).sum())}' for i, n in enumerate(names) if (mat == i).any()))
np.savez(P / f'work/{which}_mat.npz', mat=mat.astype('i2'), names=names); near = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); c = np.array([COL.get(n, (.3, .3, .3)) for n in names])[mat[tuple(near)]]; Image.fromarray((np.where(c < .0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - .055) * 255).round().astype('u1')).save(P / f'work/{which}_flat.png'); print('FLAT', which)
