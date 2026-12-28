"""tx_merge.py [Head Body Club]: the projected sets -> one picture per sheet (work/paint/paint_<sheet>.npz: idx, col, best, mat, ao). Texels that no picture shows take the seen colour of their own material and part nearest in space,
with that material's grain; insides of the cloth stay empty here (tx_maps.py paints them)."""
from tx_sets import *
def at(name, s):
    """material, occlusion and normal of the bake (twice the size) for the texels of the final sheet"""
    b = np.load(F2 / f'bake_{name}.npz')
    if name != 'Body': return b['mat'], b['ao']          # baked at the working size
    big = Sheet(name, s.S * 2); m = big.image(b['mat'])[1::2, 1::2]; ao = big.image(b['ao']); ao = ao.reshape(s.S, 2, s.S, 2).mean((1, 3)); m = m[s.y, s.x]; m[np.isin(s.part, ('Shins', 'Ribs', 'Stump splinters')) & (m == 3)] = 4; m[(s.part == 'Tendons') & (m == 3)] = 1; return m, ao[s.y, s.x]
FAM = lambda p: np.where(np.char.find(p.astype(str), 'Digit') >= 0, 'Hand', np.where(np.isin(p, ('Palm', 'Thumb')), 'Hand', np.where(np.isin(p, ('L toes', 'R toes', 'L foot', 'R foot', 'L heel', 'R heel')), 'Foot', np.where(np.isin(p, LEG), 'Trousers', np.where(np.isin(p, ('Knee', 'Shreds', 'Ankle')), 'Flesh', p.astype(str))))))
SKIN = ('face', 'torso', 'neck', 'arms', 'hand', 'feet', 'club')
def wide(X, c, w, P_, sig=.022):
    """mean colour of the points X round the points P_"""
    d, i = cKDTree(X).query(P_, k=60, distance_upper_bound=3 * sig, workers=8); ok = np.isfinite(d); i = np.where(ok, i, 0); g = np.exp(-(np.where(ok, d, 9) / sig) ** 2) * w[i] + 1e-12; return (c[i] * g[..., None]).sum(1) / g.sum(1)[:, None]
