"""Neckline and collar beside the native sprite at one scale: front, three-quarter, side, back. neckboard.py <out.png> [low] [state=<folder with parts>]"""
import sys; A_ = sys.argv[:]; from shot import *
MM = .8154; low = 'low' in A_; st = next((a[6:] for a in A_ if a.startswith('state=')), None); im = np.asarray(Image.open(P / 'review/lead_native/head.png').convert('RGB')).astype(float); bg = np.median(im[:40, :100].reshape(-1, 3), 0); COL.update({'cap': (.2, .2, .19), 'band': (.26, .26, .25), 'hair': (.16, .085, .045), 'Tunic': (.10, .24, .12), 'Gold': (.36, .19, .05), 'Lining': (.05, .08, .06), 'Blue': (.06, .10, .32)})
ms = []
for k in ('Doublet', 'Collar', 'Binding', 'Skin', 'Cap', 'Hair', 'Eye.L', 'Eye.R'):
    d = np.load((Path(st) if st else W / 'parts') / f'{k}.npz'); ms.append((d['lv'], d['lf'], d['lm']) if low else (d['v'], d['f'], d['m']))
rows = []
for v, k in (('front', 0), ('qr', 1), ('right', 2), ('back', 4)):
    a = im[:, k * 840:(k + 1) * 840]; m = np.abs(a - bg).sum(2) > 45; y0 = int(np.argmax(m.sum(1) > 20)); c = np.mean([np.flatnonzero(m[y]).mean() for y in range(y0 + 20, y0 + 60)]); L = int(np.clip(c - 270, 0, 300)); pic = a[y0 + 230:y0 + 470, L:L + 540]; x0, x1 = (L - c) * MM / 1000, (L + 540 - c) * MM / 1000
    d = np.array(DIR[v], float) * [1, 1, 0]; r = unit(np.cross(-unit(d), (0, 0, 1))); cc = np.array([0, -.0375, 0]) @ r; g = small(view(ms, d, box=(cc + x0, cc + x1, 1.7455 - 470 * MM / 1000, 1.7455 - 230 * MM / 1000), h=720, ao=10)); rows.append(np.vstack([np.asarray(Image.fromarray(pic.astype('u1')).resize((g.shape[1], g.shape[0]), 0)), g]))
save(vcat([hcat(rows[:2]), hcat(rows[2:])]), A_[1])
