"""far_cmp.py <level 1|2|3> [all]: a far level against the level above it and against LOD0 at the largest size at which the game shows it (bounding diameter 550 / 220 / 88 px, corpse 825 / 330 / 132 px).
Numbers: share of the picture covered against LOD0 (1 = as much bone as LOD0), overlap of the outlines, colour difference mean and 99 % (0-255), brightness of the bone. Sheet: work/reduce/cmp_<level>.png, real size enlarged 3 times.
flat: plain colours per material instead of the paint (for shapes before the bake). all: every frame of every clip, four sides, only numbers, worst frames first -> work/reduce/cmp_<level>.txt"""
import sys, os, subprocess
import numpy as np
from far_view import *
NAME = sys.argv[1]; l = int(NAME[0]); SIZE = 2.1; PXM = {1: 550, 2: 220, 3: 88}[l] / 1.9; full = 'all' in sys.argv; level = flat if 'flat' in sys.argv else level; TAG = '_flat' if 'flat' in sys.argv else ''
VIEWS = [('Standing', 0, 0, 0), ('Standing', 0, 60, 5), ('Standing', 0, 90, 0), ('Standing', 0, 180, 5), ('Walking', 6, 45, 5), ('Running', 5, 90, 0), ('Attack', 14, 30, 5), ('Attack', 20, 60, 5), ('Death', 22, 30, 10), ('Dead', 0, 40, 25)]
at, N, JX, SWJ = poser({v[0] for v in VIEWS} if not full else ('Standing', 'Walking', 'Running', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death', 'Dead')); L = [level(0), level(l - 1), level(NAME)] if l > 1 else [level(0), level(NAME)]
def one(k, fr, az, el, zoom=3):
    px = int(round(SIZE * PXM * (1.5 if k == 'Dead' else 1))); R, p = at(k, fr); c = np.array([p[0][0], p[0][1], max(p[0][2] - .05, .35)]); im = [picture(m, [pose(x, R, p, JX, SWJ) for x in m], az, el, c, SIZE, px, 4 if l > 1 else 2) for m in L]; (a, ca), (b, cb) = im[-2:]; o, co = im[0]
    m = (ca > .02) | (cb > .02); d = np.abs(enc(np.clip(a, 0, 1)) - enc(np.clip(b, 0, 1))).mean(2)[m] * 255; lum = lambda a_, c_: float((a_ * c_[..., None]).sum() / max(c_.sum(), 1e-6) / 3); return im, (cb.sum() / co.sum(), np.minimum(ca, cb).sum() / np.maximum(ca, cb).sum(), d.mean(), np.percentile(d, 99), lum(b, cb) / lum(o, co))
def num(v): return one(*v, 5)[1]
if __name__ == '__main__':
    if full:
        from multiprocessing import Pool; V_ = [(k, f, az) for k in N for f in range(N[k]) for az in (0, 60, 180, 270)]; r = list(zip(V_, Pool(6).map(num, V_, 8))); np.savez(O / f'cmp_{NAME}{TAG}.npz', v=np.array(V_, object), n=np.array([x[1] for x in r])); A = np.array([x[1] for x in r]); out = [f'level {l}, {len(r)} pictures: cover {A[:, 0].min():.2f} to {A[:, 0].max():.2f} middle {np.median(A[:, 0]):.2f} | overlap with the level above least {A[:, 1].min():.2f} middle {np.median(A[:, 1]):.2f} | difference mean {A[:, 2].mean():.1f}, worst {A[:, 2].max():.1f} | brightness against LOD0 {A[:, 4].min():.2f} to {A[:, 4].max():.2f}']
        for t, i in (('least cover', A[:, 0].argsort()[:6]), ('most cover', A[:, 0].argsort()[::-1][:6]), ('least overlap', A[:, 1].argsort()[:8])): out.append(t + ': ' + ', '.join(f'{r[j][0]} {A[j, 0]:.2f}/{A[j, 1]:.2f}' for j in i))
        (O / f'cmp_{NAME}{TAG}.txt').write_text('\n'.join(out) + '\n'); print('\n'.join(out))
    else:
        col = []; print('clip frame side | cover overlap mean p99 brightness')
        for v in VIEWS:
            im, n = one(*v); print(*v, '|', ' '.join(f'{x:.2f}' for x in n)); z = 3 if l > 1 else 1; col.append(np.vstack([np.asarray(Image.fromarray((enc(np.clip(a, 0, 1)) * 255).astype('u1')).crop((0, 0) + (int(round(SIZE * PXM)),) * 2 if v[0] != 'Dead' else (0, 0) + a.shape[:2]).resize((int(round(SIZE * PXM)) * z,) * 2, 0)) for a, _ in im]))
        n = 5; h = len(col) // n; big = [np.hstack(col[i * n:(i + 1) * n]) for i in range(h)]; [Image.fromarray(b).save(O / f'cmp_{NAME}{TAG}_{i}.png') for i, b in enumerate(big)]
