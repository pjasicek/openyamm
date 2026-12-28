"""far_cmp.py <level 1|2|3> [all]: a far level against the level above it and against LOD0 at the largest size at which the game shows it (bounding diameter 550 / 220 / 88 px, corpse 825 / 330 / 132 px).
Numbers: covered area against LOD0, overlap of the outlines with the level above, colour difference mean and 99 % (0-255), brightness against LOD0. Sheet: work/reduce/pics/cmp_<level>.png (LOD0, level above, this level; enlarged 3 times for LOD2, 4 for LOD3).
all: every second frame of every clip, four sides, only numbers -> work/reduce/cmp_<level>.txt"""
import sys
import numpy as np
from far_view import *
NAME = sys.argv[1]; l = int(NAME[0]); SIZE = 2.1; PXM = {1: 550, 2: 220, 3: 88}[l] / 1.9; full = 'all' in sys.argv; TI = int(next((a[5:] for a in sys.argv if a.startswith('tier=')), 0))
VIEWS = [('Standing', 0, 0, 0), ('Standing', 0, 60, 5), ('Standing', 0, 90, 0), ('Standing', 0, 180, 5), ('Walking', 6, 45, 5), ('Jog', 5, 90, 0), ('Attack', 13, 30, 5), ('Attack', 19, 60, 5), ('Death', 26, 30, 10), ('Dead', 0, 40, 25)]
L = [level(k, TI) for k in ((0, l - 1, NAME) if l > 1 else (0, NAME))]
def one(k, fr, az, el):
    px = int(round(SIZE * PXM * (1.5 if k == 'Dead' else 1))); R, p = at(k, fr); c = centre(p, k == 'Dead' or (k == 'Death' and fr > 40)); im = [picture(m, [pose(x, R, p) for x in m], az, el, c, SIZE, px, 4 if l > 1 else 2) for m in L]; (a, ca), (b, cb) = im[-2:]; o, co = im[0]
    m = (ca > .02) | (cb > .02); d = np.abs(enc(np.clip(a, 0, 1)) - enc(np.clip(b, 0, 1))).mean(2)[m] * 255; lum = lambda a_, c_: float((a_ * c_[..., None]).sum() / max(c_.sum(), 1e-6) / 3); return im, (cb.sum() / co.sum(), np.minimum(ca, cb).sum() / np.maximum(ca, cb).sum(), d.mean(), np.percentile(d, 99), lum(b, cb) / lum(o, co))
def num(v): return one(*v)[1]
if __name__ == '__main__':
    if full:
        from multiprocessing import Pool; V_ = [(k, f, az, 5) for k in ('Standing', 'Walking', 'Jog', 'Attack', 'Hit', 'Fidget', 'Death', 'Dead') for f in range(0, len(CL[k + '|R']), 20 if k in ('Standing', 'Dead') else 6 if k == 'Fidget' else 2) for az in (0, 60, 180, 270)]
        with Pool(8) as po: A = np.array(po.map(num, V_, 8))
        out = [f'level {l}, {len(A)} pictures: cover {A[:, 0].min():.2f} to {A[:, 0].max():.2f} middle {np.median(A[:, 0]):.2f} | overlap with the level above least {A[:, 1].min():.2f} middle {np.median(A[:, 1]):.2f} | difference mean {A[:, 2].mean():.1f}, worst {A[:, 2].max():.1f} | brightness against LOD0 {A[:, 4].min():.2f} to {A[:, 4].max():.2f}']
        for t, i in (('least cover', A[:, 0].argsort()[:6]), ('most cover', A[:, 0].argsort()[::-1][:6]), ('least overlap', A[:, 1].argsort()[:8]), ('largest difference', A[:, 2].argsort()[::-1][:6])): out.append(t + ': ' + ', '.join(f'{V_[j][:3]} {A[j, 0]:.2f}/{A[j, 1]:.2f}/{A[j, 2]:.0f}' for j in i))
        (O / f'cmp_{NAME}.txt').write_text('\n'.join(out) + '\n'); print('\n'.join(out))
    else:
        col = []; print('clip frame side | cover overlap mean p99 brightness'); z = {1: 1, 2: 3, 3: 4}[l]; w = int(round(SIZE * PXM))
        for v in VIEWS:
            im, n = one(*v); print(*v, '|', ' '.join(f'{x:.2f}' for x in n)); x0 = int(w * .16) if v[0] != 'Dead' else int(w * .25); col.append(np.vstack([np.asarray(Image.fromarray((enc(np.clip(a, 0, 1)) * 255).astype('u1')).crop((x0, 0, x0 + int(w * .72), w)).resize((int(w * .72) * z, w * z), 0)) for a, _ in im]))
        n = 5; [Image.fromarray(np.hstack(col[i * n:(i + 1) * n])).save(O / f'pics/cmp_{NAME}_{i}{"" if not TI else "bc"[TI - 1]}.png') for i in range(2)]
