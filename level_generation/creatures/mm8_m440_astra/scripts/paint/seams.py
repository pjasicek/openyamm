"""seams.py [part ...]: tone steps across chart borders, in the finished colour, the merged paint and the cavity map, and corner normals that differ. For every cut edge inside one material the maps are read 3 texels inside on both sides, at five places.
Prints per part the 90th percentile of the step (|ln a/b|) and lists the worst edges."""
import sys
from base import *
from PIL import Image
m = load(); lab = m['part'].astype(str); F, V, UV, NO = m['F'], m['V'], m['UV'] * [1, -1] + [0, 1], m['N']; LU = A([.2126, .7152, .0722]); I = {}
for w, S in ATL.items(): I[w] = dict(color=np.asarray(Image.open(WD / f'maps/m440_{w.lower()}_color.png').convert('RGB'), 'f4') / 255 @ LU, paint=np.asarray(Image.open(WD / f'paint_{w}.png').convert('RGB'), 'f4') / 255 @ LU, ao=np.asarray(Image.open(WD / f'{w}_ao.png').convert('L'), 'f4') / 255)
_, key = np.unique(np.round(V, 5), axis=0, return_inverse=True); key = key.ravel(); E = {}
for f in range(len(F)):
    for k in range(3): a, b = key[F[f, k]], key[F[f, (k + 1) % 3]]; E.setdefault((min(a, b), max(a, b)), []).append((f, k, a > b))
rows = []; nrm = []
def read(im, uv): s = im.shape[0]; x = np.clip((uv * s).astype(int), 2, s - 3); return np.mean([im[x[:, 1] + dy, x[:, 0] + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)], 0)
for e, L in E.items():
    if len(L) != 2: continue
    q = []; S = ATL[str(m['atlas'][L[0][0]])]
    for f, k, rev in L:
        i, j = (k, (k + 1) % 3) if not rev else ((k + 1) % 3, k); a, b, c = UV[f, i], UV[f, j], UV[f, 3 - i - j]; t = np.linspace(.15, .85, 5)[:, None]; p = a * (1 - t) + b * t; n = A([-(b - a)[1], (b - a)[0]]); n = n / max(np.linalg.norm(n), 1e-9); n = n * np.sign((c - a) @ n); q.append((a, b, p + n * 3.5 / ATL[str(m['atlas'][f])], NO[f, i], NO[f, j], str(m['atlas'][f]), f))
    x, y = q; dn = min(x[3] @ y[3], x[4] @ y[4])
    if dn < .97: nrm.append((np.degrees(np.arccos(np.clip(dn, -1, 1))), lab[x[6]], lab[y[6]], V[[F[x[6]][0]]][0]))
    if x[5] == y[5] and np.abs(x[0] - y[0]).max() < 1e-5 and np.abs(x[1] - y[1]).max() < 1e-5: continue
    if m['mat'][x[6]] != m['mat'][y[6]]: continue
    d = {k: float(np.log(np.maximum(read(I[x[5]][k], x[2]), .02).mean() / np.maximum(read(I[y[5]][k], y[2]), .02).mean())) for k in ('color', 'paint', 'ao')}; mid = (V[F[x[6]]].mean(0) + V[F[y[6]]].mean(0)) / 2; rows.append((abs(d['color']), d, lab[x[6]], lab[y[6]], mid, x[6], y[6]))
pick = sys.argv[1:]; rows = [r for r in rows if not pick or r[2] in pick or r[3] in pick]
for p in sorted({r[2] for r in rows}): v = A([r[0] for r in rows if r[2] == p]); print(f'{p:14s} cut edges {len(v):4d}  step p50 {np.median(v):.2f} p90 {np.percentile(v, 90):.2f} max {v.max():.2f}')
for r in sorted(rows, key=lambda r: -r[0])[:30]: print('%.2f' % r[0], {k: round(v, 2) for k, v in r[1].items()}, r[2], r[3], r[4].round(2).tolist(), r[5], r[6])
print('corner normals that differ on the body:', len([n for n in nrm if n[1].split('.')[0] in ('Leg', 'Arm', 'Breast', 'Belly', 'Back', 'Hips', 'Nape', 'Hand', 'Foot')])); [print(round(n[0]), n[1], n[2], n[3].round(2).tolist()) for n in nrm if n[1].split('.')[0] in ('Leg', 'Arm', 'Breast', 'Belly', 'Back', 'Hips', 'Nape', 'Hand', 'Foot')][:0]
if pick:
    print('all edges between', pick[:2]); [print('%.2f' % r[0], {k: round(v, 2) for k, v in r[1].items()}, r[2], r[3], r[4].round(2).tolist(), 'best', [round(float(np.load(WD / 'paint_Skin.npz')['best'][tuple((UV[q].mean(0)[::-1] * N).astype(int))]), 2) for q in r[5:7]]) for r in rows if {r[2], r[3]} == set(pick[:2]) and len(pick) == 2]
