"""shape_fix2.py <rig in> <rig out> [geo_Body in, out]: panel round 2, vertices and weights only (UVs, triangles, joints stay): 23 / 8 skin under the trousers moves with the cloth above it and lies at least CLEAR under it; 20 the same for skin well under the vest (without the swaying vest bones); 26 right wrist deeper in profile; 11 vest tips in front of the ivory loops and the belt. Corner normals of moved skin turn with the surface."""
import json, os, sys
from geo import *
import rt
a = sys.argv[1:]; z = dict(np.load(a[0])); r = rt.Rig(Path(a[0])); V0 = z['v'].astype(float); V = V0.copy(); F = z['f']; W0 = z['w'].astype(float); W = W0.copy(); ix, NM = r.ix, r.NM; PN = [str(x) for x in z['parts']]; PT = np.array(PN)[z['part']]; BA = np.array([x.split('.')[0] for x in PT]); B = z['pos']; pt = PT[F[:, 0]]
key = np.unique(np.round(V0 * 1e5).astype(int), axis=0, return_inverse=True)[1].ravel()
def border(f): e = np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]; _, i, c = np.unique(np.sort(key[e], 1), axis=0, return_index=True, return_counts=True); return e[i[c == 1]]
def to_edge(X, e):
    """distance of points from border edges"""
    p, q = V0[e[:, 0]], V0[e[:, 1]]; d = q - p; t = np.clip(((X[:, None] - p) * d).sum(-1) / ((d * d).sum(1) + 1e-12), 0, 1); return np.linalg.norm(X[:, None] - p - t[..., None] * d, axis=-1).min(1)
arm = W0[:, [i for i, n in enumerate(NM) if any(k in n for k in ('UpperArm', 'Forearm', 'Hand', 'Finger'))]].sum(1); sk = np.nonzero((BA == 'Skin') & (V0[:, 2] > .33) & (V0[:, 2] < 1.66))[0]; SF = F[(pt == 'Skin') & np.isin(F, sk).all(1)]
# ---- 26 right wrist, only in depth
e, w = B[ix['B_R_Forearm']], B[ix['B_R_Hand']]; ax = w - e; L_ = np.linalg.norm(ax); ax /= L_; own = W0[:, [i for i, n in enumerate(NM) if n.startswith(('B_R_Forearm', 'B_R_Hand'))]].sum(1); h = np.nonzero((BA == 'Skin') & (own > .6))[0]; CS = np.load(P / 'work/frozen/clips.npz'); XS = r.skin(CS['Standing|R'][:1], CS['Standing|p'][:1])[0]; ps = CS['Standing|p'][0]; as_ = un(ps[ix['B_R_Hand']] - ps[ix['B_R_Forearm']]); side_ = un(np.cross(as_, [1, 0, 0])); ring = h[np.abs((V0[h] - e) @ ax / L_ - .95) < .12]; u_, _, v_ = np.linalg.svd((V0[ring] - V0[ring].mean(0)).T @ (XS[ring] - XS[ring].mean(0))); Q_ = u_ @ np.diag([1, 1, np.sign(np.linalg.det(u_ @ v_))]) @ v_; fy = un(Q_ @ side_); fy = un(fy - ax * (fy @ ax));      # only the way that is depth in the profile of the stand
q = V0[h] - e; u = q @ ax / L_; V[h] += ((q - np.outer(q @ ax, ax)) @ fy * np.interp(u, [.70, .84, .94, 1.02, 1.10, 1.24], [0, .06, .13, .15, .11, 0]))[:, None] * fy; print('wrist moved at most mm', round(np.linalg.norm(V[h] - V0[h], axis=1).max() * 1e3, 1))
# ---- skin under cloth: weights of the cloth, then room
def under(cloth, clear, fade, zone, drop=()):
    cf = F[pt == cloth]; T = Tree(V0, cf); d, i, y, bw, n = T.near(V0[sk], .09); so = ((V0[sk] - y) * n).sum(1); ed = to_edge(y, border(cf)); cw = (W0[cf[i]] * bw[..., None]).sum(1)
    for k in drop: cw[:, ix[k]] = 0
    cw += W0[sk] * (1 - cw.sum(1, keepdims=True)).clip(0)      # what the cloth hangs on its own swaying bones, the skin keeps
    k = np.where((i >= 0) & (so < .012), 1., 0.) * zone(V0[sk], ed) * ss(.09, .06, d); W[sk] = W[sk] * (1 - k[:, None]) + cw * k[:, None]; print(cloth, 'skin points that take cloth weights', int((k > .5).sum()), 'of', len(sk), '| largest change', round(float((np.abs(W[sk] - W0[sk]).sum(1) / 2).max()), 2))
    fc = np.array(json.load(open(P / 'work/through_faces.json'))[cloth]); fc = np.union1d(fc, np.nonzero((pt == 'Skin') & np.isin(F, EDGE).any(1))[0]) if cloth == 'Trousers' else fc; fc = fc[(V0[F[fc]].mean(1)[:, 2] < 1.0) | (cloth == 'Vest')]; VS = V.copy(); BU = np.array([(p / 5, q / 5, 1 - p / 5 - q / 5) for p in range(6) for q in range(6 - p)]); cfn = T.fn
    cap = .012; bv = np.isin(key, key[border(F[pt == 'Skin'])]); free = 1 - np.einsum('kb,fb->fk', BU, bv[F[fc]].astype(float)).ravel()
    for it in range(60 if clear > 0 else 0):      # those faces that were seen in front of cloth go in along the cloth normal until every point of them has room; beside an edge or over a tear nothing is asked for
        x = np.einsum('kb,fbc->fkc', BU, V[F[fc]]).reshape(-1, 3); d, i, y, _, n = T.near(x, .03); n = un(n); so = ((x - y) * n).sum(1); e_ = to_edge(y, border(cf)) if it % 10 == 0 else e_; ok = (i >= 0) & (np.abs(so) > .8 * d) & (so < .02); lk = np.where(ok, so + (.001 + (clear - .001) * free) * ss(*fade, e_), 0).clip(0).reshape(len(fc), -1); worst = lk.max(1)
        if worst.max() < 4e-4: break
        s = np.zeros_like(V); c = np.zeros(len(V)); g = lk[..., None] * BU[None]; nn = n.reshape(len(fc), -1, 3)
        for b in range(3): np.add.at(s, F[fc][:, b], -(nn * g[..., b:b + 1]).sum(1)); np.add.at(c, F[fc][:, b], (BU[None, :, b] * (lk > 0)).sum(1))
        V[sk] += (s / np.maximum(c, .3)[:, None])[sk] * 1.3; D = V - VS; l = np.linalg.norm(D, axis=1); V[:] = VS + D * np.minimum(1, cap / np.maximum(l, 1e-9))[:, None]
    if clear > 0: print(cloth, 'after', it, 'rounds; faces', len(fc), 'still short of room', int((worst > 1e-3).sum()), 'worst mm', round(worst.max() * 1e3, 1), '| moved', int((np.linalg.norm(V - VS, axis=1) > 1e-4).sum()), 'at most mm', round(np.linalg.norm(V - VS, axis=1).max() * 1e3, 1))
