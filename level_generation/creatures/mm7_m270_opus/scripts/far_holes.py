"""far_holes.py [levels]: openings of the far levels over every frame of every clip, eight sides, two heights: background seen where LOD0 is solid for at least T mm around (T = 1.5 screen pixels at the level's largest size), largest connected patch in screen pixels. -> work/reduce/holes_<level>.png shows the worst ones."""
from multiprocessing import Pool
from scipy import ndimage as nd
from far_view import *
LV = sys.argv[1:] or ['1', '2', '3']; PX = {'1': 550, '2': 220, '3': 88}; S = 2.5; CLIPS = ('Standing', 'Walking', 'Jog', 'Attack', 'Hit', 'Fidget', 'Death', 'Dead')
M_ = {}
def one(a):
    l, k, f, az, el = a
    for q in ('0', l):
        if q not in M_: M_[q] = level(q, grey=True)
    px = 330; R, p = at(k, f); c = centre(p, k == 'Dead' or (k == 'Death' and f > 34)); C = []
    for q in ('0', l): C.append(picture(M_[q], [pose(x, R, p) for x in M_[q]], az, el, c, S, px, 2)[1])
    r = max(1, int(np.ceil(1.5 * 1.9 / PX[l] * px / S))); y, x = np.mgrid[-r:r + 1, -r:r + 1]; solid = nd.binary_erosion(C[0] > .99, x * x + y * y <= r * r); h = solid & (C[1] < .5); lab, n = nd.label(h, np.ones((3, 3))); bg, nb = nd.label(C[1] < .5); shut = [q for q in np.unique(bg[h]) if q and not (set(np.unique(bg[0])) | set(np.unique(bg[-1])) | set(np.unique(bg[:, 0])) | set(np.unique(bg[:, -1]))) & {q} and not ((bg == q) & (C[0] < .5)).any()]; en = np.isin(bg, shut).sum()          # shut in on all sides and solid in LOD0 = a real hole
    big = nd.sum(h, lab, range(1, n + 1)).max() if n else 0; u = (S / px * PX[l] / 1.9) ** 2; return h.sum() * u, big * u, en * u
if __name__ == '__main__':
    V = [(k, f, az, el) for k in CLIPS for f in range(0, len(CL[k + '|R']), {'Standing': 15, 'Fidget': 8, 'Dead': 16}.get(k, 1)) for az in range(0, 360, 45) for el in (5, 40)]
    with Pool(8) as po:
        for l in LV:
            A = np.array(po.map(one, [(l, *v) for v in V], 16)); o = A[:, 1].argsort()[::-1]; print(f'LOD{l}: {len(A)} pictures, openings in screen pixels at {PX[l]} px: mean {A[:, 0].mean():.2f}, worst picture {A[:, 0].max():.1f}, largest patch {A[:, 1].max():.1f}; real holes (shut in on all sides): {(A[:, 2] > 0).sum()} pictures, largest {A[:, 2].max():.1f} px {[V[i] for i in A[:, 2].argsort()[::-1][:4]]}; outline patches over 2 px in {(A[:, 1] > 2).sum()} pictures', flush=True); sh = []
            print('   ', ', '.join(f'{V[i]} {A[i, 1]:.1f}' for i in o[:8]), flush=True)
            for i in o[:6]:
                k, f, az, el = V[i]; R, p = at(k, f); c = centre(p, k == 'Dead' or (k == 'Death' and f > 34)); sh.append(np.vstack([(enc(np.clip(picture(level(q, grey=True), [pose(x, R, p) for x in level(q, grey=True)], az, el, c, S, 500, 2)[0], 0, 1)) * 255).astype('u1') for q in ('0', l)]))
            Image.fromarray(np.hstack(sh)).save(O / f'holes_{l}.png')
