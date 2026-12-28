"""compose.py: the painted atlases -> work/tex/maps (m302_body_*, m302_head_*, m302_club_*). Settings in tune.json. Always from work/tex/repaint/paint_<set>.npz, never from an earlier result.
Colour, saturation and brightness are brought to the sprite's lit side per material; the detail is the painting's own. Red of the mask = cloth (cap, jersey), green = hair (beard, nape, brows)."""
import json, os, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import raster, sets
P = Path(__file__).resolve().parents[3]; WD = P / os.environ.get('WORKDIR', 'work/tex'); sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad
Image.MAX_IMAGE_PIXELS = None; OUT = WD / os.environ.get('MAPS', 'maps'); OUT.mkdir(exist_ok=True); T = json.loads(Path(os.environ.get('TUNE', P / 'scripts/claude/tex/tune.json')).read_text()); rig = np.load(WD / 'frozen/rig.npz'); names = sets.NAMES; L = np.array([.2126, .7152, .0722]); N = 2048; G = ndimage.gaussian_filter
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def noise3(p, mm, seed):
    """smooth noise in space, cells of mm millimetres, about -1..1"""
    r = G(np.random.default_rng(seed).normal(size=(64, 64, 64)), .8, mode='wrap'); r /= r.std() * 1.6; return np.clip(ndimage.map_coordinates(r, (p / (mm / 1000)).T % 64, order=1, mode='grid-wrap'), -1.2, 1.2)
def wide3(c, m, k, pos, sig):
    """mean colour round each texel of m over the texels k, in space and not in the picture: chart borders stay invisible"""
    lo = pos[m].min(0) - .03; h = .005; sh = np.ceil((pos[m].max(0) + .03 - lo) / h).astype(int); i = tuple(((pos[k] - lo) / h).astype(int).clip(0, sh - 1).T); blur = lambda w: G(np.bincount(np.ravel_multi_index(i, sh), w, minlength=sh.prod()).reshape(sh), sig / h); d = np.maximum(blur(np.ones(k.sum())), 1e-6); u = ((pos[m] - lo) / h - .5).T
    return np.stack([ndimage.map_coordinates(blur(c[k][:, j]) / d, u, order=1, mode='nearest') for j in range(3)], -1)
def felt_grain(c, k, pos, X):
    """brightness of the painted felt round its local mean, taken from the well seen side of the cap: the place of X turned 50 degrees forward round the head and 15 mm up"""
    from scipy.spatial import cKDTree
    c_ = pos[k].mean(0); a = np.radians(50) * np.where(X[:, 0] > 0, -1, 1); D = X - c_; Y = np.stack([D[:, 0] * np.cos(a) - D[:, 1] * np.sin(a), D[:, 0] * np.sin(a) + D[:, 1] * np.cos(a), D[:, 2] + .015], -1) + c_
    g = (c[k] @ L) / np.maximum(wide3(c, k, k, pos, .010) @ L, .01); return np.clip(g[cKDTree(pos[k]).query(Y, workers=4)[1]], .80, 1.35)
