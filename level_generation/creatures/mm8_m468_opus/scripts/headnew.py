"""headnew.py: ears and expression in the game model (28 Dec). Starts from work/tmp/r4/before (state before this order) and writes work/frozen/rig.npz, geo_Head.npz, work/repaint/paint_Head.npz and work/Head_mat.npz: old leaf ears out, earlow.py's ears in (in the freed triangle slots, the rest at the end, so the numbers of the body stay), broad forms of folds.py (knot between the brows, cheeks, nose wings) in the vertices, new UV charts in the freed room of the atlas (the black inside of the mouth gets smaller), paint moved with it. All other UVs stay."""
import json, sys
from geo import *
from scipy import ndimage, sparse; from scipy.sparse.linalg import splu; from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
import earlow, folds, raster
O = P / 'work/tmp/r4/before/work'; N = 1024; CROWN = -.115      # behind this and on top the skull gets its own chart with fewer texels
def arap(X, f, uv, it=300):
    """flat layout of a sheet with as little stretch as it gets, from the start uv"""
    n = len(X); e1, e2 = X[f[:, 1]] - X[f[:, 0]], X[f[:, 2]] - X[f[:, 0]]; l = np.linalg.norm(e1, axis=1); a = e1 / l[:, None]; x2 = (e2 * a).sum(1); y2 = np.linalg.norm(e2 - x2[:, None] * a, axis=1); L = np.stack([np.zeros((len(f), 2)), np.c_[l, 0 * l], np.c_[x2, y2]], 1); I, J, C = [], [], []
    ct = np.empty((len(f), 3))
    for k in range(3): p, q, r = L[:, k], L[:, (k + 1) % 3], L[:, (k + 2) % 3]; u, v = p - r, q - r; ct[:, k] = np.maximum((u * v).sum(1) / np.maximum(np.abs(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]), 1e-12), .05)
    for k in range(3): i, j = f[:, k], f[:, (k + 1) % 3]; I += [i, j, i, j]; J += [i, j, j, i]; C += [ct[:, k], ct[:, k], -ct[:, k], -ct[:, k]]
    A = sparse.csc_matrix((np.concatenate(C), (np.concatenate(I), np.concatenate(J))), (n, n)) + sparse.eye(n) * 1e-9; S = splu(A.tocsc())
    for _ in range(it):
        U = uv[f]; M = np.zeros((len(f), 2, 2))
        for k in range(3): k2 = (k + 1) % 3; M += ct[:, k, None, None] * np.einsum('fi,fj->fij', U[:, k] - U[:, k2], L[:, k] - L[:, k2])
        a_, b_ = M[:, 0, 0] + M[:, 1, 1], M[:, 1, 0] - M[:, 0, 1]; h = np.maximum(np.hypot(a_, b_), 1e-15); R = np.stack([np.stack([a_, -b_], 1), np.stack([b_, a_], 1)], 1) / h[:, None, None]; r = np.zeros((n, 2))
        for k in range(3): k2 = (k + 1) % 3; d = ct[:, k, None] * np.einsum('fij,fj->fi', R, L[:, k] - L[:, k2]); np.add.at(r, f[:, k], d); np.add.at(r, f[:, k2], -d)
        uv = S.solve(r + 1e-9 * uv)
    U = uv[f]; d = (U[:, 1, 0] - U[:, 0, 0]) * (U[:, 2, 1] - U[:, 0, 1]) - (U[:, 1, 1] - U[:, 0, 1]) * (U[:, 2, 0] - U[:, 0, 0]); return uv, d
def chart_ids(f, uv): k = np.unique(np.c_[f.ravel(), np.round(uv.reshape(-1, 2) * 8192)], axis=0, return_inverse=True)[1].ravel().reshape(-1, 3); n = k.max() + 1; return connected_components(sparse.coo_matrix((np.ones(len(f) * 2), (k[:, [0, 1]].ravel(), k[:, [1, 2]].ravel())), shape=(n, n)), False)[1][k[:, 0]]
def cover_area(uv): a, b = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; return np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0])
def cover(uv, N, grow=0):
    m = np.zeros((N, N), bool); p = uv * [1, -1] * N + [0, N]
    for _, r, c, _ in raster.tri_raster(p, N, N): m[r, c] = 1
    return ndimage.binary_dilation(m, iterations=grow) if grow else m
