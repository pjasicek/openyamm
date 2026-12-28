"""Step 6: the game mesh (LOD 0) from the dense parts: weighted quadric reduction part by part, small round things typed in with few triangles, weights from the dense part.
-> work/claude/rig.npz, bill.npz (format of the first round), work/claude/high.npz (all dense parts of the body for the bake)."""
import subprocess, json
from geo import *
import skel
W1 = P / 'work/claude'; N = len(skel.NAMES); IX = skel.IX; B = skel.rest(); OUT = {}
def load(*p):
    o = {}
    for q in p: d = np.load(W1 / q); [o.setdefault(k.split('|')[0], {}).__setitem__(k.split('|')[1], d[k]) for k in d.files]
    return o
body, bill = load('wear_a.npz', 'wear_b.npz'), load('bill_high.npz')
BUD = {'Skin': 4480, 'Doublet': 1420, 'Skirt': 300, 'Lining': 0, 'Buckle': 214, 'Hose': 660, 'BootL': 420, 'BootR': 420, 'Lock': 250}; BB = {'Haft': 130, 'Blade': 280, 'Iron': 180}; BUD |= json.loads((D / 'budget.json').read_text()) if (D / 'budget.json').exists() else {}
def job(parts, bud, name):
    d = {}
    for n, t in bud.items():
        if not t: continue
        q = parts[n]; v, f = q['v'], tri(q['f']); w = q['q'].astype(float)
        if n == 'Skin':      # the wrist keeps its rings: with too few of them a bent wrist folds inside out
            for k in 'LR':
                e_, h_ = REST[IX[f'B_{k}_Forearm']], REST[IX[f'B_{k}_Hand']]; a_ = (h_ - e_) / np.linalg.norm(h_ - e_); t_ = (v - h_) @ a_; w = w * (1 + 3 * np.exp(-((t_ - .004) / .018) ** 2) * (np.linalg.norm(v - h_ - t_[:, None] * a_, axis=1) < .055))
        if n == 'Skin':      # the borders of the muscles on the arm outweigh the smooth skin of skull and neck
            for k in 'LR':
                s_, e_, h_ = (REST[IX[f'B_{k}_{j}']] for j in ('UpperArm', 'Forearm', 'Hand'))
                for a0, a1, r_ in ((s_, e_, .12), (e_, h_, .08)): u_ = (a1 - a0) / np.linalg.norm(a1 - a0); t_ = (v - a0) @ u_ / np.linalg.norm(a1 - a0); w = np.where((t_ > .1) & (t_ < 1) & (np.linalg.norm(v - a0 - ((v - a0) @ u_)[:, None] * u_, axis=1) < r_), np.maximum(w, 2.6), w)
        if n == 'Skin':      # ears with a rim, a mouth and eyes that keep their form
            m_ = np.load(W1 / 'man.npz'); from scipy.spatial import cKDTree as KT; w = np.where(m_['G'][KT(m_['v']).query(v)[1], 1] > .3, np.maximum(w, 3.2), w); w = np.where(np.linalg.norm((np.abs(v) * [1, 1, 1] - [0, .165, 1.523]) / [.036, .03, .016], axis=1) < 1, np.maximum(w, 5.), w)
        if n == 'Lock': w = np.where((np.linalg.norm(v - REST[IX['HairRoot']], axis=1) < .055), 9., 1.)      # the root of the bundle, above and below the ring, stays a round tube instead of thin spikes
        if n == 'Hose': z = v[:, 2]; w = np.where((z < .56) & (z > .36), 1.6, 1.)
        bo = 1 if n in ('Skin',) else 0; d |= {n + '|v': v, n + '|f': f, n + '|q': w, n + '|n': np.array([t, 3. if n == 'Skirt' else -3. if n == 'Hose' else 1.])}
    np.savez(P / f'work/tmp/red_{name}.npz', **d); r = subprocess.run([str(P.parent / 'claude_shared/meshlab_venv/bin/python'), str(D / 'reduce.py'), str(P / f'work/tmp/red_{name}.npz')], capture_output=True, text=True); print(r.stdout.replace('\n', '; ') or r.stderr[-800:]); return np.load(P / f'work/tmp/red_{name}.npz')
def rings(c, n_, t1, t2, prof, k):
    th = np.linspace(0, 2 * math.pi, k, endpoint=False); return np.concatenate([c + n_ * h + r * (np.outer(np.cos(th), t1) + np.outer(np.sin(th), t2)) for r, h in prof])
