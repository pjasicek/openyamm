"""shape_fix.py <rig in> <rig out> [geo_Body in, out]: panel round 1, vertices only (UVs, triangles, joints stay): 3 forearms swell below the elbow and taper into fuller wrists, 8 the hidden border of the left thigh goes up to the inside of the cloth and moves with it, 17 vest wider at the waist, front edges drawn to a V, back hem closer. Corner normals turn with the surface."""
import sys
from geo import *
import rt
a = sys.argv[1:]; z = dict(np.load(a[0])); r = rt.Rig(Path(a[0])); V0 = z['v'].astype(float); V = V0.copy(); F = z['f']; W = z['w'].astype(float).copy(); ix = r.ix; PN = [str(x) for x in z['parts']]; PT = np.array(PN)[z['part']]; BA = np.array([x.split('.')[0] for x in PT]); B = z['pos']; pt = PT[F[:, 0]]
# ---- 3 forearms: share of extra width (front view, depth) along elbow 0 .. wrist 1
U = [-.12, .06, .22, .38, .60, .82, 1.0, 1.10, 1.25]; SW = {'R': ([0, .10, .25, .25, .17, .07, .03, .02, 0], [0, .09, .21, .24, .20, .18, .19, .10, 0]), 'L': ([0, .05, .12, .13, .12, .14, .17, .08, 0], [0, .05, .12, .12, .08, .04, .02, .01, 0])}
for s in 'LR':
    e, w = B[ix[f'B_{s}_Forearm']], B[ix[f'B_{s}_Hand']]; ax = w - e; L_ = np.linalg.norm(ax); ax = ax / L_; own = z['w'][:, [i for i, n in enumerate(r.NM) if n.startswith((f'B_{s}_Forearm', f'B_{s}_Hand', f'B_{s}_UpperArm'))]].sum(1); sk = np.nonzero((BA == 'Skin') & (own > .6))[0]
    fx = np.array([1., 0, 0]) - ax * ax[0]; fx /= np.linalg.norm(fx); fy = np.cross(ax, fx)
    q = V0[sk] - e; u = q @ ax / L_; rad = q - np.outer(q @ ax, ax); o = np.interp(u, U, SW[s][0]); d = np.interp(u, U, SW[s][1]); D = (rad @ fx)[:, None] * fx * o[:, None] + (rad @ fy)[:, None] * fy * d[:, None]; V[sk] += D
    we = np.nonzero(np.isin(PT, [f'Web.{s}'] + [f'Spine{k}.{s}' for k in (1, 2, 3)]))[0]; m = np.isin(F, sk).all(1); t = Tree(V0, F[m]); dist, i, _, b, _ = t.near(V0[we]); DD = np.zeros_like(V); DD[sk] = D; V[we] += (DD[F[m][i]] * b[..., None]).sum(1) * ss(.030, .004, dist)[:, None]; print('forearm', s, 'skin moved at most mm', round(np.linalg.norm(D, axis=1).max() * 1e3, 1), 'web roots', int((dist < .03).sum()))
# ---- 17 vest
ve = np.nonzero(np.isin(BA, ('Vest', 'VestIn', 'Tufts')))[0]; v = V0[ve]; x, y, h = v.T; sg = np.sign(x); low = ss(1.36, 1.20, h); side = ss(.07, .13, np.abs(x)); front = ss(.04, -.03, y); d = np.zeros_like(v)
d[:, 0] = sg * .029 * low * side; d[:, 0] -= sg * .026 * ss(1.34, 1.12, h) * front * ss(.125, .085, np.abs(x)) * np.clip(np.abs(x) / .03, 0, 1)
sk = Tree(V0, F[np.isin(pt, ('Skin', 'Belt', 'Trousers'))]); gap = sk.near(V0[ve])[0]; d[:, 1] -= ss(.02, .08, y) * ss(1.34, 1.12, h) * np.clip(gap - .020, 0, .020) * .8 * ss(.17, .10, np.abs(x)); V[ve] += d
for it in range(6):                                        # never into skin or belt
    dd, i_, q_, _, nn = sk.near(V[ve], .05); so = ((V[ve] - q_) * nn).sum(1); need = np.where(BA[ve] == 'VestIn', .0025, .0045); g0 = sk.near(V0[ve], .05); s0 = ((V0[ve] - g0[2]) * g0[4]).sum(1); need = np.minimum(need, np.maximum(s0, 0)); push = np.where((i_ >= 0) & (np.abs(so) > .5 * dd), np.maximum(need - so, 0), 0) * (np.linalg.norm(d, axis=1) > 5e-4); V[ve] += nn * push[:, None]
