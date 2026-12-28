"""shape.py <level 1|2|3> <config.json|-> <out.npz>: the shape of a far level of the vampire from the frozen LOD0. Skin (head to toes) is one welded sheet, hide, trousers, belt, webs and spines each their own; collapse in many
poses at once (qem2.py), then back onto the real surface (fit.py), backs of the cloth only where one looks at them (the linings of LOD0 are dropped), then a repair by pictures: wherever a level shows skin while LOD0 shows cloth
there, the skin goes in and the cloth out, over poses of all clips. Out: v, f, lab, w, n (corner normals), twin. Collapse and picture tools as in mm8_m468_opus."""
import collections, ctypes, json, os, re, subprocess, sys, time; import multiprocessing; from src import *; import qem2, fit as FT
from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components, dijkstra
T0 = time.time(); unit_ = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12); SKIN = ('Head', 'Ear', 'Torso', 'Arm', 'Hand', 'Leg', 'Foot', 'Mouth'); D = json.loads((H / 'levels.json').read_text())
CLIPS = ('Standing', 'Fidget', 'Walk2', 'Jog', 'Sprint', 'Attack', 'Cast', 'Hit', 'Death'); MM = {1: 3.8, 2: 9.5, 3: 23.7}
def cfg(level, f=None):
    c = json.loads(json.dumps(D[str(level)]))
    if f and f != '-':
        for k, v in json.loads(Path(f).read_text()).items(): c[k] = {**c[k], **v} if isinstance(v, dict) and k in c else v
    return c
def pick(t, n, d): return next((v for k, v in t.items() if re.match(k, n)), d)
def poses(fine=False, q=(.12, .37, .62, .87)):
    o = []
    for k in CLIPS: n = len(CLP[k + '|R']); o += [(k, i) for i in (range(n) if fine else sorted({int(n * x) for x in ((.3,) if k == 'Standing' else q)}))]
    return o
def posed(X, Wt, ps):
    o = []
    for k, i in ps:
        if k is None: o.append(X); continue
        R, p = CLP[k + '|R'][i], CLP[k + '|p'][i]; A = R @ BR.transpose(0, 2, 1); t = p - np.einsum('jab,jb->ja', A, Bp); o.append(np.einsum('vj,jab,vb->va', Wt, A, X, optimize=True) + Wt @ t)
    return np.array(o)
def lib(name):
    so = P / f'work/reduce/tmp/{name}.so'
    if not so.exists() or so.stat().st_mtime < (H / f'{name}.c').stat().st_mtime: subprocess.run(['gcc', '-O3', '-march=native', '-fopenmp', '-shared', '-fPIC', str(H / f'{name}.c'), '-o', str(so), '-lm'], check=True)
    return ctypes.CDLL(str(so))
ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p)
def cam(az, el): z, e = np.radians(az), np.radians(el); d = -np.array([np.sin(z) * np.cos(e), -np.cos(z) * np.cos(e), np.sin(e)]); u = unit_(np.cross(d, [0, 0, 1])); return np.ascontiguousarray(np.concatenate([d, u, np.cross(u, d)]))
def seen(X, F, Wt, ps, step):
    L_ = lib('seen'); a = np.ascontiguousarray([cam(az + e, e) for e in (-60, -35, -12, 5, 25, 50, 80) for az in range(0, 360, 36)]); F = np.ascontiguousarray(F, np.int32); out = np.zeros(len(F), np.int32)
    for q in ps: x = np.ascontiguousarray(posed(X, Wt, [q])[0], float); L_.seen(ptr(x), ptr(F), len(F), ptr(a), len(a), ctypes.c_double(step), ptr(out))
    return out
def seen0():
    f = P / 'work/reduce/seen0.npy'
    if not f.exists(): np.save(f, seen(V, FC, W, poses(True)[::3], .003))
    return np.load(f)
