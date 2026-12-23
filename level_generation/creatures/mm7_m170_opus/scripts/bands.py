"""Gold piping down both sides of the skirt and its gold hem, cut by distance to the detailed cloth's own curves (straight, equally wide): bands.py ->
work/Body_band.png (4096, 255 = gold) and work/Body_bd.npz (sd = metres inside the border, along = metres along it)."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
import raster
P = Path(__file__).resolve().parents[1]; N = 4096; R = raster.load('Body', N); part, pos = R['part'], R['pos']; names = [str(x) for x in np.load(P / 'work/rig.npz')['parts']]; T = np.load(P / 'work/trims.npz'); sd = np.full((N, N), -9., 'f4'); al = np.zeros((N, N), 'f4')
def curve(c): L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; t = np.arange(0, L[-1], .0008); return np.stack([np.interp(t, L, c[:, i]) for i in range(3)], 1), t
def put(target, c, w):
    p, t = curve(c); m = part == names.index(target); d, i = cKDTree(p).query(pos[m], workers=6); s = w - d; k = s > sd[m]; a, b = sd[m], al[m]; a[k], b[k] = s[k], t[i][k]; sd[m], al[m] = a, b
put('Skirt', T['hem'], .030); put('ZHem', T['hem'], .012); put('Skirt', T['side0'], .0095); put('Skirt', T['side1'], .0095)
px = np.linalg.norm(R['dx'], axis=2); band = np.clip(sd / np.maximum(px, 1e-5) + .5, 0, 1) * (part >= 0); Image.fromarray((band * 255 + .5).astype('u1')).save(P / 'work/Body_band.png'); np.savez(P / 'work/Body_bd.npz', sd=sd, along=al, w=np.where(np.isin(part, [names.index('Skirt'), names.index('ZHem')]), .03, 1).astype('f4')); print('band share', round(float((band > .5).sum() / (part >= 0).sum()), 4))