def low(parts, bud, name):
    d = job(parts, bud, name); o = {}
    for n in bud:
        if not bud[n]: continue
        v, f = d[n + '|rv'], d[n + '|rf']; q = parts[n]; T = Tree(q['v'], q['f']); _, i, _, b, _ = T.near(v); w = (q['w'][T.f[i]] * b[..., None]).sum(1); o[n] = (v, f, w)
    return o
import skel; REST = skel.rest(); IX = skel.IX if hasattr(skel, 'IX') else __import__('solve').IX
if __name__ == '__main__':
    o = low(body, BUD, 'b'); fl_ = np.load(W1 / 'fur_low.npz')
    for n in sorted({k.split('|')[0] for k in fl_.files}): o[n] = tuple(fl_[f'{n}|{c}'] for c in 'vfw')      # wool and bracers: typed in at their tips and rims (wear.py)
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    lv_, lf_, lw_ = o['Lock']; lf_ = np.asarray(lf_).copy(); _, lab = connected_components(coo_matrix((np.ones(2 * len(lf_)), (np.r_[lf_[:, 0], lf_[:, 1]], np.r_[lf_[:, 1], lf_[:, 2]])), shape=(len(lv_),) * 2), directed=False)
    from scipy.spatial import ConvexHull; keep_ = []
    for q in np.unique(lab[lf_[:, 0]]):                                    # a thin strand of a few triangles comes out of the reduction folded through itself: its hull has the same points and no fold
        m_ = lf_[lab[lf_[:, 0]] == q]; u_ = np.unique(m_)
        if len(m_) <= 14 and len(u_) > 3: h_ = ConvexHull(lv_[u_], qhull_options='QJ'); hf = u_[h_.simplices]; n_ = np.cross(lv_[hf[:, 1]] - lv_[hf[:, 0]], lv_[hf[:, 2]] - lv_[hf[:, 0]]); m_ = np.where(((n_ * (lv_[hf].mean(1) - lv_[u_].mean(0))).sum(1) > 0)[:, None], hf, hf[:, ::-1]); print('strand as hull', len(m_))
        keep_.append(m_)
    lf_ = np.vstack(keep_)
    E_ = [tuple(x) for x in np.vstack([lf_[:, [0, 1]], lf_[:, [1, 2]], lf_[:, [2, 0]]])]; have = set(E_); nx_ = {e[1]: e[0] for e in E_ if (e[1], e[0]) not in have}; add_ = []      # open ends of strands are closed: they show when the hair is flung
    while nx_:
        a0 = next(iter(nx_)); loop = [a0]
        while loop[-1] in nx_ and len(loop) < 99:
            b0 = nx_.pop(loop[-1])
            if b0 == a0: break
            loop.append(b0)
        add_ += [[loop[0], loop[i], loop[i + 1]] for i in range(1, len(loop) - 1)]
    print('open ends of strands closed with', len(add_), 'triangles'); lf_ = np.vstack([lf_, add_]) if add_ else lf_
    o['Lock'] = (lv_, lf_, lw_)
    sl_ = dict(np.load(W1 / 'sole_low.npz')); bv0, bf0 = np.asarray(o['BootL'][0]), np.asarray(o['BootL'][1]); g_ = np.random.default_rng(1).dirichlet([1, 1, 1], 400); pt = np.einsum('kj,njd->nkd', g_, bv0[bf0]).reshape(-1, 3); pt = np.vstack([pt[(pt[:, 2] > .009) & (pt[:, 2] < .030)], bv0[(bv0[:, 2] > .004) & (bv0[:, 2] < .034)]]); sv_ = sl_['v'].reshape(-1, 6, 3); mid_ = sv_[:, [1, 4], 0].mean(1); y0_, y1_ = pt[:, 1].min(), pt[:, 1].max(); yy = sv_[:, 0, 1]; yn = y0_ - .0018 + (yy - yy.min()) / np.ptp(yy) * (y1_ - y0_ + .0036)      # the sole takes its edge from the reduced boot: 2 mm wider all round, no gap and no boot through its rim
    from scipy.ndimage import gaussian_filter1d
    XA, XB = [], []
    for i_ in range(len(sv_)):
        near_ = pt[np.abs(pt[:, 1] - np.clip(yn[i_], y0_ + .004, y1_ - .004)) < .011]; XA.append(near_[:, 0].min()); XB.append(near_[:, 0].max())
    XA, XB = -gaussian_filter1d(-np.array(XA), .55, mode='nearest'), gaussian_filter1d(np.array(XB), .55, mode='nearest')
    for i_ in range(len(sv_)):
        xa, xb = XA[i_], XB[i_]; e_ = .0022 if 0 < i_ < len(sv_) - 1 else -.004; sv_[i_, :, 1] = yn[i_]; sv_[i_, :, 0] = [xa + .010, xa - e_, xa - e_ + .0006, xb + e_ - .0006, xb + e_, xb - .010]
    sl_['v'] = sv_.reshape(-1, 3); o['SoleL'] = (sl_['v'], sl_['f'], sl_['wL']); o['SoleR'] = (sl_['v'] * [-1, 1, 1], sl_['f'][:, ::-1], sl_['wR']); rt_ = np.load(W1 / 'root_low.npz'); o['Root'] = (rt_['v'], rt_['f'], rt_['w'])
    for s in 'LR':                                                       # studs: six triangles each (drawn out to horn spikes afterwards by tex/spikes.py shape; run it after every build), their foot laid on the 14-sided bracer of the game mesh, not on the round dense one
        TC = Tree(np.asarray(o['Cuff' + s][0]), np.asarray(o['Cuff' + s][1]))
        q = body['Stud' + s]; v = q['v'].reshape(-1, 97, 3); vs, fs = [], []
        for x in v: c = x[96]; b0 = x[16:32]; m_ = b0.mean(0); dn = (m_ - c) / np.linalg.norm(m_ - c); ft = m_ + (b0[[0, 3, 5, 8, 11, 13]] - m_) * 1.4; hit = ft + ((TC.near(ft - dn * .004)[2] - ft) @ dn)[:, None] * dn + dn * .0014; r = np.vstack([hit, hit.mean(0) - dn * .0055]); i = np.arange(6); f = np.stack([i, (i + 1) % 6, np.full(6, 6)], 1); n = np.cross(r[1] - r[0], r[6] - r[0]); f = f if n @ (c - b0.mean(0)) > 0 else f[:, ::-1]; fs.append(f + 7 * len(vs)); vs.append(r)
        v = np.vstack(vs); w = np.tile(q['w'][:1], (len(v), 1)); o['Stud' + s] = (v, np.vstack(fs), w)
    v, f, w = o['Skirt']; v = np.array(v); yb = o['Belt'][0][:, 1].mean(); r_ = np.hypot(v[:, 0], v[:, 1] - yb); k_ = 1 - .009 * np.clip((v[:, 2] - .932) / .008, 0, 1) / r_; v[:, 0] *= k_; v[:, 1] = yb + (v[:, 1] - yb) * k_; rim_ = v[:, 2] < .806; r_ = np.hypot(v[:, 0], v[:, 1] - yb); v[rim_, 0] *= 1 - .003 / r_[rim_]; v[rim_, 1] = yb + (v[rim_, 1] - yb) * (1 - .003 / r_[rim_]); v[rim_, 2] = np.maximum(v[rim_, 2], .803); o['Skirt'] = (v, f, w)      # the rim ends inside the wool
    dv, df, dw = o['Doublet']; dv = np.array(dv); k_ = dv[:, 2] < .952; r_ = np.hypot(dv[:, 0], dv[:, 1] - yb); dv[k_, 0] *= 1 - .011 / r_[k_]; dv[k_, 1] = yb + (dv[k_, 1] - yb) * (1 - .011 / r_[k_]); dv[k_, 2] = np.maximum(dv[k_, 2], .941); o['Doublet'] = (dv, df, dw)      # and the lower edge of the doublet under the belt, not through the skirt
    #      # the corners at the slits stay under the belt
    v, f, w = o['Skirt']; f = np.asarray(f); n = vnorm(v, f); t_ = np.clip((v[:, 2] - .775) / .17, 0, 1); iv = v - n * (.0085 - .003 * t_)[:, None]; e = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); u, c = np.unique(e, axis=0, return_counts=True); bd = {tuple(x) for x in u[c == 1]}; m = len(v); rim = [(a, b) for q in f for a, b in ((q[0], q[1]), (q[1], q[2]), (q[2], q[0])) if tuple(sorted((a, b))) in bd]
    rim = [(a, b) for a, b in rim if min(v[a, 2], v[b, 2]) < .955]; rf = np.array([x for a, b in rim for x in ((b, a, a + m), (b, a + m, b + m))]); V2 = np.vstack([v, iv]); F2 = np.vstack([f[:, ::-1] + m, rf]); k_ = np.unique(F2); mp = np.full(len(V2), -1); mp[k_] = np.arange(len(k_)); o['Lining'] = (V2[k_], mp[F2], np.vstack([w, w])[k_])      # the lining is an exact inner copy of the cloth, with the rim closed: nothing can drift apart
    dv, df, dw = o['Doublet']; df = np.asarray(df); ed = np.vstack([df[:, [0, 1]], df[:, [1, 2]], df[:, [2, 0]]]); have = {tuple(x) for x in ed}; lo_ = np.array([x for x in ed if (x[1], x[0]) not in have and dv[x, 2].max() < .965]); iu, inv = np.unique(lo_, return_inverse=True); inv = inv.reshape(-1, 2); c0 = dv[iu].mean(0)
    lv, lf, lw = o['Lining']; m = len(iu); cw = np.zeros((1, N)); cw[0, IX['B_Pelvis']] = 1; o['Lining'] = (np.vstack([lv, dv[iu], c0]), np.vstack([lf, np.c_[inv[:, 1], inv[:, 0], np.full(len(inv), m)] + len(lv)]), np.vstack([lw, dw[iu], cw])); print('floor inside the waist', len(inv), 'triangles')      # it closes the lower edge of the doublet itself: between lining and trousers nobody looks up into it
    bv_, bf_, bw_ = o['Belt']; bv_ = np.array(bv_); bf_ = np.asarray(bf_); ed = np.vstack([bf_[:, [0, 1]], bf_[:, [1, 2]], bf_[:, [2, 0]]]); have = {tuple(x) for x in ed}; op = [tuple(x) for x in ed if (x[1], x[0]) not in have]; todo = {x for e in op for x in e}; yb = bv_[:, 1].mean(); a1 = np.arctan2(bv_[:, 0], yb - bv_[:, 1]); r1 = np.hypot(bv_[:, 0], bv_[:, 1] - yb)
    while todo:                                                             # the turned-in lips of the belt: the reduction lifted them, then one looks past the belt from below
        grp, new = set(), {min(todo)}
        while new: grp |= new; new = {y for e in op for y in e if (e[0] in grp or e[1] in grp)} - grp
        g_ = np.array(sorted(grp)); todo -= grp; low_ = bv_[g_, 2].mean() < .984
        if not low_: continue
        for x in g_: near_ = np.abs((a1 - a1[x] + np.pi) % (2 * np.pi) - np.pi) < .35; R1 = r1[near_].max() - .034; bv_[x] = [np.sin(a1[x]) * R1, yb - np.cos(a1[x]) * R1, .951 if low_ else 1.016]
        print('belt lip', 'low' if low_ else 'high', len(g_))
    o['Belt'] = (bv_, bf_, bw_)
    q = body['Ring']; v = q['v'].reshape(3, -1, 12, 3); c = v.mean(2); lo_, hi = v[0, ::6].mean(1), v[2, ::6].mean(1); cc_ = c.mean((0, 1)); ax = un(hi.mean(0) - lo_.mean(0)); rr = un(c[1, ::6] - cc_); R0_ = np.linalg.norm(c[1, ::6] - cc_, axis=1)[:, None]; rows = np.stack([cc_ + ax * h + rr * (R0_ + e) for h, e in ((-.0112, -.0075), (-.008, .0042), (.008, .0042), (.0112, -.0075))]); v = rows.reshape(-1, 3); m = rows.shape[1]; f = np.array([[r * m + s, r * m + (s + 1) % m, (r + 1) * m + (s + 1) % m, (r + 1) * m + s] for r in range(3) for s in range(m)]); t = tri(f); g = (np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]) * (v[t].mean(1) - cc_)).sum(); o['Ring'] = (v, t if g > 0 else t[:, ::-1], np.tile(q['w'].mean(0), (len(v), 1)))
    q = body['Eye']; v = q['v'].reshape(2, 12, 24, 3); vs, fs = [], []
    for e in range(2): rw = np.vstack([v[e, 0, :1], v[e, 5, ::3], v[e, 11, ::3]]); i = np.arange(8); j = (i + 1) % 8; f = np.vstack([np.stack([0 * i, 1 + i, 1 + j], 1), np.stack([1 + i, 9 + i, 9 + j], 1), np.stack([1 + i, 9 + j, 1 + j], 1)]); n = np.cross(rw[f[0, 1]] - rw[f[0, 0]], rw[f[0, 2]] - rw[f[0, 0]]); f = f if n[1] < 0 else f[:, ::-1]; fs.append(f + 17 * e); vs.append(rw)
    o['Eye'] = (np.vstack(vs), np.vstack(fs), np.tile(q['w'][:1], (34, 1)))
    def pack(o, mats, path, extra):
        V = np.vstack([q[0] for q in o.values()]); of = np.cumsum([0] + [len(q[0]) for q in o.values()]); F_ = np.vstack([q[1] + a for q, a in zip(o.values(), of)]); mt = np.concatenate([np.full(len(q[1]), mats.index(n)) for n, q in o.items()]); w = np.vstack([q[2] for q in o.values()]); k = np.argsort(-w, 1)[:, :4]; w4 = np.zeros_like(w); np.put_along_axis(w4, k, np.take_along_axis(w, k, 1), 1); w4 /= np.maximum(w4.sum(1), 1e-9)[:, None]; np.savez(path, v=V, f=F_, w=w4, mat=mt, mats=np.array(mats), **extra); print(path, len(F_), 'triangles', {n: len(q[1]) for n, q in o.items()}); return len(F_)
    ex = dict(names=np.array(skel.NAMES), pos=B, R=skel.R0, parent=skel.PAR); n1 = pack(o, list(o), W1 / 'rig.npz', ex); g0 = np.load(W1 / 'bill0.npz'); q = bill['Iron']; nq = 2 * 42 * 96; fq = tri(q['f']); rest_ = fq[fq.min(1) >= nq] - nq; bl = {**bill, 'Iron': {'v': q['v'][nq:], 'f': rest_, 'w': q['w'][nq:], 'q': q['q'][nq:]}}; ob = low(bl, {**BB, 'Iron': 90}, 'w'); v, f, w = ob['Iron']; vs, fs = [v], [np.asarray(f)]
    for t in range(2):                                                    # sleeve and collar: ten sides, rims turned in to the wood
        g_ = q['v'][t * 42 * 96:(t + 1) * 42 * 96].reshape(42, 96, 3); r_ = g_[[0, 1, 40, 41]][:, np.round(np.arange(10) * 9.6).astype(int) % 96]; x_ = r_.reshape(-1, 3); i = np.arange(10); gf_ = tri(np.concatenate([np.stack([k * 10 + i, k * 10 + (i + 1) % 10, k * 10 + 10 + (i + 1) % 10, k * 10 + 10 + i], 1) for k in range(3)])); m_ = x_[gf_].mean(1); n = np.cross(x_[gf_[:, 1]] - x_[gf_[:, 0]], x_[gf_[:, 2]] - x_[gf_[:, 0]]); fs.append((gf_ if (n * (m_ * [0, 1, 1])).sum() > 0 else gf_[:, ::-1]) + sum(len(z) for z in vs)); vs.append(x_)
    ob['Iron'] = (np.vstack(vs), np.vstack(fs), np.zeros((sum(len(z) for z in vs), N)));      # the open rims of sleeve and collar end inside the wood
    bv_, bf_, bw_ = ob['Blade']; bf_ = np.asarray(bf_); ar_ = np.linalg.norm(np.cross(bv_[bf_[:, 1]] - bv_[bf_[:, 0]], bv_[bf_[:, 2]] - bv_[bf_[:, 0]]), axis=1); bf_ = bf_[ar_ > 2e-9]; key = np.round(np.sort(bv_[bf_] @ [1., 1e3, 1e6], 1), 4); bf_ = bf_[np.unique(key, axis=0, return_index=True)[1]]; print('blade without empty and doubled triangles', len(bf_)); ob['Blade'] = (bv_, bf_, bw_)
    ob = {n: (q[0], q[1], np.eye(N)[[IX['Sword']] * len(q[0])]) for n, q in ob.items()}; n2 = pack(ob, list(ob), W1 / 'bill.npz', ex); print('LOD0 body + billhook', n1 + n2)
    np.savez(W1 / 'high.npz', **{f'{n}|{c}': q[c] for n, q in body.items() for c in 'vfw'})