VIEWS = [cam(a, 8 if a % 90 else 2) for a in range(0, 360, 45)] + [cam(a, 50) for a in (20, 140, 260)]; G = (('skin', 'Head|Ear|Torso|Arm|Hand|Leg|Foot|Mouth|Teeth|Gum|Eye|Tongue|Cap'), ('trousers', 'Trousers'), ('hide', 'Vest|Tufts'), ('belt', 'Belt|Clasp'), ('web', 'Web'), ('spine', 'Spine'))
gid = lambda lab: np.array([next(i for i, (_, r) in enumerate(G) if re.match(r, str(n))) for n in lab] + [-1]); GI = {n: i for i, (n, _) in enumerate(G)}
def idmap(x, f, d, step, lo, w, h): o = np.zeros(w * h, np.int32); lib('idmap').idmap(ptr(x), ptr(f), len(f), ptr(d), ctypes.c_double(step), ptr(lo), int(w), int(h), ptr(o)); return o
def core(m, n):
    c = m.copy()
    for _ in range(n): c = c & np.roll(c, 1, 0) & np.roll(c, -1, 0) & np.roll(c, 1, 1) & np.roll(c, -1, 1)
    return c
BADP = (('skin', 'trousers'), ('skin', 'hide'), ('skin', 'belt'), ('trousers', 'belt'), ('hide', 'web'), ('skin', 'web'), ('web', 'hide'), ('web', 'skin'), ('hide', 'skin'), ('trousers', 'hide'), ('hide', 'trousers'))
_J = {}
def depth(x, f, i, d, px): t = x[f[i]]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); Q = d.reshape(3, 3); o = px @ Q[1:]; return ((t[:, 0] - o) * n).sum(1) / np.minimum(n @ Q[0], -1e-12)
def pics(a):
    """for one pose: pixels of each new face that stand well inside another part of LOD0, although the level has that part too, close behind: poked through. lost: the same without the last condition"""
    q, step, ero = a; x, f, g1, w = _J['x'], _J['f'], _J['g'], _J['w']; x0 = np.ascontiguousarray(posed(V, W, [q])[0], float); x1 = np.ascontiguousarray(posed(x, w, [q])[0], float); f0 = np.ascontiguousarray(FC, np.int32); f1 = np.ascontiguousarray(f, np.int32); out = np.zeros((len(BADP), len(f)), np.int32); lost = np.zeros(len(BADP), int); xor = area = 0; of = {m: np.flatnonzero(g1[:-1] == GI[m]) for m in {m for _, m in BADP}}
    for d in VIEWS:
        p = np.r_[x0, x1] @ d.reshape(3, 3)[1:].T; lo = np.ascontiguousarray(p.min(0) - step); wd, h = (np.ptp(p, axis=0) / step + 4).astype(int); i1 = idmap(x1, f1, d, step, lo, wd, h); a0, a1 = _J['g0'][idmap(x0, f0, d, step, lo, wd, h)].reshape(h, wd), g1[i1].reshape(h, wd); i1 = i1.reshape(h, wd); area += (a0 >= 0).sum(); xor += ((a0 >= 0) != (a1 >= 0)).sum(); own = {}
        for b, (n, m) in enumerate(BADP):
            k = (a1 == GI[n]) & core(a0 == GI[m], ero)
            if not k.any(): continue
            lost[b] += k.sum()
            if m not in own: own[m] = idmap(x1, np.ascontiguousarray(f1[of[m]]), d, step, lo, wd, h).reshape(h, wd)
            k &= own[m] >= 0; r, c = np.nonzero(k)
            if not len(r): continue
            at = lo + (np.c_[c, r] + .5) * step; dz = depth(x1, f1, of[m][own[m][r, c]], d, at) - depth(x1, f1, i1[r, c], d, at); z = dz < .035; np.add.at(out[b], i1[r[z], c[z]], 1)
    return out, xor, area, lost
def compare(x, f, lab, w, ps, step, ero=2, n=8):
    _J.update(x=x, f=f, g=gid(lab), w=w, g0=gid(FN))
    with multiprocessing.get_context('fork').Pool(n) as p: r = p.map(pics, [(q, step, ero) for q in ps], 1)
    global LOST; LOST = sum(z[3] for z in r); return np.sum([z[0] for z in r], 0), [z[0] for z in r], 100 * sum(z[1] for z in r) / sum(z[2] for z in r)
def normals_v(x, t): fn = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]); vn = np.zeros_like(x); [np.add.at(vn, t[:, i], fn) for i in range(3)]; return unit_(vn)
def loops(f):
    """closed chains of open edges, against the winding of the faces; small ones first where they touch"""
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); s = {(int(a), int(b)) for a, b in e}; nx = {}; [nx.setdefault(b, []).append(a) for a, b in sorted(s) if (b, a) not in s]; o = []
    while nx:
        a = next(iter(nx)); l = [a]
        while True:
            b = nx[l[-1]].pop() if l[-1] in nx else None
            if b is None: break
            if not nx[l[-1]]: del nx[l[-1]]
            if b in l: k = l.index(b); o.append(l[k:]); l = l[:k + 1]
            else: l.append(b)
            if len(l) == 1 and l[0] not in nx: break
    return [l for l in o if len(l) > 2]
