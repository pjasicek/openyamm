"""Picture of the back-face gate: grey picture, red = sky behind a back face, yellow = the next front face is far behind it. backpic.py out.png <spec as quick.py> ... [cols=] [res=] [state=]"""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); A = [x for x in sys.argv[1:] if '=' not in x]; KW = dict(x.split('=', 1) for x in sys.argv[1:] if '=' in x); sys.argv = sys.argv[:1] + (['state=' + KW['state']] if 'state' in KW else [])
import numpy as np, quick
from PIL import Image
S = [quick.Scene(KW.get('state')) for _ in 'ab']; S[1].f = S[1].f[:, ::-1]; v, f, n, uv, cr = S[1].S; S[1].S = (v, f[:, ::-1], n, uv, cr); r = int(KW.get('res', 500)); ims, lb = [], []
for sp in A[1:]:
    cl, fr, view, at, size = sp.split(':')
    for k in quick.frames(fr, len(S[0].c[cl + '|R'])):
        im = S[0].shot(cl, k, view, at, float(size), r, 1); zf, i0 = S[0].z.copy(), S[0].ids.copy(); S[1].shot(cl, k, view, at, float(size), r, 1); zb, i1 = S[1].z, S[1].ids; b = (i1 >= 0) & (zb < zf - .0015); a = np.asarray(im.convert('RGB')).copy().reshape(-1, 3); a[b & (i0 < 0)] = (255, 0, 0); a[b & (i0 >= 0) & (zf - zb > .025)] = (255, 220, 0); L = np.array(S[0].PN + ['Staff'])[np.r_[S[0].p, np.full(len(f), len(S[0].PN))]]; q = i1[b & (i0 < 0)]; V_ = S[0].pose(cl, k)[0]; print(sp, k, 'sky', {str(x): (int(c), S[0].g['v'][S[0].f[q[(L[q] == x) & (q < len(S[0].f))]]].mean((0, 1)).round(2).tolist() if x != 'Staff' else '') for x, c in zip(*np.unique(L[q], return_counts=True)) if c > 8}); ims.append(Image.fromarray(a.reshape(r, r, 3))); lb.append(f'{cl} {k} {view}')
quick.sheet(ims, int(KW.get('cols', 4)), lb).save(A[0]); print('BACKPIC', A[0])
