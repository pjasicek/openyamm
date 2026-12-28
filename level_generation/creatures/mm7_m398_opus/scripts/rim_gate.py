"""rim_gate.py [clip ...]: does the cloth of the breeches ever show outside the breastplate? For every frame of every clip all cloth vertices are taken into the plate's own frame (B_Spine1) and measured against the
barrel of the plate (barrel.py) and the ring of the waist rim. out = a vertex above the middle of the rim that is not inside the steel, or a vertex in or outside the rim's tube; for rows that hang below the hip (bind height under
84 px) only an edge that runs through the steel counts, since a raised thigh may stand in front of the belly. top = how far the lowest vertex of the cloth's top edge stands above the lower edge of the rim (mm; below 0 its edge can be seen).
FAIL when anything is out. Env RIG, CLIPS."""
import os, sys
import motion; from motion import *
import barrel, skel
if os.environ.get('RIG'): g_ = dict(np.load(P / os.environ['RIG'])); V, W = g_['v'], g_['w']
U = skel.U; c = np.load(P / os.environ.get('CLIPS', 'work/clips.npz')); S1 = ix['B_Spine1']; PN = np.array(PARTS)[part]; bv = np.flatnonzero(PN == 'Breeches'); lv = V[PN == 'Rim.waist'].reshape(24, 6, 3).mean(1); T = 1.92
az = lambda v: np.arctan2(v[..., 0], -v[..., 1]); o = np.argsort(az(lv)); A_, Z_, R_ = az(lv)[o], lv[o, 2] / U, np.hypot(lv[o, 0], lv[o, 1]) / U; per = lambda y: (lambda a: np.interp(a, np.r_[A_ - 2 * math.pi, A_, A_ + 2 * math.pi], np.r_[y, y, y])); hr, rr = per(Z_), per(R_)
u, inv = np.unique(np.round(V[bv], 6), axis=0, return_inverse=True); F = FC[np.isin(PN[FC[:, 0]], ['Breeches'])]; m = np.full(len(V), -1); m[bv] = np.arange(len(bv)); E = np.unique(np.sort(np.concatenate([m[F][:, [0, 1]], m[F][:, [1, 2]], m[F][:, [2, 0]]]), 1), axis=0); B0 = V[bv] / U
ec = np.concatenate([m[F][:, [0, 1]], m[F][:, [1, 2]], m[F][:, [2, 0]]]); k_, n_ = np.unique(np.sort(ec, 1), axis=0, return_counts=True); bd = k_[n_ == 1]; TOP = np.unique(bd); TOP = TOP[B0[TOP, 2] > 98]; ROW = B0[:, 2] > 84
def measure(R, p):
    """-> px: out (n, vertices) how far outside (0 = fine), top (n,) lowest top-edge vertex over the rim's lower edge"""
    Q = np.einsum('nvj,nji->nvi', SK(R, p) - p[:, S1][:, None], (R[:, S1] @ BR[S1].T)) + Bp[S1]; q = Q / U; a = az(Q); r = np.hypot(q[..., 0], q[..., 1]); h, rm = hr(a), rr(a); d = barrel.body(q[..., 0], -q[..., 1], np.clip(q[..., 2] - skel.WAIST, -11, 49)); above = q[..., 2] > h; far = q[..., 2] > h + 34
    o1 = np.where(above & ROW & ~far, np.maximum(d + 1.0, 0), 0); tube = np.hypot(r - rm, q[..., 2] - h); o2 = np.where(ROW & (tube < T) & (r > rm - T * .75), T - tube, 0); o3 = np.where(ROW & (r > rm) & (np.abs(q[..., 2] - h) < T), np.maximum(o2, .5 * (r - rm)), 0) if 0 else o2
    out = np.maximum(o1, o3); i, j = E.T; cr = above[:, i] & above[:, j] & ~far[:, i] & ~far[:, j] & (d[:, i] * d[:, j] < 0) & (np.minimum(np.abs(d[:, i]), np.abs(d[:, j])) > .1); x = np.where(cr, np.minimum(np.abs(d[:, i]), np.abs(d[:, j])), 0)
    for e, y in ((i, x), (j, x)): np.maximum.at(out.T, e, y.T)
    return out, (q[:, TOP, 2] - (h[:, TOP] - T)).min(1), q, d
def SK(R, p): return skin(R, p, bv)
if __name__ == '__main__':
    motion.V, motion.W = V, W; bad = 0
    for k in sys.argv[1:] or sorted({x.split('|')[0] for x in c.files}):
        o_, t, q, d = measure(c[k + '|R'], c[k + '|p']); w = o_.max(1) * U * 1000; n = (o_ > .02).sum(1); f = np.flatnonzero(n); bad += len(f) > 0
        print(f"{'FAIL' if len(f) else 'ok  '} {k:9s} frames with cloth outside {len(f):2d} of {len(o_)}  worst {w.max():5.1f} mm at f{w.argmax()}, vertices {n.max():3d}  top edge over rim {t.min() * U * 1000:5.1f} mm at f{t.argmin()}", 'frames ' + ','.join(map(str, f[:40])) if len(f) else '')
    print('RIM', 'FAIL' if bad else 'PASS')
