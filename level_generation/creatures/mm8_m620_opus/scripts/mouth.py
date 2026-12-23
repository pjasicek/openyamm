"""Closes the slit between the lips after the UV freeze: a dark cap over the open border of the mouth, set 1.5 mm back, on its own tiny free spot of the head atlas.
Changes work/rig_split.npz and work/geo_Head.npz (keeps *_open.npz as the untouched input); no existing vertex or UV moves."""
import shutil
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
P = Path(__file__).resolve().parents[1]; A, B = P / 'work/rig_split.npz', P / 'work/geo_Head.npz'
for f in (A, B):
    o = f.with_name(f.stem + '_open.npz')
    if not o.exists(): shutil.copy2(f, o)
g = dict(np.load(A.with_name('rig_split_open.npz'))); q = dict(np.load(B.with_name('geo_Head_open.npz'))); PT = [str(x) for x in g['parts']]; V, F = g['v'], g['f']; f = F[g['part'][F[:, 0]] == PT.index('Face')]
e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); k = {}; [k.setdefault((min(a, b), max(a, b)), []).append((a, b)) for a, b in e.tolist()]; b = [x[0] for x in k.values() if len(x) == 1]; m = np.array([V[list(x)].mean(0) for x in b]); lip = np.unique([v for x, c in zip(b, m) if c[1] < -.12 and 1.57 < c[2] < 1.64 for v in x]); p = V[lip]
xs = np.unique(p[:, 0].round(4)); xs = np.linspace(p[:, 0].min(), p[:, 0].max(), 9); up = p[:, 2] >= np.interp(p[:, 0], xs, [np.median(p[np.abs(p[:, 0] - x) < .004, 2]) for x in xs]); near = lambda x: p[np.argsort(np.abs(p[:, 0] - x))[:3]]
v = []; w = []                                             # a strip of 8 quads, 3 mm high, just behind the lips
for x in xs:
    c = near(x).mean(0); i = lip[np.argsort(np.abs(p[:, 0] - x))[:3]]; W = g['w'][i].mean(0); W = W / W.sum()
    for dz in (.0035, -.0035): v.append([x, c[1] + .0016, c[2] + dz]); w.append(W)
W = np.array(w); top = np.argsort(-W, axis=1)[:, 4:]; np.put_along_axis(W, top, 0, 1); W /= W.sum(1)[:, None]; v = np.array(v); n0 = len(V); nf = np.concatenate([[(2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2)] for i in range(8)]); fn = np.cross(v[nf[:, 1]] - v[nf[:, 0]], v[nf[:, 2]] - v[nf[:, 0]])
if fn[:, 1].mean() > 0: nf = nf[:, ::-1]
im = Image.new('L', (1024, 1024)); d = ImageDraw.Draw(im); [d.polygon([tuple(c) for c in (t * [1, -1] + [0, 1]) * 1024], fill=1, outline=1) for t in q['uv']]; dist = ndimage.distance_transform_edt(np.pad(np.array(im) == 0, 1)[1:-1, 1:-1]); dist[:12] = dist[-12:] = 0; dist[:, :12] = dist[:, -12:] = 0; r, c = np.unravel_index(dist.argmax(), dist.shape); print('free spot of the head atlas', (int(c), int(r)), 'half width px', round(float(dist.max()), 1)); h = min(dist.max() * .35, 6) / 1024; ctr = np.array([(c + .5) / 1024, 1 - (r + .5) / 1024]); uvq = lambda i: ctr + [h * (i // 2 / 4 - 1), h * (1 - 2 * (i % 2))]
PT.append('Mouth'); pid = len(PT) - 1; g['parts'] = np.array(PT); add = lambda a, x: np.concatenate([a, np.asarray(x, a.dtype)]); g['v'] = add(g['v'], v); g['w'] = add(g['w'], W); g['part'] = add(g['part'], [pid] * len(v)); g['inner'] = add(g['inner'], [0] * len(v)); g['nrm'] = add(g['nrm'], np.tile([0, -1., 0], (len(v), 1))); g['f'] = add(g['f'], nf + n0); g['mat'] = add(g['mat'], [g['mat'][0]] * len(nf)); np.savez_compressed(A, **g)
q['v'] = g['v']; q['part'] = g['part']; q['inner'] = g['inner']; q['f'] = add(q['f'], nf + n0); q['n'] = add(q['n'], np.tile([0, -1., 0], (len(nf), 3, 1))); q['uv'] = add(q['uv'], [[uvq(i) for i in t] for t in nf]); np.savez(B, **q); print('MOUTH closed with', len(nf), 'triangles; model', len(g['f']))
