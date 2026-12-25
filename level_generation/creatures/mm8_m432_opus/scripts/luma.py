"""luma.py <run>: tones of the parts in the game (day, close picture, middle figure and the first tier) beside the same parts of the native sprite in its tier colours. Prints median luma 0..1, spread and colour."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
import native_sheet as ns
P = Path(__file__).resolve().parents[1]; L = np.array([.2126, .7152, .0722]); A = np.asarray(Image.open(P / f'review/ingame/{sys.argv[1]}/01-close.png').convert('RGB'), float)
rgb, m = ns.spr('m432sa0', 433); y, x = np.nonzero(m); rgb = rgb[y.min():y.max() + 1, x.min():x.max() + 1].astype(float); mk = m[y.min():y.max() + 1, x.min():x.max() + 1]; print('sprite', rgb.shape)
def st(a): l = a @ L / 255; return 'luma %.3f sd %.3f rgb %s' % (np.median(l), l.std(), np.median(a, 0).round().astype(int).tolist())
B = dict(face=((1255, 330, 1310, 395)), hair=((1255, 310, 1315, 335)), breast=((1258, 425, 1325, 458)), disc_light=((1296, 470, 1318, 510)), cloth=((1345, 498, 1388, 512)), girdle=((1195, 550, 1290, 580)), trousers=((1180, 610, 1240, 720)), boot=((1150, 780, 1190, 870)))
for k, b in B.items(): print(f'game {k:10s}', st(A[b[1]:b[3], b[0]:b[2]].reshape(-1, 3)))
H, W = mk.shape
if len(sys.argv) > 2: Image.fromarray(np.where(mk[..., None], rgb, 120).astype('u1')).resize((W * 6, H * 6), 0).save(P / 'work/tmp/spr6.png')
S = dict(face=(60, 62, 73, 76), hair=(60, 53, 74, 58), breast=(58, 86, 74, 90), disc_light=(64, 92, 72, 104), cloth=(82, 98, 90, 104), girdle=(64, 114, 82, 122), trousers=(48, 135, 62, 165), boot=(38, 188, 50, 206))
for k, b in S.items(): q = mk[b[1]:b[3], b[0]:b[2]]; print(f'sprite {k:8s}', st(rgb[b[1]:b[3], b[0]:b[2]][q]))