def eyes(col, pos, part):
    """round iris whatever the mesh's rim does: dull white, fibres, soft dark ring, pupil, one small light"""
    E = T['eye']; V, F, fm = rig['v'], rig['f'], rig['mat'].astype(str)
    for s in 'LR':
        i = names.index('Eye.' + s); k = rig['part'][F[:, 0]] == i; pu, ir = (V[np.unique(F[k & (fm == m)])] for m in ('pupil', 'iris')); c = (pu.min(0) + pu.max(0)) / 2; m = part == i; X = pos[m] - c; r = np.hypot(X[:, 0], X[:, 2]); a = np.arctan2(X[:, 2], X[:, 0]); ri = np.percentile(np.hypot(*(ir - c)[:, [0, 2]].T), 97); rp = np.percentile(np.hypot(*(pu - c)[:, [0, 2]].T), 90)
        fib = .86 + .10 * np.sin(a * 23 + 3 * np.sin(a * 5)) + .09 * np.sin(a * 41 + 1.3) + .22 * ss(rp, rp * 1.7, r) * (1 - ss(ri * .75, ri, r)); white, iris, ring = (np.array(E[x]) / 255 for x in ('white', 'iris', 'ring')); up = ss(-.1 * ri, .7 * ri, X[:, 2])
        q = iris[None] * fib[:, None] * (1 - .30 * up)[:, None]; t = (ss(.72 * ri, .95 * ri, r) * .85)[:, None]; q = q * (1 - t) + ring * t; vein = np.maximum(0, noise3(pos[m], 2.2, 5)) * ss(1.3 * ri, 2.3 * ri, r); w = white[None] * (1 - E['lid_shade'] * up - .25 * ss(2 * ri, 3 * ri, np.abs(X[:, 0])))[:, None] * (1 - vein[:, None] * [.05, .30, .30]); t = ss(ri * .90, ri * 1.12, r)[:, None]; q = q * (1 - t) + w * t; t = (1 - ss(rp * .82, rp * 1.12, r))[:, None]; q = q * (1 - t) + np.array([.035, .028, .025]) * t
        h = np.exp(-((X[:, 0] + .36 * ri) ** 2 + (X[:, 2] - .38 * ri) ** 2) / (.17 * ri) ** 2)[:, None] * E['light']; col[m] = q * (1 - h) + np.array([.86, .86, .88]) * h; print('eye', s, 'iris mm', round(ri * 1000, 2), 'pupil', round(rp * 1000, 2))
