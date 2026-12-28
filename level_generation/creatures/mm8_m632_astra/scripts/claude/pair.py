"""The figure beside the native frame at equal height, straight from pose.py: pair.py <out.png> [views 0..4] [K px per sprite px] [grey] [x0,y0,x1,y1 crop in sprite px] [d = detailed mesh]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.path.insert(0, str(Path(__file__).resolve().parent))
from pose import *
from rast import view, portrait
from native import sprite
from PIL import Image
A = sys.argv[1:]; vs = A[1] if len(A) > 1 else '01234'; K = int(A[2]) if len(A) > 2 else 6; grey = 'grey' in A; crop = next((list(map(int, x.split(','))) for x in A[3:] if ',' in x), None)
f = np.vstack([F, bf + len(V)]); vc = a([list(bytes.fromhex(c)) for c in np.r_[colors, bc]]) / 255.; m = pose('Standing', 0); v = np.vstack([skin_pose(m), bow @ m['Crossbow'][:3, :3].T + m['Crossbow'][:3, 3]])
if grey: l = vc.mean(1, keepdims=True); vc = np.repeat(.50 + .55 * (l - .45), 3, 1).clip(.2, .8)
z = v[:len(V), 2]; hgt = np.ptp(z); mid = (z.max() + z.min()) / 2; cells = []
for q in vs:
    s = sprite('sa' + q, 0); h = s.height; hz = -45 * int(q); W = 210; S = Image.new('RGB', (W * K, h * K), (112, 115, 118)); im = s.resize((s.width * K, h * K), Image.NEAREST); S.paste(im, ((W - s.width) // 2 * K, 0), im); r = max(W, h); pic = portrait(v * [1, -1, 1], f, vc, hz, 0, [0, -60, mid], size=hgt * r / h, res=r * K, ss=1 if r * K > 1300 else 2, persp=9000, contact=1)
    M = (np.clip(pic, 0, 1) * 255).astype('u1'); y0 = (r - h) // 2 * K; x0 = (r - W) // 2 * K; M = M[y0:y0 + h * K, x0:x0 + W * K]; S = np.asarray(S)
    if crop: S, M = (t[crop[1] * K:crop[3] * K, crop[0] * K:crop[2] * K] for t in (S, M))
    else: S, M = (t[:, 18 * K:(W - 18) * K] for t in (S, M))
    cells += [S, M]
hh = max(c.shape[0] for c in cells); cells = [np.pad(c, ((hh - c.shape[0], 0), (0, 0), (0, 0)), constant_values=112) for c in cells]; n = 4 if len(cells) > 4 else len(cells)
while len(cells) % n: cells.append(np.full_like(cells[0], 112))
Image.fromarray(np.vstack([np.hstack(cells[i:i + n]) for i in range(0, len(cells), n)])).save(A[0])