HUG = float(os.environ.get("HUG", .003))
CL_T, CL_V = (float(x) for x in os.environ.get("CLEAR", ".007,.014").split(","))
# 8 the hidden edge of the thigh patch lies HUG under the cloth all round
cl = F[pt == 'Trousers']; T = Tree(V0, cl); b = border(F[pt == 'Skin']); m = V0[b].mean(1); b = np.unique(b[(m[:, 0] > .05) & (m[:, 2] > .50) & (m[:, 2] < .92)]); b = np.nonzero(np.isin(key, key[b]) & (BA == 'Skin'))[0]; 
for v0_, SL in ((69, float(os.environ.get('S69', -.008))), (585, -.02), (587, -.02), (970, -.02)):      # corners of the patch that a look through the tear just passed: the long chords there cut the thigh off, shorter ones lie rounder under the cloth
    s_ = b[key[b] == key[v0_]]; nb_ = np.unique(F[(pt == 'Skin') & np.isin(key[F], key[v0_]).any(1)]); o_ = V[v0_] - V[np.setdiff1d(nb_, s_)].mean(0); V[s_] += SL * un(o_)
d, i, y, bw, n = T.near(V[b]); V[b] = y - un(n) * HUG; W[b] = (W0[cl[i]] * bw[..., None]).sum(1); EDGE = b; print('thigh edge', len(b), 'points moved at most mm', round(np.linalg.norm(V[b] - V0[b], axis=1).max() * 1e3, 1))
under("Trousers", CL_T, (.000, .012), lambda x, ed: ss(.42, .50, x[:, 2]) * ss(1.05, 1.0, x[:, 2]))
under("Vest", CL_V, (.002, .018), lambda x, ed: ss(.004, .022, ed) * (arm[sk] < .5) * ss(1.16, 1.27, x[:, 2]), ('B_VestA2', 'B_VestA1', 'B_VestB2', 'B_VestB1', 'B_VestC2', 'B_VestC1', 'B_FlapL1', 'B_FlapR1'))
# ---- 20 a shallow hollow in the skin under whole hide where it still came through in the turns of the blow
N_ = np.zeros_like(V); fn_ = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); g_ = np.nonzero(pt == 'Skin')[0]; [np.add.at(N_, F[g_][:, c], fn_[g_]) for c in range(3)]; _, kk = np.unique(key, return_inverse=True); kk = kk.ravel(); S_ = np.zeros((kk.max() + 1, 3)); np.add.at(S_, kk, N_); N_ = un(S_[kk] + 1e-12)
for fs, mm in (((1671, 1680, 1681), float(os.environ.get('HF', .005))), ((515,), .004), ((4467, 4459, 4456, 4453, 4552, 4573, 4474, 5628, 5629), float(os.environ.get('HB', .005)))):
    P_ = V0[F[list(fs)]].reshape(-1, 3); P_ = np.r_[P_, V0[F[list(fs)]].mean(1)]; d = np.linalg.norm(V0[sk][:, None] - P_[None], axis=-1).min(1); V[sk] -= N_[sk] * (mm * ss(.035, .004, d) * (arm[sk] < .5))[:, None]