def combed(q, face, X):
    """every lock laid straight: the way from its own middle line, widened where it runs to a point, so that streaks along the third axis follow the lock"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    f = q['f']; _, w = np.unique(np.round(q['v'] * 1e5).astype(int), axis=0, return_inverse=True); w = w.ravel(); c = connected_components(coo_matrix((np.ones(f.size), (w[f].ravel(), w[np.roll(f, 1, 1)].ravel())), shape=(w.max() + 1,) * 2), directed=False)[1][w[f[:, 0]]][face]; Y = X.copy()
    for j in np.unique(c):
        m = c == j; x = X[m]; z = x[:, 2]; b = np.linspace(z.min(), z.max() + 1e-6, max(4, int((z.max() - z.min()) / .012))); n = np.digitize(z, b) - 1; cnt = np.maximum(np.bincount(n, minlength=len(b) - 1), 1)[:len(b) - 1]; ce = np.stack([np.bincount(n, x[:, a], minlength=len(b) - 1)[:len(b) - 1] / cnt for a in (0, 1)], -1); mid = (b[1:] + b[:-1]) / 2; C = np.stack([np.interp(z, mid, ce[:, a]) for a in (0, 1)], -1); d = x[:, :2] - C; rad = np.bincount(n, np.hypot(*d.T), minlength=len(b) - 1)[:len(b) - 1] / cnt; rr = np.interp(z, mid, rad); Y[m, :2] = d * (np.percentile(rad, 85) / np.maximum(rr, .15 * rad.max()))[:, None] + .031 * j; Y[m, 2] = z + .07 * j
    return Y
def beard_line(col, pos, pn, own, st, is_, tint, lin):
    """the short hairs the painter let grow out of the cheek and round the brows (the brown zone of matcol.py): how much hair each texel holds, from its darkness against the skin beside it; hair takes the tone of the beard or the brows and goes into the mask, so that it follows the looks. Away from the zone the skin round the brows loses stray brown hairs"""
    from scipy.spatial import cKDTree
    sk = own & (pn == 'Skin') & is_('skin'); zone = G((tint > .02).astype('f4'), 4) * sk; Z = sk & (zone > .02); ref = np.median(col[sk & (zone < .01) & (pos[..., 1] < -.04)] @ L); h = np.zeros((N, N), 'f4'); c = col[Z]; l = c @ L; bd = np.median(col[own & (pn == 'Beard') & st], 0); br = np.median(col[own & (pn == 'Brow') & st], 0); lo = bd @ L
    a = np.clip((.80 * ref - l) / (.80 * ref - 1.15 * lo), 0, 1) * np.clip(zone[Z] * 1.6, 0, 1); X = pos[Z]; up = (X[:, 2] > 1.135)[:, None]; tone = np.where(up, br, bd)
    B = own & np.isin(pn, ('Beard', 'Tache')) & ~lin & (pos[..., 2] > 1.05); d = cKDTree(pos[B][::3]).query(X, workers=4)[0]; rag = .5 + .5 * noise3(X * [1, 1, .22], 1.6, 21); near_ = (1 - ss(.0012, .0045 + .0085 * rag, d)) * ~up[:, 0] * (X[:, 2] > 1.072); a = np.maximum(a, near_)      # next to the modelled beard the hairs close up and reach its tone: tufts of uneven length, no line
    lh = np.clip(l, .75 * lo, 1.7 * lo) * (1 - .7 * near_) + .7 * near_ * lo * np.clip(l / np.maximum(G(np.where(sk, col @ L, 0), 5)[Z] / np.maximum(G(sk.astype('f4'), 5)[Z], .05), .02), .75, 1.35); hair = tone / (tone @ L)[:, None] * lh[:, None]; col[Z] = c * (1 - a[:, None]) + hair * a[:, None]; h[Z] = a; print('hairs on the skin, texels', int((a > .3).sum()), 'of the zone', int(Z.sum()))
    Q = pos[own & (pn == 'Brow') & st][::5]; X = pos[sk]; d = cKDTree(Q).query(X, distance_upper_bound=.030, workers=4)[0]; c = col[sk]; n = np.isfinite(d); r0 = np.median(c[n & (d > .018)], 0); warm = c[:, 2] / np.maximum(c[:, 0], .02) / (r0[2] / r0[0]); bad = n & (warm < .72) & (zone[sk] < .02) & (np.abs(X[:, 0]) > .056) & (X[:, 2] > 1.13); k = np.zeros((N, N), bool); k[sk] = bad; k = ndimage.binary_dilation(k, iterations=3) & sk & (zone < .02); g = np.zeros((N, N), bool); g[sk] = n & (warm > .9) & (zone[sk] < .02); g &= ~k
    if k.any() and g.any(): D, i = cKDTree(pos[g]).query(pos[k], k=24, workers=4); w = 1 / (D + .003) ** 2; al = np.clip(G(k.astype('f4'), 2)[k] * 1.6, 0, 1)[:, None]; col[k] = col[k] * (1 - al) + al * (col[g][i] * w[..., None]).sum(1) / w.sum(1)[:, None]
    print('stray brow hairs taken off the skin', int(k.sum())); return h
def rib_source(pos, nor, own, fam, best):
    """for every texel of the shirt piece in the armhole the texel of the painted sleeve whose ribs it goes on with: seen from the side the sleeve's ribs simply continue past its front and back edge, at the same height"""
    from scipy.spatial import cKDTree
    y = own & (fam == 'Yoke'); dst = np.nonzero(y); src = [np.zeros(len(dst[0]), int), np.zeros(len(dst[0]), int)]; R_ = .068; lo, hi = .80, .925
    for s in (-1, 1):
        k = own & (fam == 'Sleeve') & (pos[..., 0] * s > 0) & (best > .5) & (pos[..., 2] > lo - .01) & (pos[..., 2] < hi + .01); i = np.nonzero(k); X, n = pos[k], nor[k]; a = np.arctan2(n[:, 0] * s, -n[:, 1]); a = np.where(a < -np.pi / 2, a + 2 * np.pi, a); mid = (np.percentile(-X[:, 1], 1) + np.percentile(-X[:, 1], 99)) / 2; t = cKDTree(np.c_[a * R_, X[:, 2]])
        m = pos[dst][:, 0] * s > 0; Y = pos[dst][m]; d = -Y[:, 1] - mid; b = np.where(d > 0, np.abs(d - R_) / R_, np.pi - np.abs(d + R_) / R_); h = Y[:, 2]; h = np.where(h > hi, 2 * hi - h, h); h = np.where(h < lo, 2 * lo - h, h); j = t.query(np.c_[b * R_, h], workers=4)[1]; src[0][m], src[1][m] = i[0][j], i[1][j]
    return dst, tuple(src)
