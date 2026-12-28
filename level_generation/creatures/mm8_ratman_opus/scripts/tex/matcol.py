"""matcol.py <Body|Head|Sword>: the material of every texel, from its place on the figure (fur ends in ragged tongues on the forearm) -> work/<set>_mat.npz and work/<set>_flat.png, the plain colours under the paint."""
import sys
from pathlib import Path
S = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(S), str(Path(__file__).resolve().parent)]
import numpy as np
from PIL import Image
from scipy import ndimage
import raster, skin as SK, body as B, head as H
P = S.parent; WD = P / 'work'; which = sys.argv[1]; N = 2048; q = np.load(WD / f'frozen/geo_{which}.npz'); R = raster.load(which, N); own = R['face'] >= 0
COL = dict(fur=(.17, .135, .10), skin=(.42, .22, .14), nose=(.05, .045, .05), lip=(.36, .15, .12), mouth=(.20, .06, .055), ear=(.17, .12, .15), lid=(.05, .04, .035), vest=(.44, .42, .40), pants=(.055, .17, .075), lining=(.03, .03, .03), boot=(.11, .055, .028), lace=(.45, .42, .37), toe=(.42, .22, .15), claw=(.60, .56, .46), tail=(.38, .20, .14), belt=(.12, .055, .025), strap=(.035, .03, .028), pouch=(.15, .065, .03), stud=(.45, .45, .47), eye=(.012, .01, .01), tooth=(.62, .56, .42), tongue=(.38, .12, .10), whisker=(.03, .025, .022), blade=(.30, .305, .32), grip=(.06, .035, .022), collar=(.10, .10, .105), pommel=(.055, .055, .06)); names = list(COL)
f = R['face'][own]; fm = q['mat'].astype(str)[f]; fm = np.where(np.isin(fm, ('vestin', 'pantsin')), 'lining', fm); X = R['pos'][own].astype(float); Nn = R['nor'][own].astype(float); part = q['part'].astype(str)[f]
def noise3(p, mm, seed): r = ndimage.gaussian_filter(np.random.default_rng(seed).normal(size=(64, 64, 64)), .8, mode='wrap'); r /= r.std() * 1.6; return np.clip(ndimage.map_coordinates(r, (p / (mm / 1000)).T % 64, order=1, mode='grid-wrap'), -1.2, 1.2)
m = fm.astype('U8').copy(); sk = fm == 'skin'
if sk.any():
    x = X[sk]; n = Nn[sk]; b = B.sp(x); t = (b - B.S_) @ B.ua / np.linalg.norm(B.E_ - B.S_); al = x @ (B.ua * [1, -1, 1]); wild = .26 * noise3(np.c_[x[:, 0] * 2.6, x[:, 1] * 2.6, x[:, 2] * .9], 17, 5) + .12 * noise3(x * [2.2, 2.2, .8], 7, 6); o = np.where((part[sk] == 'Arms') & (SK.furry(b) + wild < .5), 'skin', 'fur').astype('U8')
    if which == 'Head':
        h = H.fr(x); up, dn, ah = H.lips(h); deep = np.minimum(H.SKULL(h), H.JAW(h)); de = np.linalg.norm(h - H.EYE, axis=1); hn = np.c_[np.where(x[:, 0] >= 0, 1, -1) * n[:, 0], -n[:, 1], n[:, 2]]; o[(up > -.0042) & (dn > -.0042) & (ah > -.006) & (h[:, 1] > .40)] = 'lip'; o[(deep < -.0050) & (h[:, 1] > .335) & (de > .034)] = 'mouth'
        en = SK.unit(np.array([.52, .80, .28])); eu = np.array([.30, -.18, 1.]); eu = SK.unit(eu - eu @ en * en); e = h - H.EAR; o[(hn @ en > .10) & (e @ eu > -.006) & (np.linalg.norm(e - .034 * eu, axis=1) < .050) & (np.abs(e @ en) < .035)] = 'ear'; o[de < H.ER + .0058] = 'lid'; o[(H.nosepad(h) < .0062) & (h[:, 2] > 1.3065) & (h[:, 1] > .6085)] = 'nose'
    m[sk] = o
mat = np.full((N, N), -1, 'i2'); mat[own] = np.array([names.index(v) for v in m]); [print(n, int((m == n).sum()), end='; ') for n in np.unique(m)]
np.savez(WD / f'{which}_mat.npz', mat=mat, names=np.array(names)); near = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); c = np.array([COL[n] for n in names])[mat[tuple(near)]]; Image.fromarray((np.where(c < .0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - .055) * 255).round().astype('u1')).save(WD / f'{which}_flat.png'); print('\nFLAT', which)
