"""Design pictures for the painter: her face from the HD master, her native head from three sides, the whole figure. -> work/pt/in/ref_*.png"""
from common import *
from PIL import Image
im = Image.open(P.parent / 'mm7_m214_claude/references_hd/01_front.png').convert('RGB'); O = OUT / 'in'; O.mkdir(exist_ok=True)
im.crop((410, 20, 620, 230)).resize((1050, 1050), Image.LANCZOS).save(O / 'ref_face.png'); im.save(O / 'ref_body.png'); o = []
for n in ('aa0', 'ah2', 'aa3'):
    a = np.array(Image.open(P.parent / f'mm7_m214/native/m214{n}.png').convert('RGB')).astype(int); w = (a.min(2) > 175) & (np.ptp(a, 2) < 12); w[60:] = False; y, x = np.nonzero(w); from scipy import ndimage as nd; l, k = nd.label(nd.binary_dilation(w)); s = np.array([((l == i) & w).sum() for i in range(1, k + 1)]); print(n, s); i = s.argmax() + 1; y, x = np.nonzero((l == i) & w); cy, cx = y.min(), int(x.mean()); b = Image.fromarray(a.astype('u1')).crop((cx - 17, cy - 3, cx + 17, cy + 31)); o.append(np.array(b.resize((408, 408), Image.LANCZOS)))
Image.fromarray(np.hstack(o)).save(O / 'ref_sprite.png')