print('vest left short of its gap mm', round(push.max() * 1e3, 1)); print('vest moved at most mm', (np.abs(d).max(0) * 1e3).round(1))
# ---- 8 hidden border of the left thigh
key = np.unique(np.round(V0 * 1e5).astype(int), axis=0, return_inverse=True)[1].ravel()
def border(f): e = np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]; _, i, c = np.unique(np.sort(key[e], 1), axis=0, return_index=True, return_counts=True); return e[i[c == 1]]
b = border(F[pt == 'Skin']); m = V0[b].mean(1); b = np.unique(b[(m[:, 0] > .05) & (m[:, 2] > .50) & (m[:, 2] < .92)]); hp, kn = B[ix['B_L_Thigh']], B[ix['B_L_Calf']]; ax = un(kn - hp); q = V0[b] - hp; al = q @ ax; b = np.nonzero(np.isin(key, key[b]) & (BA == 'Skin'))[0]; cl = F[pt == 'Trousers']; T = Tree(V0, cl); d_, i, p_, bw, n = T.near(V0[b])
out = V0[b] - hp - np.outer((V0[b] - hp) @ ax, ax); out = un(out); t, i2, _ = T.ray(V0[b], out, .12); ok = i2 >= 0; tgt = np.where(ok[:, None], V0[b] + out * (np.maximum(t, 0) - .005)[:, None], p_ - n * .005); V[b] = tgt; _, i, _, bw, _ = T.near(tgt); W[b] = (z['w'][cl[i]] * bw[..., None]).sum(1); print('thigh border', len(b), 'points out by mm', (np.linalg.norm(tgt - V0[b], axis=1) * 1e3).round().astype(int).tolist())
top = np.sort(W, 1)[:, -4][:, None]; W[W < top] = 0; W /= W.sum(1, keepdims=True); z['v'] = V.astype(z['v'].dtype); z['w'] = W.astype(z['w'].dtype); np.savez(a[1], **z); print('points moved', int((np.linalg.norm(V - V0, axis=1) > 1e-4).sum()), 'of', len(V))
if len(a) > 2:
    from scipy.spatial.transform import Rotation as Ro
    def vn(X): f = F; n = np.cross(X[f[:, 1]] - X[f[:, 0]], X[f[:, 2]] - X[f[:, 0]]); o = np.zeros((key.max() + 1, 3)); pk = key + 0; [np.add.at(o, pk[f[:, c]], n) for c in range(3)]; return o
    grp = np.unique(np.c_[key, z['part']], axis=0, return_inverse=True)[1].ravel(); key = grp; A, B_ = un(vn(V0)), un(vn(V)); c = np.cross(A, B_); s_ = np.linalg.norm(c, axis=1); M = Ro.from_rotvec(c / np.maximum(s_, 1e-9)[:, None] * np.arctan2(s_, (A * B_).sum(1))[:, None])
    for i_, o_ in ((a[2], a[3]),):
        q = dict(np.load(i_)); f = q['f'].reshape(-1, 3); n = q['n'].reshape(-1, 3, 3).astype(float); n2 = np.stack([M[grp[f[:, c]]].apply(n[:, c]) for c in range(3)], 1); q['n'] = n2.reshape(q['n'].shape).astype(q['n'].dtype); np.savez(o_, **q); print(o_, 'normals turned at most deg', round(float(np.degrees(np.arccos(np.clip((n * n2).sum(-1) / np.linalg.norm(n, axis=-1) / np.linalg.norm(n2, axis=-1), -1, 1))).max()), 1))
