"""Step 2a: LOD0 in one file, work/lo.npz: skin and hands reduced (one half, mirrored), hidden surface dropped, the cloth from its knots."""
from extras import *
import fit
VP = str(P.parent / 'claude_shared/meshlab_venv/bin/python')
def red(v, f, q, n, tag):
    np.savez(P / f'work/_{tag}.npz', v=v, f=tri(f), q=q); subprocess.run([VP, str(D / 'reduce.py'), str(P / f'work/_{tag}.npz'), str(P / f'work/_{tag}_r.npz'), str(n)], check=True); d = np.load(P / f'work/_{tag}_r.npz'); return d['v'], d['f'].tolist()
H = Mesh.load(P / 'work/hi_extra.npz').p; C_ = Mesh.load(P / 'work/hi_cloth.npz').p
# hidden skin: under the clothes by more than 12 mm, under the hair by more than 9 mm
hid = fit.covered(sv, np.where(sv[:, 2] > 1.27, np.where(sv[:, 1] > .03, .018, .034), .012)); hid |= sv[:, 2] < 1.165
dr = un(sv - HC); hh = Tree(H['Hair'][0], H['Hair'][1]); t = hh.ray(sv - dr * .012, dr)[0]; dl = cKDTree(LS).query(sv)[0]; hid |= np.isfinite(t) & (t < .08) & (dl > .030) & (sv[:, 2] > 1.36)
for s_ in (1, -1): hid |= np.linalg.norm(sv - SH * [s_, 1, 1], axis=1) < RB + .004
hid |= (np.abs(sv[:, 0]) > .118) & (sv[:, 2] < 1.345)
bc = np.linalg.norm(sv - (BC + BN * -.02), axis=1) < .11; hid |= bc
# mouth, sockets, nostrils: what no ray from outside reaches (two rings more are kept as a margin)
fc = tri(sf); W_ = Mesh(); W_.add('s', sv, sf); W_.add('e', *weld([(ball(x[0].mean(0), (x[0].max(0) - x[0].min(0))[0] / 2, 24, 16)) for x in (SKM.p['Eye.L'], SKM.p['Eye.R'])], 1e-9)); wv, wf, _ = W_.tris(); WT = Tree(wv, wf); rn = np.random.default_rng(1).normal(size=(90, 3)); rn = un(rn); vn = vnorm(sv, fc); see = np.zeros(len(sv))
for r_ in rn: k = (vn @ r_ > .05) & ~hid; see[k] += np.isnan(WT.ray(sv[k] + vn[k] * 4e-4, r_)[0])
vis = see >= 3; ed_ = edges(sf)
for _ in range(6): w = vis.copy(); w[ed_[vis[ed_[:, 0]], 1]] = 1; w[ed_[vis[ed_[:, 1]], 0]] = 1; vis = w
print('skin vertices', len(sv), 'covered', hid.sum(), 'unseen', (~vis & ~hid).sum()); hid |= ~vis
g = [q for q in sf if not hid[q].all()]; v, f, _ = compact(sv, g, hid)
ec = Mesh.load(P / 'work/skin2.npz').p['Eye.L'][0].mean(0); q = np.ones(len(v)); SY = np.c_[np.sign(v[:, 0]) + (v[:, 0] == 0), np.ones(len(v)), np.ones(len(v))]
for c, r, w in ((ec + [0, -.02, 0], .034, 6.), ((FX(50), -.255, FZ(638)), .040, 6.), ((FX(20), -.27, FZ(560)), .032, 5.), ((FX(112), -.22, FZ(600)), .036, 4.), ((.14, PY(475), FZ(555)), .05, .45)): q += w * np.exp(-(np.linalg.norm(v * SY - np.array(c), axis=1) / r) ** 4) if w > 1 else (w - 1) * np.exp(-(np.linalg.norm(v * SY - np.array(c), axis=1) / r) ** 4)
import marks as mk_                                        # the lid margins and creases, the lip borders and the closing line keep their loops
def loop_(pts): c = spline(np.array([[FX(a), FZ(b)] for a, b in pts]), 80); return np.abs(np.linalg.norm(np.c_[np.abs(v[:, 0]), v[:, 2]][:, None] - c[None], axis=2)).min(1)
_f = mk_.MARK['free']; _k = lambda *i: [_f[j] for j in i]
for c_, w_ in ((list(mk_.MARK['up'].values()), 14.), (list(mk_.MARK['low'].values()), 14.), (_k(6842, 6840, 6789, 6788, 6792, 6798), 8.), (_k(466, 7219, 7216, 7211, 11956, 7170, 7171, 7168), 10.), (_k(474, 7228, 7227, 7226, 11964, 7179, 7185, 7182), 14.), (_k(496, 7245, 7239, 7166, 7163), 9.)): q += w_ * np.exp(-(loop_(c_) / .0022) ** 2) * (v[:, 1] < -.12)
q[v[:, 2] < 1.31] *= .5; sk = red(v, f, q, 3030, 'skin')
hv, hf_ = cc(to_hand(HV), HF, 1); hv, hf_ = red(hv, face_out(hv, hf_, hv.mean(0)), np.ones(len(hv)), 650, 'hand')
M = Mesh(); a, b = Mesh.load(P / 'work/lo_cloth.npz').p, Mesh.load(P / 'work/lo_extra.npz').p; M.add('Skin', *sk, COL['skin']); M.add('Hand.L', hv, hf_, COL['skin']); M.add('Hand.R', hv * [-1, 1, 1], rev(hf_), COL['skin'])
for k, x in {**a, **b}.items():
    if k in M.p: continue
    v, f, c = x
    if k == 'Skirt':                                         # nothing under the apron
        u = v[:, 0] / AX(v[:, 2])[..., 0]; z = v[:, 2]; r = np.hypot(v[:, 0], v[:, 1] - YC); out = r > .8 * np.hypot(*(section(TS, theta(TS, v[:, 0], z), z)[:, :2] - [0, YC]).T); w = (np.abs(u) < .90) & (z > AH + .03) & (z < .93) & (v[:, 1] < -.1) & out; f = [p for p in f if not w[p].all()]; v, f = compact(v, f)
    M.add(k, v, f, c)
for k, x in list(M.p.items()): t_ = tri(x[1]); ok_ = np.linalg.norm(np.cross(x[0][t_[:, 1]] - x[0][t_[:, 0]], x[0][t_[:, 2]] - x[0][t_[:, 0]]), axis=1) > 1e-9; ok_.all() or M.p.__setitem__(k, (x[0], t_[ok_].tolist(), *x[2:]))
M.save(P / 'work/lo.npz'); n = {k: len(tri(x[1])) for k, x in M.p.items()}; print(n, 'total', sum(n.values()))