# ---- 8 the lid in that trouser leg sits low, under the tear
q = np.nonzero((PT == 'Cap') & (V0[:, 0] > 0))[0]; LOW = float(os.environ.get('LID', .52))
if LOW > 0:
    ax0 = np.array([.170, -.018, 0]); g = V0[q]; z_ = np.minimum(g[:, 2], LOW + (g[:, 2] - .52) * .12); o = np.c_[np.tile(ax0[:2], (len(q), 1)), z_]; dr = g - o; dr[:, 2] = 0; rim = np.linalg.norm(dr, axis=1) > .025; t_, i, _ = T.ray(o, un(dr), .3); nw = np.where((rim & (i >= 0))[:, None], o + un(dr) * (np.nan_to_num(t_) - .004)[:, None], o); V[q] = nw; d, i, y, bw, n = T.near(nw); W[q] = (W0[cl[i]] * bw[..., None]).sum(1); print('lid', len(q), 'points, heights', nw[:, 2].min().round(3), nw[:, 2].max().round(3))
# ---- 11 vest tips over loops and belt: the hide in front of a loop needs room, the rest follows softly
fr = np.nonzero(np.isin(BA, ('Vest', 'VestIn', 'Tufts')) & (V0[:, 1] < -.08) & (V0[:, 2] < 1.25))[0]; lay = {'VestIn': .004, 'Vest': .007, 'Tufts': .006}
for s in 'LR':
    c = V0[PT == f'Clasp.{s}']; sg = 1 if s == 'L' else -1; me = fr[V0[fr, 0] * sg > 0]; lo, hi = c.min(0), c.max(0); q = V0[me]; dx = np.maximum(np.maximum(lo[0] - q[:, 0], q[:, 0] - hi[0]), 0); dz = np.maximum(np.maximum(lo[2] - q[:, 2], q[:, 2] - hi[2]), 0); ov = (dx < .012) & (dz < .012) & (q[:, 1] < hi[1]); need = np.maximum(q[:, 1] - (lo[1] - np.array([lay[x] for x in BA[me]])), 0) * ov; g = need.max(); V[me, 1] -= g * ss(.045, .010, dx) * ss(.11, .015, np.maximum(q[:, 2] - hi[2], 0)); print('loop', s, 'hide points over it', int(ov.sum()), 'moved forward by mm', round(g * 1e3, 1))
top = np.sort(W, 1)[:, -4][:, None]; W[W < top] = 0; W /= W.sum(1, keepdims=True); z['v'] = V.astype(z['v'].dtype); z['w'] = W.astype(z['w'].dtype); np.savez(a[1], **z); print('points moved', int((np.linalg.norm(V - V0, axis=1) > 1e-4).sum()), 'of', len(V))
if len(a) > 2:
    from scipy.spatial.transform import Rotation as Ro
    grp = np.unique(np.c_[key, z['part']], axis=0, return_inverse=True)[1].ravel()
    def vn(X):
        n = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); o = np.zeros((grp.max() + 1, 3)); [np.add.at(o, grp[F[:, c]], n) for c in range(3)]; return un(o)
    A, B_ = vn(V0), vn(V); A[np.unique(grp[BA == 'Tufts'])] = B_[np.unique(grp[BA == 'Tufts'])]; c = np.cross(A, B_); s_ = np.linalg.norm(c, axis=1); M = Ro.from_rotvec(c / np.maximum(s_, 1e-9)[:, None] * np.arctan2(s_, (A * B_).sum(1))[:, None]); q = dict(np.load(a[2])); f = q['f'].reshape(-1, 3); n = q['n'].reshape(-1, 3, 3).astype(float); q['n'] = np.stack([M[grp[f[:, c]]].apply(n[:, c]) for c in range(3)], 1).reshape(q['n'].shape).astype(q['n'].dtype); q['v'] = V[:len(q['v'])].astype(q['v'].dtype) if np.allclose(q['v'], V0[:len(q['v'])], atol=1e-5) else q['v']; np.savez(a[3], **q); print('normals written')
