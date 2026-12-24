"""outfit_skin.py: the new skin beside the painted one: mean and spread of the light, fine detail (against a 4 texel blur), and where skin may not be."""
import numpy as np
from pathlib import Path
from PIL import Image
from scipy import ndimage
P = Path(__file__).resolve().parents[1]; M = P / 'work/outfit/maps'; z = np.load(M / 'm294_part.npz'); q = np.load(P / 'work/repaint/paint_Body.npz'); own, pos = q['own'], z['pos']; pn = np.array([str(x).split('.')[0] + ('.' + str(x)[-1] if str(x)[-2:] in ('.L', '.R') else '') for x in z['names']])[z['part']]; b = np.asarray(Image.open(M / 'm294_basecolor.png').convert('RGB'), 'f4'); l = b @ [.2126, .7152, .0722]; skin = (l > 85) & (b[..., 0] > b[..., 1] * 1.03) & (b[..., 1] > 75)
def row(n, m):
    m = m & own; g = lambda s: ndimage.gaussian_filter(np.where(m, l, 0), s) / np.maximum(ndimage.gaussian_filter(m.astype('f4'), s), 1e-3); e = ndimage.binary_erosion(m, iterations=6); print(f'{n:14s} texels {m.sum():7d} mean {l[m].mean():6.1f} median {np.median(l[m]):6.1f} sd {l[m].std():5.1f} fine {(l - g(4))[e].std():5.2f} rgb {np.median(b[m], 0)}')
row('hand right', pn == 'Hand.R'); row('hand left', pn == 'Hand.L'); a = (pn == 'Sleeve.R') & skin; row('arm', a); row('forearm', a & (pos[..., 2] < 1.12)); row('upper arm', a & (pos[..., 2] > 1.14)); row('thighs', (pn == 'Leggings') & skin); row('left holes', (pn == 'Sleeve.L') & skin)
k = own & skin; print('skin-like texels: trunk', int((k & (pn == 'Trunk')).sum()), 'of them with |x| < .14', int((k & (pn == 'Trunk') & (np.abs(pos[..., 0]) < .14)).sum()), '| legs above .800 m', int((k & (pn == 'Leggings') & (pos[..., 2] > .800)).sum()), '| linings', int((k & np.char.find(pn.astype(str), 'lining') >= 0).sum()) if False else '')
