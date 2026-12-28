"""shape_fix3.py <rig in> <rig out> [geo_Body in, out]: panel round 3, a few vertices and weights only (UVs, triangles, joints stay). 8 edge of the thigh patch slides on under the cloth; 23 skin points in front of whole cloth go in, measured on all frames of all clips; 11 inner corner of the front pieces clear of the ivory loops; 30 four hem points behind the right knee (searched: smallest islands of cloth in the skin of the bent knee). SL='v:m,v:m' slides (tries)."""
import json, os, sys
from geo import *
import rt
a = sys.argv[1:]; z = dict(np.load(a[0])); r = rt.Rig(Path(a[0])); V0 = z['v'].astype(float); V = V0.copy(); F = z['f']; W0 = z['w'].astype(float); W = W0.copy(); NM = r.NM; PT = np.array([str(x) for x in z['parts']])[z['part']]; BA = np.array([x.split('.')[0] for x in PT]); pf = PT[F[:, 0]]; C = np.load(P / 'work/frozen/clips.npz'); CLIPS = 'Standing,Fidget,Walk2,Jog,Sprint,Attack,Cast,Hit,Death'.split(',')
key = np.unique(np.round(V0 * 1e5).astype(int), axis=0, return_inverse=True)[1].ravel(); same = lambda v: np.nonzero((key == key[v]) & (BA == BA[v]))[0]
# ---- 8 corners of the patch slide along the inside of the cloth, away from the tear
cl = F[pf == 'Trousers']; T0 = Tree(V0, cl); HUG = float(os.environ.get('HUG', .003))
def slide(v0, vec):
    s = same(v0); x = V0[v0] + np.asarray(vec, float); d, i, y, bw, n = T0.near(x[None]); V[s] = y[0] - un(n)[0] * HUG; W[s] = (W0[cl[i]] * bw[..., None]).sum(1)[0]; print('patch corner', v0, 'moved mm', round(np.linalg.norm(V[v0] - V0[v0]) * 1e3, 1), 'to', V[v0].round(3).tolist())
SLIDES = json.loads(os.environ.get('SL', '{"69": [0, 0.0099, -0.0099], "970": [-0.0064, -0.0077, 0]}'))
for v, d in SLIDES.items(): slide(int(v), d)
# ---- 30 the hem point behind the right knee
if os.environ.get('HEM', '1') == '1':
    for v, (o_, z_, c_) in {6545: (.0045, .0016, .0815), 6193: (-.0004, -.0034, 0), 6137: (.0033, .002, .0565), 6540: (.0046, .0036, .0004)}.items(): s = np.nonzero(key == key[v])[0]; n_ = un((V0[v] - [-.185, -.01, V0[v][2]]) * [1, 1, 0]); V[s] += n_ * o_ + [0, 0, z_]; W[s] = 0; W[s, r.ix['B_R_Calf']] = c_; W[s, r.ix['B_R_Thigh']] = 1 - c_
# ---- 11 inner corner of the front pieces, lining first, hide with it
G11 = float(os.environ.get('G11', .0032)); fr = np.nonzero(np.isin(BA, ('Vest', 'VestIn', 'Tufts')) & (V0[:, 1] < -.08) & (V0[:, 2] < 1.33))[0]
for sd, seeds in (('R', (4064, 4163, 4069)), ('L', (3935, 4207))):
    q = V0[fr]; A = V0[list(seeds)]; segs = [(A[i], A[(i + 1) % len(A)]) for i in range(len(A))]; d = np.min([np.linalg.norm(q - p_ - np.clip(((q - p_) @ (b_ - p_)) / ((b_ - p_) @ (b_ - p_)), 0, 1)[:, None] * (b_ - p_), axis=1) for p_, b_ in segs], 0); w = ss(.050, .008, d); V[fr, 1] -= G11 * w; print('loop', sd, 'points forward', int((w > .1).sum()), 'by mm', G11 * 1e3)