def frames_(R, nor, i):
    """surface frame (across, up, out) and the texture's own axes at the texels i"""
    n = nor[i]; up = np.array([0, 0, 1.]) - n * n[:, 2:]; up /= np.maximum(np.linalg.norm(up, axis=1, keepdims=True), 1e-6); T_ = R['dx'][i]; T_ = T_ - n * (T_ * n).sum(1, keepdims=True); T_ /= np.maximum(np.linalg.norm(T_, axis=1, keepdims=True), 1e-9); B_ = -R['dy'][i]; B_ = B_ - n * (B_ * n).sum(1, keepdims=True) - T_ * (B_ * T_).sum(1, keepdims=True); B_ /= np.maximum(np.linalg.norm(B_, axis=1, keepdims=True), 1e-9); return np.stack([np.cross(up, n), up, n], 1), np.stack([T_, B_, n], 1)
for which, stem, S in (('Body', 'm302_body', 2048), ('Head', 'm302_head', 1024), ('Club', 'm302_club', 1024)):
    if os.environ.get('ONLY', which) != which: continue
    q = np.load(WD / f'frozen/geo_{which}.npz'); R = raster.load(which, N); part, pos, nor = R['part'], R['pos'], R['nor']; own = part >= 0; near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); part, pos, nor = part[near], pos[near], nor[near]; z = np.load(WD / f'repaint/paint_{which}.npz'); col, h, mat, lin, best, dist = z['col'].copy(), z['h'].copy(), z['mat'][near], z['lin'][near], z['best'], z['dist'][near]; st = own & ~lin & (best > .35); mn = [str(x) for x in np.load(WD / f'{which}_mat.npz')['names']]
    ao = np.asarray(Image.open(WD / f'{which}_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255; pn = np.array(names)[part]; fam = np.array([n.split('.')[0] for n in names])[part]; is_ = lambda *n: np.isin(mat, [mn.index(x) for x in n if x in mn])
    orm = np.zeros((N, N, 3), 'f4'); orm[..., 1] = .95; relief = np.zeros((N, N), 'f4')
    if which == 'Head':                                    # broad patches of another tone are evened out; pores and veins stay; then the middle goes to the target
        m = own & (pn == 'Skin') & is_('skin'); k = m & st & (pos[..., 1] < -.02); b = wide3(col, m, k, pos, .02); md = np.median(col[k], 0); tint = np.load(WD / f'{which}_tint.npz')['tint'][near]; k = k & (tint < .02); col[m] *= np.clip((md / np.maximum(b, .05)) ** (T['skin']['even'] * (1 - np.clip(4 * tint[m], 0, 1)))[:, None], .7, 1.5); col[own & is_('skin')] *= np.array(T['skin']['target']) / 255 / np.median(col[k], 0); print('Skin median before', (md * 255).round())
    hairy = np.zeros((N, N), 'f4')
    if which == 'Head':                                    # single hairs along the locks, one texel wide: the paintings are twice as coarse as the atlas
        k = is_('hair') & np.isin(fam, ('Locks', 'Beard')); X = combed(q, R['face'][near][k], pos[k]); X[:, 0] += .0022 * noise3(X * [.25, .25, 1], 16, 43) + .0008 * noise3(X * [.4, .4, 1], 6, 44); f_ = .95 * noise3(X * [1, 1, .03], .75, 40) + .45 * noise3(X * [1, 1, .05], 1.3, 41);      # only the finest strands, waving and ending: broad or dead straight streaks read as wood
        c = col[k]; lm = (c @ L)[:, None]; md = np.median(lm); col[k] = c * (md / np.maximum(lm, .02)) ** (1 - T['paint_hair']) * (1 + T['hairs'] * f_)[:, None]; h[k] = (h[k] * (1 - .5 * T['hairs']) + .45 * T['hairs'] * f_).clip(-.5, .5)
    if which == 'Body':                                    # the cap beside its hanging tail: the side pictures end there on the edge of a triangle, the back picture goes on with another tone and a second stitch line; the local mean of the well seen felt instead, with a soft edge
        from scipy.spatial import cKDTree
        c_ = own & (fam == 'Cap') & (pos[..., 1] > 0) & (pos[..., 2] < 1.245); u = ndimage.binary_dilation(c_ & (z['best'] < np.where((pos[..., 1] > .055) & (pos[..., 1] < .112) & (np.abs(pos[..., 0]) < .078) & (pos[..., 2] < 1.20), 1.01, .8)), iterations=2) & c_; k = c_ & ~u; U_ = pos[u][::3]; dk = cKDTree(U_).query(pos[k], workers=4)[0]; y, x = np.nonzero(k); ed = dk < .012; src = ~ed & (dk < .08) & (z['best'][k] > .95); y1, x1 = np.r_[np.nonzero(u)[0], y[ed]], np.r_[np.nonzero(u)[1], x[ed]]; al = np.r_[np.ones(int(u.sum())), 1 - ss(0, .012, dk[ed])][:, None]
        al *= (ss(.0, .035, pos[y1, x1][:, 1]) * (1 - ss(1.200, 1.242, pos[y1, x1][:, 2])))[:, None]; Q, Cq = pos[y[src], x[src]][::5], col[y[src], x[src]][::5]; X = pos[y1, x1]; d, i_ = cKDTree(Q).query(X, k=200, workers=4); w_ = 1 / (d + .006) ** 2; fill = (Cq[i_] * w_[..., None]).sum(1) / w_.sum(1)[:, None] * felt_grain(col, own & (fam == 'Cap') & (z['best'] > .95), pos, X)[:, None]; col[y1, x1] = col[y1, x1] * (1 - al) + fill * al; h[y1, x1] *= 1 - al[:, 0]; print('cap beside the tail', int(u.sum()), 'texels, edge', int(ed.sum()), 'from', int(src.sum()))
    for i, n in enumerate(mn):
        m = mat == i; t = {**T['mats']['default'], **T['mats'].get(n, {})}
        if not (m & own).any() or n in ('pupil', 'iris', 'eye', 'dark'): continue
        grp = [(m & (fam == f), T['families'].get(n, {}).get(f, t.get('target'))) for f in np.unique(fam[m & own])]
        for g, target in grp:
            if not (g & own).any(): continue
            sg = g & st if (g & st).sum() > 300 else (m & st if (m & st).sum() > 300 else g & own)      # the middle is that of the surface one sees
            if t['even']: k = g & own if n == 'felt' else sg; b = wide3(col, g, k, pos, t.get('wide', .03)); md = np.median(col[k], 0); col[g] *= np.clip((md / np.maximum(b, .02)) ** t['even'], .6, 1.7)
            if t.get('crisp'): b = np.maximum(wide3(col, g, g & own if n == 'felt' else sg, pos, .006) @ L, .02); lm = np.maximum(col[g] @ L, .01); col[g] *= np.clip((lm / b) ** (t['crisp'] - 1), .5, 1.8)[:, None]      # the painting's own single hairs and fibres clearer against their local mean
            c = col[g]; lum = c @ L; tone = np.median(col[sg] / np.maximum(col[sg] @ L, .01)[:, None], 0); c = c * (1 - t.get('hue', 0)) + t.get('hue', 0) * lum[:, None] * tone; c = lum[:, None] + t['sat'] * (c - lum[:, None]); c = c * ((np.array(target) / 255 / np.maximum(np.median(c[sg[g]], 0), .02)) if target else 1.); lum = c @ L; mid = np.median(lum[sg[g]])
            new = np.where(lum > mid, mid + (lum - mid) * t.get('high', t['contrast']), mid * (np.maximum(lum, 1e-4) / mid) ** t['contrast']); new = np.where(new > .84, .84 + (new - .84) * .35, new); c = c * (new / np.maximum(lum, 1e-4))[:, None]
            col[g] = c * (1 - t['ao'] * (1 - ao[g]))[:, None]
        orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .35 * h[m], .12, 1), np.zeros(m.sum())]; relief[m] = t['relief']
        k = lin & m; f_ = ss(.010, .060, dist)[k][:, None]; col[k] *= 1 - (1 - T['lining']) * f_; orm[k] = orm[k] * (1 - f_) + np.array([.02, .95, 0]) * f_      # never-seen faces: the same stuff, darker the farther they lie from the seen surface, no edge
    if which == 'Club':                                    # the end of the club, seen by no picture from the front, came out grey: it takes the colour of the bark, a little darker, and keeps its drawing
        w_ = is_('wood') & own; c = col[w_]; l_ = c @ L; sat = 1 - c.min(1) / np.maximum(c.max(1), .02); ref = np.median(c[st[w_]], 0); s0 = np.median(sat[st[w_]]); g_ = np.zeros((N, N), 'f4'); g_[w_] = 1 - ss(.55 * s0, .9 * s0, sat); g_ = np.maximum(G(g_, 2), g_ * .8)[w_][:, None]; m_ = np.median(l_[st[w_]]); l2 = np.where(l_ > m_ * .8, m_ * .8 + (l_ - m_ * .8) * .45, l_); col[w_] = c * (1 - g_) + g_ * l2[:, None] * ref / (ref @ L); print('club end recoloured, share', round(float((g_ > .5).mean()), 3))
    if which == 'Club':                                    # the cut end of the haft: four pictures met there in a maze; the grain of the painted haft runs straight across it
        from scipy.spatial import cKDTree
        k = own & (pos[..., 2] < -.035) & (pos[..., 2] > -.068) & ((nor[..., 2] < -.35) | (pos[..., 2] < -.058)); q_ = own & (pos[..., 2] > -.045) & (pos[..., 2] < .06) & (np.abs(nor[..., 2]) < .4) & (z['best'] > .6); X, n = pos[q_], nor[q_]; A = np.arctan2(n[:, 0], -n[:, 1]); i = cKDTree(np.c_[A * .024, X[:, 2]]).query(np.c_[pos[k][:, 0], pos[k][:, 1] + .006], workers=4)[1]; al = ss(.35, .7, -nor[k][:, 2])[:, None]; col[k] = col[k] * (1 - al) + .92 * col[q_][i] * al; h[k] = h[k] * (1 - al[:, 0]) + h[q_][i] * al[:, 0]; end_ = k; print('end of the haft', int(k.sum()), 'texels')
    y_ = own & (fam == 'Yoke')
    if y_.any(): rs = rib_source(pos, nor, own, fam, z['best']); col[rs[0]] = col[rs[1]]; h[rs[0]] = h[rs[1]]; print('ribs in the armhole', len(rs[0][0]), 'texels')
    if y_.any(): b = np.maximum(wide3(col, y_, y_, pos, .012) @ L, .02); col[y_] *= np.clip(T['yoke'] * np.median(b) / b, .4, 1.8)[:, None]      # the piece of shirt under the wool of the armhole: one even tone, hardly darker than the sleeve (a deep shade read as a hollow under a plugged-on arm)
    if which == 'Head': hairy = beard_line(col, pos, pn, own, st, is_, tint, lin)
    if which == 'Head':
        e = np.char.startswith(pn, 'Eye'); eyes(col, pos, part); orm[e] = [.5, .28, 0]; relief[e] = 0; k = is_('dark') & ~e; col[k] = np.array([.085, .040, .032]); orm[k] = [.02, .95, 0]; relief[k] = 0
    nb = np.asarray(Image.open(WD / f'{which}_normal.png').convert('RGB').resize((N, N), Image.LANCZOS), 'f4') / 127.5 - 1; nb[lin & (dist > .03)] = [0, 0, 1]
    for n_ in ('Bracer', 'Belt'):                          # the detailed bracer is a polygon: its flat facets shone as stripes; only stitches and rims stay
        k = own & (fam == n_)
        if k.any(): w_ = np.maximum(G(k.astype('f4'), 9), 1e-3); nb[..., 0][k] -= (G(nb[..., 0] * k, 9) / w_)[k]; nb[..., 1][k] -= (G(nb[..., 1] * k, 9) / w_)[k]
    k = own & (fam == 'Vest')                              # the vest's detailed mesh gives its soft folds; its fine computed grain read as cloth, the grain is the painting's
    if k.any():
        w_ = np.maximum(G(k.astype('f4'), 7), 1e-3)
        for c_ in (0, 1): nb[..., c_][k] = (G(nb[..., c_] * k, 7) / w_)[k]
    if which == 'Club': nb[end_, :2] *= .15
    for n_, k_ in T['bake'].items(): nb[fam == n_, :2] *= k_      # the bumps of the moustache's detailed mesh read as rope: mostly the painting's hairs there
    if which == 'Head':                                    # the back of the ears: a seam runs across it and the bumps of its two sides do not agree; the smooth normals are enough there
        tg = np.load(P / 'work/claude/shape.npz', allow_pickle=True)['tags'].astype(str); f_ear = (tg[q['ri'][:, 0]] == 'ear') & (np.cross(q['v'][q['f'][:, 1]] - q['v'][q['f'][:, 0]], q['v'][q['f'][:, 2]] - q['v'][q['f'][:, 0]])[:, 1] > 0); k = f_ear[R['face'][near]]; nb[k] = [0, 0, 1]; h[k] = 0
    bad = np.linalg.norm(nb, axis=2) < .5; nb[bad] = [0, 0, 1]; hh = G(h, .7); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6)
    if which == 'Head': nb[e] = [0, 0, 1]
    if y_.any():                                            # and the relief of those ribs, turned into the piece's own frame
        A_, a_ = frames_(R, nor, rs[1]); B_, b_ = frames_(R, nor, rs[0]); v_ = np.einsum('nij,ni->nj', a_, nb[rs[1]]); v_ = np.einsum('nij,nj->ni', A_, v_); v_ = np.einsum('nij,ni->nj', B_, v_); v_ = np.einsum('nij,nj->ni', b_, v_); nb[rs[0]] = v_ / np.maximum(np.linalg.norm(v_, axis=1, keepdims=True), 1e-6)
    mask = np.zeros((N, N, 4), 'f4'); mask[..., 0] = is_('felt', 'knit'); mask[..., 1] = np.maximum(is_('hair'), hairy)
    print(which, 'empty normals', int((bad & own).sum())); cov = coverage(q['uv'] * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(im.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / f)
    save(col, f'{stem}_base.png'); save(nb * .5 + .5, f'{stem}_normal.png', 1024); save(orm, f'{stem}_orm.png', 1024 if S == 2048 else 512)
    if which != 'Club': save(mask, f'{stem}_mask.png', 1024); np.savez_compressed(OUT / f'lum_{which}.npz', cloth=(np.clip(col[st & is_('felt', 'knit')], 0, 1)[::7]).astype('f4'), hair=(np.clip(col[st & is_('hair')], 0, 1)[::7]).astype('f4'))
    for i, n in enumerate(mn):
        m = (mat == i) & st
        if m.any(): c = col[m]; mx = c.max(1); l_ = c @ L; print(f'{which} {n:8s} luma {l_.mean():.3f} sd {l_.std():.3f} p5 {np.percentile(l_, 5):.2f} p95 {np.percentile(l_, 95):.2f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} median {(np.median(c, 0) * 255).round().astype(int).tolist()}')
