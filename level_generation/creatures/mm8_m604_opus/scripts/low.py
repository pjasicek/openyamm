"""Step 5: the game mesh. Skin and head reduced from the sculpt (quadrics in meshlab, weighted: face, hands and feet keep most), eyes and teeth laid by hand, gear from gear.py. -> work/low.npz"""
import sys
from limb import *
import subprocess
from scipy.spatial import cKDTree
B = json.loads((P / 'scripts/budget.json').read_text()); r_ = np.load(P / 'work/body_rig.npz'); J = dict(zip(map(str, r_['bn']), r_['J'])); JT = dict(zip(map(str, r_['bn']), r_['JT'])); ML = P.parent / 'claude_shared/meshlab_venv/bin/python'; HI_ = np.load(P / 'work/head_info.npz'); PIV = HI_['pivot']; L = Mesh()
job = {}
q = np.load(P / 'work/skin_mid.npz'); v, f = q['v'], tri(q['f']); bn = [str(x) for x in q['bn']]; g = lambda *k: q['W'][:, [i for i, n in enumerate(bn) if n.startswith(k)]].sum(1); keep = v[:, 2] < B['neck_z']; f = f[keep[f].all(1)]; hand, foot = g('finger', 'wrist', 'metacarpal'), g('foot', 'toe'); w = np.full(len(v), 1.); w += B['w_hand'] * ss(.3, .8, hand) + B['w_foot'] * ss(.4, .8, foot) + B['w_finger'] * ss(.5, .9, g('finger'))
for b, r in (('lowerarm01', .07), ('upperarm01', .08), ('lowerleg01', .09)):
    for s in ('.L', '.R'): w += B['w_joint'] * np.exp(-(np.linalg.norm(v - J[b + s], axis=1) / r) ** 2)
w *= 1 - .75 * np.exp(-((v[:, 2] - 1.245) / .045) ** 4) * (np.abs(v[:, 0]) < .2) * (hand < .1); w *= 1 - .5 * ss(1.66, 1.72, v[:, 2])            # under belt and collar
v, f, w = compact(v, f, w); job |= {'Skin|v': v, 'Skin|f': np.array(f, 'i4'), 'Skin|q': w, 'Skin|n': np.array([B['Skin'], 1.])}
h = Mesh.load(P / 'work/head.npz'); v, f = h.p['Head'][0], tri(h.p['Head'][1]); p = v - PIV; EY = HI_['eye']; w = np.full(len(v), 1.); face = ss(-.10, -.16, p[:, 1]) * ss(-.165, -.15, p[:, 2]); w += B['w_face'] * face; a = np.abs(p) * [1, 0, 1] + p * [0, 1, 0]
w += B['w_eye'] * np.exp(-(np.linalg.norm((a - EY - [0, -.02, 0]) / [.030, .03, .018], axis=1)) ** 4) + B['w_mouth'] * np.exp(-(np.linalg.norm((a - [0, -.205, -.069]) / [.052, .04, .022], axis=1)) ** 4) + B['w_nose'] * np.exp(-(np.linalg.norm((a - [0, -.21, -.008]) / [.024, .03, .030], axis=1)) ** 4) + B['w_ear'] * ss(.100, .108, a[:, 0]); w *= 1 - .70 * ss(-.15, -.19, p[:, 2]) * ss(-.13, -.10, p[:, 1])
inn = (p[:, 1] > -.192) & (np.abs(p[:, 0]) < .043) & (p[:, 1] < -.13) & (np.abs(p[:, 2] + .068) < .018); w = np.where(inn, .5, w)
job |= {'Head|v': v, 'Head|f': f, 'Head|q': w, 'Head|n': np.array([B['Head'], 1.])}
fn = P / 'work/tmp/reduce.npz'; np.savez(fn, **job); subprocess.run([str(ML), str(P / 'scripts/reduce.py'), str(fn)], check=True); d = np.load(fn)
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as ccmp
for n, c in (('Skin', (.55, .57, .50)), ('Head', (.55, .57, .50))):
    v, f = d[n + '|rv'], d[n + '|rf']; e = edges(f); k, lab = ccmp(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(v),) * 2), False); big = np.bincount(lab[f[:, 0]]).argmax(); f = f[lab[f[:, 0]] == big]; v, f = compact(v, f); f = np.array(f, 'i4'); S = Tree(job[n + '|v'], job[n + '|f']); fnr = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); _, _, _, _, nn = S.near(v[f].mean(1)); print(n, len(f), 'tris, faces against the sculpt', int(((fnr * nn).sum(1) < 0).sum()), 'off the sculpt mm p95', round(1e3 * float(np.percentile(S.near(v)[0], 95)), 2))
    if n == 'Skin':                                                # the open neck turns inward under the head's own neck, no look into the empty body; closed at the end, a dead head tipped back showed the armpit through it
        for lp in border(f):
            if v[lp][:, 2].mean() < 1.6: continue
            m = v[lp].mean(0); o = len(v); q = v[lp] * [.24, .24, .4] + m * [.76, .76, .6] - [0, 0, .050]; v = np.vstack([v, q]); k = len(lp); nx = np.roll(np.arange(k), -1); lp = np.array(lp); f = np.vstack([f, np.c_[lp[nx], lp, o + np.arange(k)], np.c_[lp[nx], o + np.arange(k), o + nx], [(o, o + i + 1, o + i) for i in range(1, k - 1)]]).astype('i4'); print('   neck rim', k, 'open edges now', [len(x) for x in border(f)])
    L.add(n, v, f, c)
