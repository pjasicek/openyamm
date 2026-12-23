"""forehead.py: after head_fix.py: the forehead that came free gets its paint from the face pictures (it was filled with one colour as hidden skin). Every other texel keeps what it had.
work/stateB1/paint_Head.npz -> work/repaint/paint_Head.npz"""
import sys, numpy as np
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); import project_paint as pp
from scipy import ndimage
z = dict(np.load(P / 'work/stateB1/paint_Head.npz')); q = np.load(P / 'work/geo_Head.npz'); o = np.load(P / 'work/stateB1/geo_Head.npz'); new = o['inner'].astype(bool) & ~q['inner'][:len(o['inner'])].astype(bool); m = np.zeros(z['own'].shape, bool)
for i, r, c, b in pp.tri((o['uv'][new] * [1, -1] + [0, 1]) * pp.N, pp.N, pp.N): m[r, c] = True
m &= z['own'] & (pp.PT[z['part']] == 'Face'); X, Nn = z['pos'][m].astype(float), z['nor'][m].astype(float); Nn /= np.linalg.norm(Nn, axis=1)[:, None]; C, W = pp.project('face', X, Nn); w = W ** 9; col = (C * w[..., None]).sum(1) / np.maximum(w.sum(1), 1e-12)[:, None]; b = W.max(1); print('forehead texels', int(m.sum()), 'seen well', round(float((b > .5).mean()), 3), 'under .35', int((b < .35).sum()))
ok = b > .1; im = z['col']; k = np.argwhere(m); im[tuple(k[ok].T)] = col[ok]; z['see'][m] = b; z['inner'][m] = 0; i = ndimage.distance_transform_edt(~z['own'], return_distances=False, return_indices=True); im = im[tuple(i)]; lum = im @ pp.L; z['col'] = im; z['h'] = (lum / np.maximum(ndimage.gaussian_filter(lum, 5), .03) - 1).clip(-.4, .4); np.savez(P / 'work/repaint/paint_Head.npz', **z); Image.fromarray((im * 255).clip(0, 255).astype('u1')).save(P / 'work/repaint/paint_Head.png')