def tufts(n, x, t, lab):
    """the n tufts that show most, each one leaf: root edge and tip"""
    k = np.flatnonzero(FN == 'Tufts'); f = FC[k]; key = np.unique(np.round(V * 2e4).astype(int), axis=0, return_inverse=True)[1].ravel(); m = key.max() + 1; g = key[f]; _, l = connected_components(coo_matrix((np.ones(len(g) * 2), (np.r_[g[:, 0], g[:, 0]], np.r_[g[:, 1], g[:, 2]])), shape=(m, m)), False); l = l[g[:, 0]]; hv = np.unique(FC[FN == 'Vest']); tr = cKDTree(V[hv]); o = []
    for c in np.unique(l):
        ff = f[l == c]; u = np.unique(ff); p = V[u]; d = tr.query(p)[0]; tip = u[np.argmax(np.linalg.norm(p - p[np.argsort(d)[:2]].mean(0), axis=1))]; a = u[np.linalg.norm(V[u] - V[tip], axis=1) > .45 * np.linalg.norm(V[u] - V[tip], axis=1).max()]
        if len(a) < 2: continue
        q = V[a]; i, j = np.unravel_index(np.argmax(np.linalg.norm(q[:, None] - q[None], axis=2)), (len(a), len(a))); tri = [a[i], a[j], tip]; n0 = np.cross(V[tri[1]] - V[tri[0]], V[tri[2]] - V[tri[0]]); area = np.linalg.norm(n0) / 2; o.append((area * np.linalg.norm(V[tip] - q[[i, j]].mean(0)), tri))
    o.sort(key=lambda z: -z[0]); return np.array([z[1] for z in o[:n]])
def bare(x, t, w, ps):
    """per triangle: 6 mm pixels in which its back is the first thing seen and no front follows within 25 mm (holes.c), 14 directions, summed over the poses"""
    L_ = ctypes.CDLL(str(P / 'work/reduce/tmp/holes.so')); D_ = np.array([cam(a, e) for e in (-25, 5, 25) for a in range(0, 360, 45)] + [cam(0, 60), cam(180, 60)]); o = np.zeros(len(t), np.int32); f = np.ascontiguousarray(t, np.int32); r = ctypes.c_long(); q = lambda a: a.ctypes.data_as(ctypes.c_void_p)
    for y in posed(x, w, ps): y = np.ascontiguousarray(y); L_.holes(q(y), q(f), len(f), q(D_), len(D_), ctypes.c_double(.006), ctypes.c_double(.025), q(o), ctypes.byref(r))
    return o