for s, k in (('L', 1), ('R', -1)):
    c = EY * [k, 1, 1] + PIV; rows = [[c + HI_['er'] * np.array([math.sin(a) * math.cos(b), -math.cos(a), math.sin(a) * math.sin(b)]) for b in np.linspace(0, 2 * math.pi, 8, endpoint=False)] for a in (.35, .85, 1.45)]; v, f = grid(rows, cap0=True); v[-1] = c + [0, -HI_['er'], 0]; L.add('Eye.' + s, v, f if np.cross(v[f[0][1]] - v[f[0][0]], v[f[0][2]] - v[f[0][0]]) @ (v[f[0][0]] - c) > 0 else [x[::-1] for x in f], (.86, .88, .80))
TV, TF, o = [], [], 0
for x, y, z0, z1, w, t, tip, lean in HI_['teeth']:
    a = math.atan2(x, .055); n = np.array([math.sin(a), -math.cos(a), 0]); s = np.array([math.cos(a), math.sin(a), 0]); R_ = []
    for h_, m_ in ((0, .85), (.6, 1.), (1., .55 + .35 * tip)): c = np.array([x, y, z0 + (z1 - z0) * h_]) + s * lean * h_ - n * .0014 * h_; R_.append([c + s * a_ * w * m_ + n * b_ * t * m_ for a_, b_ in ((1, .1), (0, 1), (-1, .1), (0, -.9))])
    v, f = grid(R_, cap1=True); v[-1] += [0, 0, np.sign(z1 - z0) * .001]; f = outward(v, f); TV.append(v + PIV); TF += [[i + o for i in p_] for p_ in f]; o += len(v)
