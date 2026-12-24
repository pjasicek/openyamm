"""Step 5b (venv python): flat.py <Head|Body>: the material of every texel from the id bake -> work/<set>_mat.npy (index into <set>_id.json, 2048) and work/<set>_flat.png (plain colours, for the paint renders and the clay check)."""
import json, re, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import raster
P = Path(__file__).resolve().parents[1]; w = sys.argv[1]; N = 2048; M = json.loads((P / f'work/{w}_id.json').read_text()); im = np.asarray(Image.open(P / f'work/{w}_id.png').convert('L')); s = im.shape[0] // N; im = im[::s, ::s] if s > 1 else im; R = raster.load(w, N); part = R['part']; names = [str(x) for x in np.load(P / 'work/rig.npz')['parts']]; own = part >= 0
g_ = np.load(P / 'work/rig.npz'); pt_ = g_['part'][g_['f'][:, 0]]; mn = [str(x) for x in g_['mats']]; MORE = dict(Skin=['skin', 'brow', 'lip'], Helmet=['dark', 'gold'], Pauldron=['dark', 'gold'], Belt=['belt'], Eye=['eye', 'iris', 'pupil'])
k = np.round(im / 8.).astype(int) - 1; ALLOW = np.zeros((len(names), len(M)), bool)
for i, n in enumerate(names):
    for m in {mn[j] for j in np.unique(g_['mat'][pt_ == i])} | set(MORE.get(n.split('.')[0], [])):
        if m in M: ALLOW[i, M.index(m)] = True
ok = own & (k >= 0) & (k < len(M)) & (np.abs(im - (k + 1) * 8.) < 2) & ALLOW[np.clip(part, 0, None), np.clip(k, 0, len(M) - 1)]; out = np.full((N, N), -1)
COL = eval('{' + re.search(r"COL = \{(.*?)\}", (P / 'scripts/kit.py').read_text(), re.S).group(1) + '}')
q = np.load(P / f'work/geo_{w}.npz'); game = np.full((N, N), -1)      # where the detailed model was not hit: the material of the game mesh's own triangle
for i, r, c, b in raster.tri_raster((q['uv'] * [1, -1] + [0, 1]) * N, N, N): x = mn[g_['mat'][q['tri'][i]]]; game[r, c] = M.index(x) if x in M else -1
only = own & ~ok & (game >= 0) & np.isin(np.array(names)[np.clip(part, 0, None)], ('Gorget', 'String', 'Quiver', 'Tunic', 'Boot.L', 'Boot.R')); k = np.where(only, game, k); ok |= only
for p in np.unique(part[own]):
    m = part == p; g = m & ok
    if not g.any(): out[m] = M.index('linen') if names[p] == 'String' else 0; print(names[p], 'no material hit'); continue
    i = ndimage.distance_transform_edt(~g, return_distances=False, return_indices=True); out[m] = k[i[0][m], i[1][m]]; print(f'{names[p]:12s}', {M[a]: round(float((out[m] == a).mean()), 3) for a in np.unique(out[m])}, 'missed', round(1 - float(g.sum() / m.sum()), 3))
np.save(P / f'work/{w}_mat.npy', out.astype('i2')); i = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); rgb = np.array([COL[m] for m in M])[out[tuple(i)]]; rgb = np.where(rgb <= .0031308, rgb * 12.92, 1.055 * rgb ** (1 / 2.4) - .055); Image.fromarray((rgb * 255 + .5).astype('u1')).save(P / f'work/{w}_flat.png')