def build(level, c, verbose=True):
    say = print if verbose else (lambda *a: None); s0 = seen0(); names = sorted(set(FN)); keep = [n for n in names if not pick(c['drop'], n, False)]; F = FC; sk = np.isin([n.split('.')[0] for n in FN], SKIN)
    # hidden skin goes, but a strip of it stays round everything that is ever seen
    dt = cKDTree(V[F[sk & (s0 > 0)]].mean(1)).query(V[F].mean(1))[0]; use = np.isin(FN, keep) & ~(sk & (s0 == 0) & (dt > c.get('strip', .03))); say('hidden skin faces left out', int((np.isin(FN, keep) & ~use).sum())); F, N = FC[use], FN[use]
    # a lining hangs on the rim of its cloth: one sheet with it
    grp = np.array(['skin' if n.split('.')[0] in SKIN else c.get('sheet', {}).get(n, n) for n in N]); gk = np.unique(grp, return_inverse=True)[1]; lab = np.array([keep.index(n) for n in N])
    corner = np.c_[np.repeat(gk, 3), (V[F.ravel()] * 2e4).round().astype(int)]; u, first, inv = np.unique(corner, axis=0, return_index=True, return_inverse=True); f = inv.reshape(-1, 3); vi = F.ravel()[first]; X = V[vi].copy(); Wt = W[vi].copy(); ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); f, lab = f[ok], lab[ok]
    if c.get('caps'):                                          # mouth and eyes closed by a sheet; the paint shows what lies behind it
        hd = lab == keep.index('Head'); m_ = len(X); cc = connected_components(coo_matrix((np.ones(3 * len(f)), (f[:, [0, 1, 2]].ravel(), f[:, [1, 2, 0]].ravel())), shape=(m_, m_)), False)[1][f[:, 0]]; big = np.bincount(cc[hd]).argmax(); go = hd & (cc != big) & (np.bincount(cc, minlength=cc.max() + 1)[cc] < 40); f, lab = f[~go], lab[~go]; hd = lab == keep.index('Head')
        for l in loops(f[np.isin(np.arange(len(f)), np.flatnonzero(hd))]):
            q = X[l].mean(0)
            if q[1] < -.15 and q[2] > 1.6: X = np.r_[X, q[None] + [0, -.004 if q[2] > 1.74 else .012, 0]]; Wt = np.r_[Wt, Wt[l].mean(0)[None]]; e = len(X) - 1; f = np.r_[f, [[l[i], l[(i + 1) % len(l)], e] for i in range(len(l))]]; lab = np.r_[lab, [keep.index('Head')] * len(l)]; say('   closed', q.round(3), len(l))
    for n_, m_ in c.get('close', {}).items():                  # holes in the cloth too small for this level
        for i in [i for i, n in enumerate(keep) if re.match(n_, n)]:
            for l in loops(f[lab == i]):
                if len(l) <= m_: X = np.r_[X, X[l].mean(0)[None]]; Wt = np.r_[Wt, Wt[l].mean(0)[None]]; e = len(X) - 1; f = np.r_[f, [[l[k], l[(k + 1) % len(l)], e] for k in range(len(l))]]; lab = np.r_[lab, [i] * len(l)]
    PS = posed(X, Wt, [(None, 0)] + poses(q=(.2, .5, .8))); wt = np.array([pick(c['weight'], n, 1.) for n in keep]) ** 2; least = np.array([pick(c['least'], n, 4) for n in keep]); M = qem2.Mesh(X, f, lab, Wt, np.ones(len(X), bool), PS, wt, least, comp_least=c.get('comp', 4), crease=np.array([n in c.get('sheet', {}) for n in keep]), loose=np.array([bool(pick(c.get('loose', {}), n, False)) for n in keep])); n0 = M.n; reserve = c.get('twin_max', 0) + c.get('tufts', 0) * 2; cost = M.run(c['target'] - reserve); x, t, lb, w, idx = M.result(); say(f'LOD{level} {n0} -> {len(t)} last cost {cost:.2e} {time.time() - T0:.0f} s', dict(collections.Counter(re.sub(r"\.[LR]$", "", keep[i]) for i in lb)))
    lab_ = np.array([keep[i] for i in lb]); base = lambda a: np.array([n.split('.')[0] for n in a])
    for pt_, cap in c['fit'].items():                          # back onto the real surface: limbs keep their thickness, cloth its width
        k = np.array([bool(re.match(pt_, n)) for n in lab_]); src = V[FC[np.array([bool(re.match(pt_, n)) for n in FN]) & (s0 > 0)]]; us = np.unique(t[k]); a, b, d0, d1 = FT.fit(x, t[k], src, n=c.get('fit_n', 9000), rounds=6, stiff=c.get('stiff', .06), cap=cap); i = cKDTree(a).query(x[us])[1]; x[us] = b[i]; say(f'   fit {pt_[:24]} {d0 * 1000:.1f} -> {d1 * 1000:.1f} mm')
    if c.get('thin'):                                          # the thighs inside the trousers, seen through a tear at most
        k = np.unique(t[base(lab_) == 'Leg']); k = k[(x[k, 2] > .53) & (x[k, 2] < .97)]; vn = normals_v(x, t[np.isin(base(lab_), ['Leg', 'Torso', 'Foot'])]); x[k] -= vn[k] * c['thin'] * np.clip((x[k, 2] - .5) / .1, 0, 1)[:, None]; say('   thighs thinner', len(k))
    if c.get('tuck'):                                          # trousers stay behind the belt
        k = np.char.startswith(lab_, 'Trousers'); us = np.unique(t[k]); bt = np.unique(t[lab_ == 'Belt']); vn = normals_v(x, t[lab_ == 'Trousers']); ce = x[bt].mean(0); r_ = np.linalg.norm(x[bt][:, :2] - ce[:2], axis=1); a = np.arctan2(x[bt][:, 1] - ce[1], x[bt][:, 0] - ce[0]); n_ = 0
        for v in us:
            q = np.arctan2(x[v, 1] - ce[1], x[v, 0] - ce[0]); e = np.abs((a - q + np.pi) % (2 * np.pi) - np.pi); j = np.argsort(e)[:8]; lo_, hi_ = x[bt[j], 2].min(), x[bt[j], 2].max()
            if x[v, 2] > lo_ - .004: h = x[v, :2] - ce[:2]; l = np.linalg.norm(h); x[v, :2] = ce[:2] + h * min(1, (r_[j].min() - c['tuck']) / l); x[v, 2] = min(x[v, 2], (lo_ + hi_) / 2); n_ += 1
        say('   trousers tucked behind the belt', n_)
    if c.get('tufts'): tf = tufts(c['tufts'], x, t, lab_); a = np.r_[tf, tf[:, ::-1]]; us, i_ = np.unique(a, return_inverse=True); t = np.r_[t, i_.reshape(-1, 3) + len(x)]; x = np.r_[x, V[us]]; w = np.r_[w, W[us]]; lab_ = np.r_[lab_, ['Tufts'] * len(a)]
    twin = np.zeros(len(t), bool); step = MM[level] / 1000 / 2 * c.get('fine', 1); ps = poses()
    inn = np.array([bool(re.match('VestIn|TrousersIn', n)) for n in lab_])      # a lining goes the way of its cloth
    # pictures: skin in, cloth out, until no part shows where LOD0 shows the one over it
    out_, in_ = c.get('push', (.5, 1.)); best = None; lim = c.get('push_max', .014); mv = np.zeros(len(x)); x00 = x.copy()
    can = np.flatnonzero([bool(re.match(c.get('twins', '$'), n)) for n in lab_]); tb, lb_ = t, lab_
    for r in range(c.get('rounds', 14)):
        bad, _, xo = compare(x, tb, lb_, w, ps, step, c.get('ero', 4)); tot = int(bad[:7].sum()); lost_ = LOST.copy(); say(f'   round {r}: ' + ', '.join(f'{a} in {b} {int(z.sum())}' for (a, b), z in zip(BADP, bad) if z.sum()), f'| outline {xo:.1f} % | parts smaller: ' + ', '.join(f'{b} {int(z)}' for (a, b), z in zip(BADP, lost_) if a in ('skin', 'hide') and z > 99))
        if best is None or tot + 6 * xo < best[0]: best = (tot + 6 * xo, x.copy(), r)
        if tot < 12 or r > best[2] + 2: break
        vn = normals_v(x, t[~inn]); vi_ = np.setdiff1d(t[inn], t[~inn]); vn[vi_] = -normals_v(x, t[inn])[vi_]; d = np.zeros((len(x), 3)); amp = MM[level] / 1000 * .35
        for (a, b), z in zip(BADP[:7], bad[:7]):
            h_ = np.flatnonzero(z > 0)
            if not len(h_): continue
            g_ = gid(lb_)[:-1]; ov = np.unique(tb[g_ == GI[b]]); tr = cKDTree(x[ov])
            for q in h_:
                s_ = min(1., .3 + z[q] / 12) * amp
                if a != 'web':
                    for v in tb[q]: d[v] = min(d[v], -vn[v] * s_ * in_, key=lambda y: -np.linalg.norm(y)) if np.linalg.norm(d[v]) < s_ else d[v]
                y = x[tb[q]].mean(0)
                for v in ov[tr.query_ball_point(y, c.get('reach', .05))] if len(ov) else ():
                    if b != 'web' and np.linalg.norm(d[v]) < s_ * out_: d[v] = vn[v] * s_ * out_
        x = x + d; q = x - x00; l = np.linalg.norm(q, axis=1, keepdims=True); x = x00 + q * np.minimum(1, lim / np.maximum(l, 1e-9))
    if best:
        x = best[1]; bad, _, _ = compare(x, t, lab_, w, poses(True)[::6], step, c.get('ero', 4)); g_ = sum(z for (a, b), z in zip(BADP, bad) if (a, b) == ('hide', 'skin')); cut = np.isin(lab_, ['Vest', 'VestIn']) & (g_ > c.get('cut', 60)); say('   cloth over bare skin cut away', int(cut.sum()), g_[cut].tolist()); t, lab_, inn = t[~cut], lab_[~cut], inn[~cut]; twin = twin[~cut]; can = np.flatnonzero([bool(re.match(c.get('twins', '$'), n)) for n in lab_])
    if c.get('skin_cut'):                                      # hidden skin that only ever shows through the cloth goes
        st_ = MM[2] / 2000
        for _ in range(3):
            q_ = poses(True)[::5]; bad, _, _ = compare(x, t, lab_, w, q_, st_, 3); g_ = sum(z for (a, b), z in zip(BADP, bad) if a == 'skin'); al = seen(x, t, w, q_, st_); cut = np.isin(base(lab_), ['Leg', 'Torso', 'Arm', 'Cap']) & (g_ > 20) & (g_ > c['skin_cut'] * al * 11 / 70); say('   skin that shows through cloth cut away', int(cut.sum()), 'left', int(g_[~cut].sum())); t, lab_, inn, twin = t[~cut], lab_[~cut], inn[~cut], twin[~cut]
            if not cut.any(): break
        can = np.flatnonzero([bool(re.match(c.get('twins', '$'), n)) for n in lab_])
    if c.get('twins'):
        # backs of the cloth, where a back is looked at (its pictures: the face itself seen from behind before anything else)
        o_ = bare(x, t, w, poses(q=(.1, .3, .5, .7, .9)))[can]; k = np.flatnonzero(o_ > c.get('twin_px', 20)); k = k[np.argsort(-o_[k])][:c['twin_max']]; say(f'   backs wanted {int((o_ > c.get("twin_px", 20)).sum())}, taken {len(k)}, least looked at {int(o_[k].min()) if len(k) else 0}'); add = can[k]
        tw = t[add]; us, i_ = np.unique(tw, return_inverse=True); vn = normals_v(x, t); i_ = i_.reshape(-1, 3) + len(x); x = np.r_[x, x[us] - vn[us] * .0012]; w = np.r_[w, w[us]]; t = np.r_[t, i_[:, ::-1]]; flip = {'Vest': 'VestIn', 'VestIn': 'Vest', 'Trousers': 'TrousersIn', 'TrousersIn': 'Trousers'}; lab_ = np.r_[lab_, [flip.get(n, n) for n in lab_[add]]]; twin = np.r_[twin, np.ones(len(add), bool)]
    o_ = seen(x, t, w, poses(True)[1::3], c.get('prune', .003)); k = o_ > c.get('prune_px', 0); say('   never seen', dict(collections.Counter(lab_[~k]).most_common(12)), int((~k).sum())); t, lab_, twin = t[k], lab_[k], twin[k]; us, i_ = np.unique(t, return_inverse=True); x, w, t = x[us], w[us], i_.reshape(-1, 3)
    top = np.argsort(-w, 1)[:, :4]; q = np.take_along_axis(w, top, 1); q[q < .02] = 0; q /= q.sum(1, keepdims=True); w = np.zeros_like(w); np.put_along_axis(w, top, q, 1)
    fn = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]); un = unit_(fn); gp = np.array(['skin' if n in SKIN else n for n in base(lab_)]); key = np.unique(np.c_[t.ravel(), np.unique(np.c_[gp, twin.astype(str)], axis=0, return_inverse=True)[1].ravel().repeat(3)], axis=0, return_inverse=True)[1].reshape(-1, 3); at = {}; n = np.zeros((len(t), 3, 3)); cs = np.cos(np.radians(c.get('angle', 80)))
    for i, k in enumerate(key): [at.setdefault(a, []).append(i) for a in k]
    for i, k in enumerate(key):
        for j in range(3): q = np.array(at[k[j]]); s = fn[q[un[q] @ un[i] > cs]].sum(0); l = np.linalg.norm(s); n[i, j] = s / l if l > 1e-14 else un[i]
    return dict(v=x, f=t, lab=lab_, w=w, n=n, twin=twin)
if __name__ == '__main__':
    lv = int(sys.argv[1]); c = cfg(lv, sys.argv[2]); r = build(lv, c); np.savez_compressed(sys.argv[3], **{**r, 'lab': r['lab'].astype('U12')}); print(f"LOD{lv} {len(r['f'])} triangles, backs {int(r['twin'].sum())}", dict(collections.Counter(re.sub(r'\.[LR]$', '', n) for n in r['lab']).most_common()), f'{time.time() - T0:.0f} s')