def pack(occ, pieces, first, gap=4):
    """pieces: list of (faces' uv in texels); by first, then size, every 10 degrees, the place that touches most; returns the placed uv in texels (row down) or None"""
    out = [None] * len(pieces); area_ = [np.abs(np.cross(np.c_[p[:, 1] - p[:, 0], np.zeros(len(p))], np.c_[p[:, 2] - p[:, 0], np.zeros(len(p))])[:, 2]).sum() for p in pieces]; occ = ndimage.binary_dilation(occ, iterations=gap).copy(); occ[:3] = occ[-3:] = 1; occ[:, :3] = occ[:, -3:] = 1
    for i in sorted(range(len(pieces)), key=lambda i: (first[i], -area_[i])):
        fo = np.fft.rfft2(occ.astype('f4'), (1536, 1536)); near = ndimage.distance_transform_edt(~occ); w = np.exp(-near / 6); w[occ] = 0; fw = np.fft.rfft2(w.astype('f4'), (1536, 1536)); best = None
        for a in np.radians(np.arange(0, 360, 10)):
            q = pieces[i] @ np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); q = q - q.reshape(-1, 2).min(0) + 1; h = np.ceil(q.reshape(-1, 2).max(0) + 2).astype(int)
            if max(h) > 900: continue
            m = np.zeros((h[1], h[0]), bool)
            for _, r, c, _ in raster.tri_raster(q, h[1], h[0]): m[r, c] = 1
            fm = np.conj(np.fft.rfft2(m.astype('f4'), (1536, 1536))); hit = np.fft.irfft2(fo * fm, (1536, 1536))[:N - h[1], :N - h[0]]; ok = hit < .5
            if not ok.any(): continue
            s = np.where(ok, np.fft.irfft2(fw * fm, (1536, 1536))[:N - h[1], :N - h[0]], -1); j = np.unravel_index(s.argmax(), s.shape)
            if best is None or s[j] > best[0]: best = (s[j], q + [j[1], j[0]])
        if best is None: return None
        out[i] = best[1]; m = np.zeros((N, N), bool)
        for _, r, c, _ in raster.tri_raster(best[1], N, N): m[r, c] = 1
        occ |= ndimage.binary_dilation(m, iterations=gap)
    return out