L.add('Teeth', np.vstack(TV), TF, (.80, .76, .60)); G = Mesh.load(P / 'work/gear_lo.npz')
for n, q in G.p.items(): L.p[n] = q
# small slits where two rags of the mantle meet: closed by fans over their own points, no new vertices
v, f, c = L.p['Mantle']; f = np.asarray(tri(f)); k_ = np.unique(np.asarray(v).round(5), axis=0, return_inverse=True)[1].ravel(); op = []; add = []
from collections import Counter
first = np.full(k_.max() + 1, -1); first[k_[::-1]] = np.arange(len(k_))[::-1]; g_ = k_[f]; dup = Counter(map(lambda q: tuple(sorted(q)), g_.tolist())); f = f[[dup[tuple(sorted(q))] == 1 for q in g_.tolist()]]; g_ = k_[f]      # two faces on the same three points cancel each other
C_ = Counter(e for q in g_.tolist() for e in ((q[0], q[1]), (q[1], q[2]), (q[2], q[0]))); need_ = Counter({(b, a): n - C_.get((b, a), 0) for (a, b), n in C_.items() if n > C_.get((b, a), 0)}); op = list(need_.elements())
while +need_:                                                    # the missing faces are the loops of the edges that lack a partner
    e = next(iter(+need_)); lp = [e[0]]; at_ = e[1]; need_[e] -= 1
    while at_ != lp[0]: lp.append(at_); e = next(x for x in +need_ if x[0] == at_); need_[e] -= 1; at_ = e[1]
    add += [(first[lp[0]], first[lp[i]], first[lp[i + 1]]) for i in range(1, len(lp) - 1)]
if add: f = np.vstack([f, add]).astype('i4')
L.p['Mantle'] = (v, f, c)
print('   mantle slits: open edges', len(op), 'triangles added', len(add), 'open now', [len(x) for x in border(f)])
# shoulder skin that never shows lies 21 mm deeper under the mantle: a shoulder pushed up in the blow stays under the cloth
v, f, c = L.p['Skin']; v = np.asarray(v, float).copy(); mv, mf, _ = L.p['Mantle']; mv, mf = np.asarray(mv, float), tri(mf); MT_ = Tree(mv, mf); f3 = tri(f); nr = np.zeros_like(v); fn_ = np.cross(v[f3[:, 1]] - v[f3[:, 0]], v[f3[:, 2]] - v[f3[:, 0]]); [np.add.at(nr, f3[:, i], fn_) for i in range(3)]; nr /= np.linalg.norm(nr, axis=1)[:, None] + 1e-12
dm, im, qm, _, _ = MT_.near(v, .07); rim = np.unique(np.concatenate([np.asarray(x) for x in border(mf)])) if border(mf) else np.zeros(0, int); hem = cKDTree(mv[rim]).query(qm)[0] if len(rim) else np.full(len(v), 1.); hem0 = L.p['Mantle'][0]
sink = .021 * ss(.105, .15, np.abs(v[:, 0])) * ss(.015, .055, hem) * ss(.070, .045, dm) * ss(-.1, .4, nr[:, 2]) * (im >= 0) * (((qm - v) * nr).sum(1) > 0); v -= nr * sink[:, None]; L.p['Skin'] = (v, f, c); print('   skin under the mantle', int((sink > .002).sum()), 'vertices deeper, most mm', round(1e3 * float(sink.max()), 1), 'mantle rim vertices', len(rim))
L.save(P / 'work/low.npz'); T_ = {n: len(tri(q[1])) for n, q in L.p.items()}; print(T_, 'SUM', sum(T_.values()))
s0 = L.p['Skin']; c0 = s0[0][tri(s0[1])].mean(1); print('hands', int((c0[:, 2] < 1.25).sum() - ((c0[:, 2] < 1.25) & (np.abs(c0[:, 0]) < .55)).sum()), 'feet', int((c0[:, 2] < .10).sum()))
c = PIV + [0, -.06, -.02]; sheet([L.view(a, e, at=c, size=.44, res=640, persp=1.4) for a, e in ((0, 0), (38, 4), (90, 0), (-60, 8))] + [L.view(a, 2, at=(0, -.02, 1.02), size=2.15, res=640) for a in (0, 40, 90, 180)] + [L.view(a, e, at=J['wrist.L'] + [.05, -.02, -.07], size=.30, res=640) for a, e in ((60, 10), (-60, 10))] + [L.view(25, 25, at=J['foot.L'] + [0, -.05, 0], size=.34, res=640), L.view(0, 0, at=J['lowerleg01.L'], size=.5, res=640)], 4, P / 'work/tmp/low.png')
