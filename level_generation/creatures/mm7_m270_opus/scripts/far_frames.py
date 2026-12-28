"""far_frames.py <level>: EVERY frame of every clip, attack first, four sides, against the level above at the level's largest size: cover, overlap of the outlines, colour difference, largest connected patch that is dark in one and light in the other (a black hole or a missing part; in screen pixels)
-> work/logs/frames_<l>.txt with the worst of each, and review/far/film_<clip>_<l>.png: every frame (Standing and Fidget every third), level above over this level, two sides"""
from far_view import *
from multiprocessing import Pool
from scipy import ndimage
l = int(sys.argv[1]); PXM = {1: 550, 2: 220, 3: 88}[l] / 1.9; SZ = 2.1; CLIPS = ('Attack', 'Jog', 'Walking', 'Hit', 'Fidget', 'Death', 'Dead', 'Standing'); L = None
def one(a):
    global L
    if L is None: L = [level(l - 1), level(l)]
    k, f, az = a; R, p = at(k, float(f)); c = centre(p, k == 'Dead' or (k == 'Death' and f > 20)); n = int(round(SZ * PXM)); (x, cx), (y, cy) = (picture(m, [pose(q, R, p) for q in m], az, 8 if k not in ('Dead', 'Death') else 20, c, SZ, n, 2 if l == 1 else 4) for m in L)
    X, Y = (enc(np.clip(q, 0, 1)).mean(-1) * 255 for q in (x, y)); m = (cx > .02) | (cy > .02); d = ndimage.uniform_filter(X, 3) - ndimage.uniform_filter(Y, 3); both = (cx > .9) & (cy > .9); pt = []
    for s in (d > 55, d < -55): q, j = ndimage.label(s & both); pt.append(int(np.bincount(q.ravel())[1:].max()) if j else 0)
    r = (cy.sum() / cx.sum(), np.minimum(cx, cy).sum() / np.maximum(cx, cy).sum(), np.abs(X - Y)[m].mean(), *pt); im = None
    if az in (30, 200) and (f % 3 == 0 or k not in ('Standing', 'Fidget')): w = int(n * .56); x0 = int(n * .22) if k not in ('Dead', 'Death') else 0; w = w if x0 else n; T = 150 if x0 else 210; im = [np.asarray(Image.fromarray((enc(np.clip(q, 0, 1)) * 255).astype('u1')[:, x0:x0 + w]).resize((T, int(T * n / w)), Image.LANCZOS if l == 1 else Image.NEAREST)) for q in (x, y)]
    return a, r, im
if __name__ == '__main__':
    J = [(k, f, az) for k in CLIPS for f in range(len(CL[k + '|R'])) for az in (30, 110, 200, 290)]
    with Pool(5) as po: O_ = po.map(one, J, 4)
    A = np.array([o[1] for o in O_]); t = [f'level {l}, {len(J)} pictures (every frame): cover {A[:, 0].min():.2f}-{A[:, 0].max():.2f}, overlap least {A[:, 1].min():.2f}, difference mean {A[:, 2].mean():.1f} worst {A[:, 2].max():.1f}, largest patch darker {A[:, 3].max():.0f} px, lighter {A[:, 4].max():.0f} px']
    for k in CLIPS: s = [i for i, j in enumerate(J) if j[0] == k]; b = A[s]; t.append(f'{k:9s} {len(s):4d} pictures  overlap least {b[:, 1].min():.2f} {J[s[b[:, 1].argmin()]][1:]}  difference worst {b[:, 2].max():.1f} {J[s[b[:, 2].argmax()]][1:]}  darker patch {b[:, 3].max():.0f} px {J[s[b[:, 3].argmax()]][1:]}  lighter patch {b[:, 4].max():.0f} px {J[s[b[:, 4].argmax()]][1:]}')
    (P / f'work/logs/frames_{l}.txt').write_text('\n'.join(t) + '\n'); print('\n'.join(t))
    for k in CLIPS:
        for az in (30, 200):
            im = [o[2] for o in O_ if o[0][0] == k and o[0][2] == az and o[2]]; c = 15 if k not in ('Death', 'Dead') else 11; rows = []
            for i in range(0, len(im), c):
                for j in (0, 1): q = [x[j] for x in im[i:i + c]]; q += [np.zeros_like(q[0])] * (c - len(q)); rows.append(np.hstack(q))
            Image.fromarray(np.vstack(rows)).save(P / f'review/far/film_{k}_{l}_{az}.png')