# ---- 23 skin before whole cloth
cand = [1859, 2802, 1880, 1827, 1824, 2827, 1893, 1900]; N_ = 12; BU = np.array([(p / N_, q / N_, 1 - p / N_ - q / N_) for p in range(N_ + 1) for q in range(N_ + 1 - p)]); ot = np.nonzero(pf != 'Skin')[0]; ci = np.nonzero(pf == 'Trousers')[0]; RC = V0[F].mean(1); MARG = float(os.environ.get('MARG', .0008)); g = np.array(cand); near = np.nonzero(np.linalg.norm(RC[:, None] - RC[g][None], axis=2).min(1) < .16)[0]; cn = near[pf[near] == 'Trousers']; on = near[pf[near] != 'Skin']
for it in range(int(os.environ.get('IT', 12))):
    r.V, r.W = V, W
    for k in ('I4', 'W4', 'H4'): r.__dict__.pop(k, None)
    need = np.zeros((len(V), 3)); worst = np.zeros(len(g)); cnt = np.zeros(len(g), int)
    for n in CLIPS:
        R, p = C[n + '|R'], C[n + '|p']; st = 3 if n in ('Standing',) else 1; R, p = R[::st], p[::st]; X = r.skin(R, p); A = R @ r.BR.transpose(0, 2, 1)[None]
        for f, x in enumerate(X):
            TC, TO = Tree(x, F[cn]), Tree(x, F[on]); q = np.einsum('kb,fbc->fkc', BU, x[F[g]]).reshape(-1, 3); fn = un(np.cross(x[F[g, 1]] - x[F[g, 0]], x[F[g, 2]] - x[F[g, 0]])); d = np.repeat(fn, len(BU), 0); fi = np.repeat(np.arange(len(g)), len(BU)); b_ = np.tile(BU, (len(g), 1))
            t, i, _ = TC.ray(q + d * MARG, -d, .012); m = np.nonzero((i >= 0) & (t > 1e-4))[0]; m = m[((TC.fn[i[m]] * d[m]).sum(1) > .3) & (np.linalg.norm(RC[g[fi[m]]] - RC[cn[i[m]]], axis=1) < .07)]
            if not len(m): continue
            t2, i2, _ = TO.ray(q[m] + d[m] * (MARG + 1e-4), d[m], .05); m = m[i2 < 0]
            for j in np.unique(fi[m]):
                k = m[fi[m] == j]; k = k[t[k].argmax()]; worst[j] = max(worst[j], t[k]); cnt[j] += 1; tr = F[g[j]]; bb = b_[k]; s_ = bb / (bb @ bb) * t[k]
                for c in range(3):      # back into the pose at rest
                    if bb[c] < .05: continue
                    M = (W[tr[c]][:, None, None] * A[f]).sum(0); v_ = -(M.T @ d[k]) * s_[c]
                    if np.linalg.norm(v_) > np.linalg.norm(need[tr[c]]): need[tr[c]] = v_
    print('   23 round', it, 'excess over margin mm', (worst * 1e3).round(2).tolist(), 'frames', cnt.tolist(), flush=True)
    if worst.max() < 1.5e-4: break
    for v in np.nonzero(np.linalg.norm(need, axis=1) > 0)[0]:
        s = same(v); V[s] += (need[v] * min(1, .0015 / np.linalg.norm(need[v])) if np.linalg.norm(need[v]) > .0015 else need[v]) * 1.05
    L = np.linalg.norm(V[F[g]] - V0[F[g]], axis=2).max()
# ---- 8 last: hidden corners of the patch, found by a search that closed the view through the tear and kept every face behind the cloth
for v, d in {69: (-.016, .0006, -.0079), 970: (.004, .0071, -.0164), 1511: (-.0003, .0089, .0155), 196: (.0113, .0114, -.0079)}.items(): V[same(v)] += d
top = np.sort(W, 1)[:, -4][:, None]; W[W < top] = 0; W /= W.sum(1, keepdims=True); z['v'] = V.astype(z['v'].dtype); z['w'] = W.astype(z['w'].dtype); np.savez(a[1], **z); mv = np.linalg.norm(V - V0, axis=1); print('points moved', int((mv > 1e-4).sum()), 'of', len(V), 'at most mm', round(mv.max() * 1e3, 1), 'weights changed', int((np.abs(W - W0).sum(1) > .01).sum()), {int(v): round(mv[v] * 1e3, 1) for v in np.unique(F[g])})
if len(a) > 2:
    from scipy.spatial.transform import Rotation as Ro
    grp = np.unique(np.c_[key, z['part']], axis=0, return_inverse=True)[1].ravel()
    def vn(X):
        n = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); o = np.zeros((grp.max() + 1, 3)); [np.add.at(o, grp[F[:, c]], n) for c in range(3)]; return un(o)
    A, B_ = vn(V0), vn(V); c = np.cross(A, B_); s_ = np.linalg.norm(c, axis=1); M = Ro.from_rotvec(c / np.maximum(s_, 1e-9)[:, None] * np.arctan2(s_, (A * B_).sum(1))[:, None]); q = dict(np.load(a[2])); f = q['f'].reshape(-1, 3); n = q['n'].reshape(-1, 3, 3).astype(float); q['n'] = np.stack([M[grp[f[:, c]]].apply(n[:, c]) for c in range(3)], 1).reshape(q['n'].shape).astype(q['n'].dtype); q['v'] = V[:len(q['v'])].astype(q['v'].dtype) if np.allclose(q['v'], V0[:len(q['v'])], atol=1e-5) else q['v']; np.savez(a[3], **q); print('normals written')