def join():
    """One skin over all pictures: every set of the skin first gets the torso's middle tone, then the rest of the step at each border is halved from both sides and fades out over 90 mm. -> work/paint/tone_<set>.npz"""
    D = {}
    for n in SKIN[:-1]:
        S = SETS[n]; s = Sheet(S['sheet'], 2048); mat = at(S['sheet'], s)[0]; w = np.load(PT / f'proj_{n}.npz'); k = (mat[w['idx']] == 3) & (w['best'] > .4); c = w['C'][k].astype(float); X = s.p[w['idx'][k]]; ok = c @ L > .16; r = np.random.default_rng(1).permutation(np.flatnonzero(ok))[:60000]; D[n] = (X[r], c[r], w['best'][k][r])
    ref = np.median(D['torso'][1], 0); g = {n: ref / np.median(D[n][1], 0) for n in D}; g['feet'] = g['feet'] * .92; D = {n: (X, c * g[n], b) for n, (X, c, b) in D.items()}; out = {}
    for n in D:
        P_, V_ = [], []
        for m in D:
            if m == n: continue
            d = cKDTree(D[m][0]).query(D[n][0], distance_upper_bound=.014)[0]; q = D[n][0][np.isfinite(d)]
            if len(q) < 40: continue
            q = q[::max(1, len(q) // 1500)]; P_.append(q); V_.append(.5 * np.log(np.maximum(wide(*D[m], q), .02) / np.maximum(wide(*D[n], q), .02))); print(f'  border {n}-{m}: step {np.exp(2 * V_[-1]).mean(0).round(2).tolist()}', flush=True)
        out[n] = (g[n], np.vstack(P_) if P_ else np.zeros((1, 3)), np.vstack(V_) if V_ else np.zeros((1, 3)))
    out['club'] = (ref / np.median((lambda w, s, m: w['C'][(m[w['idx']] == 3) & (w['best'] > .5)])(np.load(PT / 'proj_club.npz'), *(lambda s: (s, at('Club', s)[0]))(Sheet('Club', 2048))), 0), np.zeros((1, 3)), np.zeros((1, 3))); POOL.extend([np.vstack([D[n][0] for n in D if n not in ('hand', 'feet')]), np.vstack([D[n][1] for n in D if n not in ('hand', 'feet')])]); return out
POOL = []
def run(name):
    s = Sheet(name, dict(Body=2048, Head=2048, Club=2048)[name]); mat, ao = at(name, s); col = np.zeros((len(s.i), 3), 'f4'); best = np.zeros(len(s.i), 'f4'); own = ~s.lin; fam = FAM(s.part)
    for n, S in SETS.items():
        if S['sheet'] != name or BEFORE and n == 'neck': continue
        w = np.load(PT / f'proj_{n}.npz'); k = (w['best'] > best[w['idx']] + .15 * (n == 'blind')) & ((best[w['idx']] < .30) | (n != 'neck')); k &= (n != 'blind') | (mat[w['idx']] == 3); j = w['idx'][k]; c = w['C'][k].astype(float)          # the painter's weave on small swatches is far too coarse: cloth no picture shows takes the grain of its neighbours
        if n == 'blind':                # its skin and cloth on the middle tones of the trunk and of the seat, nothing of its own
            for mt_, r_ in ((3, 'torso'), (5, 'seat')):
                o = np.load(PT / f'proj_{r_}.npz'); a, b = (mat[o['idx']] == mt_) & (o['best'] > .5), mat[j] == mt_
                if b.any(): c[b] *= np.median(o['C'][a], 0) * (TONE['torso'][0] if mt_ == 3 else 1) / np.maximum(np.median(c[b], 0), .02)
        if n in SKIN:
            g, q, v = TONE[n] if not BEFORE else (np.ones(3), np.zeros((1, 3)), np.zeros((1, 3))); sk = mat[j] == 3; X = s.p[j[sk]]; d, i = cKDTree(q).query(X, k=min(12, len(q)), workers=8); d, i = d.reshape(len(X), -1), i.reshape(len(X), -1); f = 1 / (d + .003) ** 2; c[sk] *= g * np.exp((v[i] * f[..., None]).sum(1) / f.sum(1)[:, None] * ss(.09, .0, d[:, 0])[:, None])
        col[j] = c; best[j] = w['best'][k]
    if name == 'Club': k = (mat == 3) & (s.part != 'Elbow'); d = cKDTree(s.p[k & (ao < .45)]).query(s.p, distance_upper_bound=.009)[0]; q = k & np.isfinite(d) & (s.p[:, 1] > .03) & (s.p[:, 1] < .17); best[q] = 0; ao[q] = np.maximum(ao[q], .85); print('  wrist of the loose hand, texels made anew', q.sum())          # two detailed meshes overlap there: black shading in the render, painted as a mark
    r_ = col[:, 0] / np.maximum(col[:, 1], .02); bad_ = (np.isin(mat, (0, 2)) & (r_ < 1.45) & (col.max(1) > .22)) | (np.isin(mat, (1, 4, 6)) & (r_ > 1.75)); print(f'{name}: colour of the neighbour material on {bad_.sum()} texels, taken from their own kind instead'); best[bad_ & (s.part != 'Skull')] = 0
    uf, fi = np.unique(fam, return_inverse=True); key = mat.astype(int) * 100 + fi
    for q in np.unique(key[own]):
        m = own & (key == q); seen = best > .30; src = m & seen; bad = m & ~seen; mt = q // 100
        if src.sum() < 300: src = own & seen & (mat == mt)
        if src.sum() < 50: src = own & seen & np.isin(mat, dict([(2, (0, 2)), (7, (0, 2)), (0, (0, 2)), (4, (4, 1))]).get(mt, (mt,)))
        if not bad.any() or src.sum() < 20: continue
        st = max(1, src.sum() // 150000); si = np.flatnonzero(src)[::st]; SP, SC = s.p[si], col[si]; 
        if mt == 3 and name != 'Club' and uf[q % 100] in ('Skull', 'Torso'): SP, SC = np.vstack([SP, POOL[0]]), np.vstack([SC, POOL[1]])      # the neck is split over two sheets
        d, i = cKDTree(SP).query(s.p[bad], k=24, workers=8); w = 1 / (d + .004) ** 2; c = (SC[i] * w[..., None]).sum(1) / w.sum(1)[:, None]; r = np.random.default_rng(int(q)); near = SC[i[:, 0]] @ L; lo = np.maximum(c @ L, .02); c = c * np.clip(near / lo, .7, 1.4)[:, None] ** .8; t = ss(.05, .30, best[bad])[:, None]; col[bad] = c * (1 - t) + col[bad] * t
        if bad.sum() / m.sum() > .1: print(f'  {uf[q % 100]:16s} {MAT[mt]:7s} {m.sum():7d} texels, filled {bad.sum() / m.sum():.2f}', flush=True)
    im = s.image(col); im[s.y[s.lin], s.x[s.lin]] = .1; Image.fromarray((im * 255).clip(0, 255).astype('u1')).save(PT / f"paint_{name}{'_before' * BEFORE}.png"); np.savez(PT / f"paint_{name}{'_before' * BEFORE}.npz", col=col, best=best, mat=mat, ao=ao); print(name, 'seen well', round(float((best[own] > .5).mean()), 3), flush=True)
if __name__ == '__main__':
    TONE = join()
    for n in sys.argv[1:] or ['Head', 'Club', 'Body']: run(n)