if __name__ == '__main__':
    g = {k: v for k, v in np.load(O / 'frozen/rig.npz', allow_pickle=True).items()}; q = {k: v for k, v in np.load(O / 'frozen/geo_Head.npz').items()}; v, W, f = g['v'].copy(), g['w'], q['f'].copy(); lab = q['lab'].astype('U24'); head = lab == 'Head'; ouv = q['uv'].reshape(-1, 3, 2); on = q['n'].reshape(-1, 3, 3); fid = q['fid']; NV0 = len(v)
    MF = set(json.load(open(P / 'work/mouth_faces.json')))
    # broad forms in the vertices of the face (skin only, not the eyes, teeth or the mouth)
    use = np.unique(f[head]); use = use[(np.abs(v[use, 0]) < .075) & (v[use, 1] < -.13) & (v[use, 2] > 1.68)]; use = np.setdiff1d(use, np.unique(f[sorted(MF)])); vn = np.zeros_like(v); [np.add.at(vn, f[head][:, i], on[head][:, i]) for i in range(3)]; vn = un(vn + 1e-12); h = folds.field(v[use], [], broad=True)[0]; new = v.copy(); new[use] += vn[use] * h[:, None]; key = np.unique(np.round(v * 1e5).astype(int), axis=0, return_inverse=True)[1].ravel(); print('forms mm', round(h.min() * 1e3, 2), round(h.max() * 1e3, 2), 'vertices', int((np.abs(h) > 2e-4).sum()))
    for k in np.unique(key[use]):      # vertices in one place move together
        i = np.flatnonzero(key == k); j = i[np.isin(i, use)]
        if len(i) > 1: new[i] = v[i] + (new[j] - v[j]).mean(0) * (len(j) == len(i))
    v = new
    gone, nv, nt, near = earlow.swap(v, f, head, 0); assert not MF & set(np.flatnonzero(gone).tolist()); slot = np.flatnonzero(gone); extra = len(nt) - len(slot); assert extra >= 0
    # weights: the old ear's where the ear was, the ring's on the skull
    ov = np.unique(f[gone]); wn = W[ov[cKDTree(v[ov]).query(nv, k=1)[1]]]; V2 = np.vstack([v, nv]); W2 = np.vstack([W, wn]); part2 = np.r_[g['part'], np.full(len(nv), list(g['parts']).index('Skin'))]
    F2 = np.vstack([f, np.zeros((extra, 3), f.dtype)]); at = np.r_[slot, np.arange(len(f), len(f) + extra)]; F2[at] = nt; rf = np.vstack([g['f'], nt[len(slot):]]); fid2 = np.r_[fid, np.arange(len(g['f']), len(g['f']) + extra)]; rf[fid2[at]] = nt; g.update(v=V2, w=W2, part=part2, f=rf)
    lab2 = np.r_[lab, np.full(extra, 'Head', 'U24')]; inn2 = np.r_[q['inn'], np.zeros(extra, bool)]; inn2[at] = 0; isnew = np.zeros(len(F2), bool); isnew[at] = 1
    # normals: the ear smooth in itself, at the ring those of the skin round it
    fn = np.cross(V2[nt[:, 1]] - V2[nt[:, 0]], V2[nt[:, 2]] - V2[nt[:, 0]]); an = np.zeros((len(V2), 3)); [np.add.at(an, nt[:, i], fn) for i in range(3)]; an = un(an + 1e-15); kk = np.unique(np.round(V2 * 1e5).astype(int), axis=0, return_inverse=True)[1].ravel(); rn = np.zeros((kk.max() + 1, 3)); keep = head & ~gone; [np.add.at(rn, kk[f[keep][:, i]], on[keep][:, i]) for i in range(3)]; L = np.linalg.norm(rn, axis=1); r_ = np.setdiff1d(nt, np.arange(NV0, len(V2))); an[r_] = np.where(L[kk[r_], None] > 1e-6, rn[kk[r_]] / np.maximum(L[kk[r_], None], 1e-9), an[r_]); n2 = np.concatenate([on, np.zeros((extra, 3, 3))]); n2[at] = an[nt]
    # charts of the new faces: front of the ear with the cheek, back of the ear, skull behind it, per side
    uv2 = np.concatenate([ouv, np.zeros((extra, 3, 2))]); m_ = len(nt) // 2; pieces, who, dens, first = [], [], [], []
    for s, a in ((1, 0), (-1, m_)):
        t = nt[a:a + m_]; nx = np.cross(V2[t[:, 1]] - V2[t[:, 0]], V2[t[:, 2]] - V2[t[:, 0]])[:, 0] * s; cnt = earlow.COUNT[0 if s > 0 else 1]; b = np.cumsum((0,) + tuple(cnt)); assert b[-1] == m_
        ca = V2[t].mean(1)[:, 1:]; on_ = Poly(spline(np.vstack([earlow.ear.OUT, earlow.ear.OUT[:1]]), 300)).has(ca) | (np.arange(m_) >= b[1]); grp = [np.flatnonzero((np.arange(m_) < b[1]) & on_), np.arange(b[1], b[2]), np.flatnonzero((np.arange(m_) >= b[2]) | ~on_)]
        for j, de in enumerate((2.45, 1.0, 1.15)):
            i = a + grp[j]; u, tt = np.unique(nt[i], return_inverse=True); tt = tt.reshape(-1, 3); X = V2[u] * 1e3; st = X[:, 1:] * [s * (1 if j != 1 else -1), 1]; p, d = arap(X, tt, st.copy()); print('chart', s, 'front back round'.split()[j], len(i), 'flipped', int((d <= 0).sum()), 'area ratio %.2f' % (d.sum() / np.linalg.norm(np.cross(X[tt[:, 1]] - X[tt[:, 0]], X[tt[:, 2]] - X[tt[:, 0]]), axis=1).sum())); assert (d > 0).all(); pieces.append(p[tt] * [1, -1]); who.append(at[i]); dens.append(de); first.append(1 if j else 0)
    ch = chart_ids(f, ouv); black = [c for c in np.unique(ch[~gone]) if np.isin(np.flatnonzero(ch == c), sorted(MF)).mean() > .85 or (lab[ch == c] == 'Mouth').all()]; big = [c for c in black if cover(ouv[ch == c], N).sum() > 800]; small = np.zeros(len(f), bool)
    for c in big: i = np.flatnonzero(ch == c); small[i] = 1; pieces.append(ouv[i] * [1, -1] * N); who.append(i); dens.append(.58 if len(i) > 9 else .4); first.append(1)
    cr = np.flatnonzero((ch == np.bincount(ch, cover_area(ouv)).argmax()) & ~gone & ((v[f].mean(1)[:, 1] > CROWN) | (un(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]))[:, 2] > .64) & (v[f].mean(1)[:, 2] > 1.84))); lb = chart_ids(f[cr], ouv[cr]); print('crown', len(cr), 'pieces', np.bincount(lb).tolist())
    for c in np.unique(lb): i = cr[lb == c]; small[i] = 1; pieces.append(ouv[i] * [1, -1] * N); who.append(i); dens.append(.62); first.append(1)
    occ = cover(ouv[~gone & ~small], N); print('black charts made smaller', [(int(c), int((ch == c).sum())) for c in big], 'free', round(1 - occ.mean(), 3))
    for sc in (.9, .85, .8, .75, .7, .65, .6):
        r = pack(occ, [p * (d * (sc if d > 2 else 1)) for p, d in zip(pieces, dens)], first)
        print('  try', sc, bool(r), flush=True)
        if r: break
    print('density of the ears %.2f texels per mm' % (2.45 * sc))
    for i, p in zip(who, r): uv2[i] = (p * [1, -1] + [0, N]) / N
    q2 = dict(v=V2, f=F2, uv=uv2.reshape(q['uv'].shape[0] + extra, *q['uv'].shape[1:]), n=n2.reshape(len(F2), *q['n'].shape[1:]), lab=lab2, inn=inn2, fid=fid2); np.savez(P / 'work/frozen/rig.npz', **g); np.savez(P / 'work/frozen/geo_Head.npz', **q2); np.savez(P / 'work/tmp/r4/newfaces.npz', new=isnew, ear=np.isin(np.arange(len(F2)), np.concatenate([who[k] for k in (0, 1, 3, 4)])), inner=np.isin(np.arange(len(F2)), np.concatenate([who[k] for k in (0, 3)])), moved=np.isin(np.arange(len(F2)), np.concatenate(who)))
    # paint in the new layout: moved faces take theirs along; the new ones take the skin nearest in space (the ears that of the skull 7 cm higher, clean and lit), without the old ears (their rims were speckled); compose.py paints the ears
    PN = np.load(P / 'work/repaint/paint_Head_old.npz'); MN = np.load(P / 'work/Head_mat_old.npz'); H = 2048; A = {k: PN[k].copy() for k in PN.files}; mt = MN['mat'].copy(); pp = uv2 * [1, -1] * H + [0, H]
    ko = np.flatnonzero(head & ~np.isin(np.arange(len(f)), sorted(MF))); c = v[f[ko]].mean(1); leaf = (np.abs(c[:, 0]) > .0835) & (c[:, 1] > -.122) & (c[:, 1] < -.076) & (c[:, 2] > 1.722) & (c[:, 2] < 1.852); ko = ko[~leaf]; T = Tree(v, f[ko]); si = [str(x) for x in MN['names']].index('skin'); isear = np.load(P / 'work/tmp/r4/newfaces.npz')['ear']; sm = np.zeros(len(F2), bool); sm[np.concatenate(who)] = 1; done = np.zeros((H, H), bool)
    for i, r, c, b in raster.tri_raster(np.where(sm[:, None, None], pp, -9.), H, H):
        if isnew[i]: x = b @ V2[F2[i]]; x = x + (np.array([-.012 * np.sign(x[0, 0]), .008, .070]) if isear[i] else 0); _, tr, _, bc, _ = T.near(x); o = ouv[ko[tr]]; w = (o * bc[..., None]).sum(1); a = (w * [1, -1] + [0, 1]) * H - .5
        else: a = (b @ ouv[i]) * [1, -1] * H + [0, H] - .5
        j = np.clip(np.round(a).astype(int), 0, H - 1)
        for k in A: A[k][r, c] = PN[k][j[:, 1], j[:, 0]]
        mt[r, c] = si if isnew[i] else MN['mat'][j[:, 1], j[:, 0]]; done[r, c] = 1
    np.savez(P / 'work/repaint/paint_Head.npz', **A); np.savez(P / 'work/Head_mat.npz', mat=mt, names=MN['names']); print('rig', len(rf), 'triangles, head', len(F2), 'painted texels moved', int(done.sum()))
