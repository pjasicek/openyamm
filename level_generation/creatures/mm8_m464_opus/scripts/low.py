"""Step 1g: the game mesh (LOD0), built from the same functions as the detailed one: grids for tubes, quadric reduction for skin, jacket, top and trousers, every opening lined and closed. Writes work/low.npz."""
import subprocess
import garments as G, boots as BO, hair as HR
from limb import *
from boots import tuck
GREEN, BLACK, LEATHER = G.GREEN, G.BLACK, G.LEATHER; L = Mesh(); PI = math.pi
VP = P.parent / 'claude_shared/meshlab_venv/bin/python'; JOB = {}
def job(n, v, f, target, q=None, bw=2.): JOB.update({n + '|v': np.asarray(v, float), n + '|f': np.asarray(tri(f), 'i4'), n + '|q': 1 + .02 * np.sin(np.asarray(v)[:, 2] * 300) if q is None else q, n + '|n': np.array([target, bw])})
def keep_side(v, f, d): v, f = clip(v, tri(np.asarray(f)), d); return v, f
class loops:
    """eyelids and lips as closed loops of quads laid on the detailed face, tied to the reduced skin round them"""
    def __init__(s):
        S = s.S = json.loads((P / 'scripts/face.json').read_text()); s.k = S['k']; s.tip = float(json.loads((P / 'work/face_tip.json').read_text())); W = {c.get('name'): np.array(c['to'], float) for c in S['wrap']}; v, f, _ = G.H_.p['Skin']; s.T = Tree(v, tri(np.asarray(f))); g = S['globe']
        def globe(x, z): r = ((x - g['hw'] * s.k) / g['r'][0] * 1e3) ** 2 + ((z - s.z(g['py'])) / g['r'][2] * 1e3) ** 2; return s.tip + (g['front'] + g['r'][1] * (1 - np.sqrt(np.clip(1 - r, 0, 1)))) * 1e-3
        up, lo, fold = spline(W['upper lid'], 11), spline(W['lower lid'], 11), spline(np.array(S['lidfold'][0], float), 11); sn = np.sin(np.linspace(0, PI, 11)); oc, ic = up[0], up[-1]
        def ring(u, l, a, b): return np.vstack([[[oc[0] - a, oc[1] - .25 * a]], u[1:-1], [[ic[0] + b, ic[1] + .1 * b]], l[1:-1][::-1]])
        dn = lambda d: lo + np.c_[0 * sn, d * sn ** .6]; uu = lambda d: fold + np.c_[0 * sn, -d * sn ** .5]; E = [ring(up + [0, 2.5], lo - [0, 2.5], -2.5, -2.5), ring(up, lo, 0, 0), ring(up * .5 + fold * .5, dn(4), 5, 3), ring(fold + [0, 1.], dn(11), 11, 6), ring(uu(4), dn(20), 15, 9), ring(uu(15), dn(32), 25, 14)]
        s.eye = []
        for i, r in enumerate(E):
            x, z = (640 - r[:, 0]) * s.k, s.z(r[:, 1]); y = globe(x, z) + (.0010 if i == 0 else -.0009) if i < 2 else s.ray(x, z); s.eye.append(np.c_[x, y, z])
        mt, ms, ml = (spline(W[n], 10) for n in ('mouth top', 'stomion', 'mouth low')); c = np.array([567., 670.]); t = np.sin(np.linspace(0, PI / 2, 10)) ** .6
        def lring(u, l, a): u, l = u[1:], l[1:]; left = np.vstack([[[c[0] - a, c[1]]], u]); r = np.vstack([left, (left[:-1] * [-1, 1] + [1280, 0])[::-1], (l[:-1] * [-1, 1] + [1280, 0]), l[::-1]]); return r
        o = lambda q, d: q + np.c_[0 * t, d * t]; M = [lring(ms, ms, -2), lring(ms * .45 + mt * .55, ms * .5 + ml * .5, -.5), lring(mt, ml, 1.5), lring(o(mt, -4), o(ml, 5), 6), lring(o(mt, -14), o(ml, 16), 15)]; s.mouth = []
        for i, r in enumerate(M):
            x, z = (640 - r[:, 0]) * s.k, s.z(r[:, 1]); y = s.ray(x, z)
            if i: y[19:] = (y * .5 + (np.roll(y, 1) + np.roll(y, -1)) * .25)[19:]
            s.mouth.append(np.c_[x, y, z])
        a = s.mouth[1][:, 1]; m = np.r_[a[0], (a[1:18] + a[35:18:-1]) / 2, a[18]]; m = np.convolve(np.pad(m, 2, mode='edge'), [.1, .2, .4, .2, .1], 'valid') + .0030 * np.sin(np.linspace(0, PI, 19)) ** .5 + .0006; s.mouth[0][:, 1] = np.r_[m, m[17:0:-1]]     # the line between the lips: an even groove
        s.sets = [np.array(s.eye), np.array(s.eye) * [-1, 1, 1], np.array(s.mouth)]
    def z(s, py): return s.S['z0'] - (py - 556) * s.k
    def ray(s, x, z):
        r = np.stack([s.T.ray(np.c_[x + a, np.full(len(x), -.6), z + b], [0, 1, 0])[0] - .6 for a, b in ((.00001, .00001), (.0004, 0), (-.0004, 0), (0, .0004), (0, -.0004))]); r[~np.isfinite(r)] = np.nan; return np.nanmedian(r, 0)
    def cut(s, v, f, q):
        """takes the regions out of the detailed skin, a little outside their last loop"""
        d = np.full(len(v), .01); fr = v[:, 1] < s.tip + .085
        for R in s.sets:
            o = R[-1][:, [0, 2]]; c = o.mean(0); r = o - c; o = c + r * (1 + .0016 / np.linalg.norm(r, axis=1))[:, None]; p = v[:, [0, 2]]; a, b = o, np.roll(o, -1, 0); t = np.clip(((p[:, None] - a) * (b - a)).sum(2) / ((b - a) ** 2).sum(1), 0, 1); e = np.linalg.norm(p[:, None] - (a + t[..., None] * (b - a)), axis=2).min(1); e = np.where(Poly(o).has(p), -e, e); d = np.where(fr, np.minimum(d, e), d)
        n = len(v); qv = Tree(v, tri(np.asarray(f))); v2, f2 = clip(v, f, d); from scipy.spatial import cKDTree; q2 = q[cKDTree(v).query(v2)[1]]
        import scipy.sparse as sp; e = edges([list(x) for x in f2]); _, lb = sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(e)), e.T), (len(v2),) * 2)); big = np.bincount(lb).argmax(); f2 = np.asarray(f2); v3, f3, q3 = compact(v2, f2[lb[f2[:, 0]] == big], q2); return v3, np.array(f3), q3
    def join(s, v, f):
        V, F = [np.asarray(v)], [list(map(int, x)) for x in f]; n = len(v); bl = border(np.asarray(f)); E_ = {(q[i], q[(i + 1) % 3]) for q in F for i in range(3)}
        for l in bl:                                         # a pinhole the reduction left
            if len(l) < 7: l = [int(i) for i in l]; l = l[::-1] if (l[0], l[1]) in E_ else l; F += [[l[0], l[i], l[i + 1]] for i in range(1, len(l) - 1)]; print('closed a hole of', len(l))
        for R in s.sets:
            K = R.shape[1]; o = n; V.append(R.reshape(-1, 3)); n += R.size // 3; c = R[-1].mean(0); l = min((l for l in bl if len(l) > 6), key=lambda l: np.linalg.norm(V[0][l].mean(0) - c)); an = lambda p: np.arctan2((p[:, 2] - c[2]) * 1.6, p[:, 0] - c[0]); l = np.array(l); vl = V[0][l]
            if np.sum(np.cross(np.c_[vl[:, [0, 2]] - c[[0, 2]], 0 * vl[:, 0]], np.c_[np.roll(vl, -1, 0)[:, [0, 2]] - c[[0, 2]], 0 * vl[:, 0]])[:, 2]) < 0: l = l[::-1]
            rr = np.arange(K); ol = R[-1]
            if np.sum(np.cross(np.c_[ol[:, [0, 2]] - c[[0, 2]], 0 * rr], np.c_[np.roll(ol, -1, 0)[:, [0, 2]] - c[[0, 2]], 0 * rr])[:, 2]) < 0: rr = rr[::-1]
            fs = [[o + r * K + rr[i], o + (r + 1) * K + rr[i], o + (r + 1) * K + rr[(i + 1) % K], o + r * K + rr[(i + 1) % K]] for r in range(len(R) - 1) for i in range(K)]
            A = V[0][l]; B = ol[rr]; j0 = int(np.linalg.norm(A - B[0], axis=1).argmin()); l = np.roll(l, -j0); A = V[0][l]; i = j = 0; ob = o + (len(R) - 1) * K      # zip the two borders
            while i < K or j < len(l):
                da = np.linalg.norm(B[(i + 1) % K] - A[j % len(l)]) if i < K else 9; db = np.linalg.norm(A[(j + 1) % len(l)] - B[i % K]) if j < len(l) else 9
                if da < db: fs.append([ob + rr[i % K], int(l[j % len(l)]), ob + rr[(i + 1) % K]]); i += 1
                else: fs.append([ob + rr[i % K], int(l[j % len(l)]), int(l[(j + 1) % len(l)])]); j += 1
            F += fs
        V = np.vstack(V); F = tri(F); _, i, inv = np.unique(np.round(V, 7), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); F = inv[F]; V = V[i]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; nr = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); print('loops: border', [(len(q)) for q in border(F)], 'faces', len(F)); return V, F
# --- skin: what the hair and the clothes hide goes
hv, hf, _ = G.H_.p['Skin']; hf = tri(np.asarray(hf)); a = HR.azh(hv); d = -(hv[:, 2] - HR.zmin(hv) - np.interp(a, [50, 60, 95, 105, 135, 145], [.028, .034, .034, .060, .060, .034])) ; ear = (np.abs(hv[:, 0]) > .062) & (np.abs(hv[:, 1] + .005) < .045); d = np.where(ear, .01, d); d = np.where((hv[:, 2] < 1.52) & (a < 100), .01, d); hv, hf = clip(hv, hf, d); S = G.J
S_ = json.loads((P / 'scripts/face.json').read_text()); px = lambda x, y: np.array([(x - 640) * S_['k'], 0, S_['z0'] - (y - 556) * S_['k']])
q = np.full(len(hv), .35); fr = hv[:, 1] < -.06; ax = np.abs(hv[:, 0])
for (x, y), r, w in (((543, 456), .0165, 6.), ((640, 668), .023, 6.), ((590, 668), .012, 4.5), ((640, 575), .017, 4.4), ((640, 500), .016, 2.2), ((588, 588), .016, 3.6), ((600, 535), .016, 3.0), ((540, 405), .022, 2.0), ((640, 780), .032, 2.0), ((560, 740), .030, 2.0), ((490, 600), .045, 1.7), ((470, 690), .032, 2.4)):
    c = px(x, y); dd = np.hypot(ax - abs(c[0]), hv[:, 2] - c[2]); q = np.where(fr, np.maximum(q, w * np.exp(-(dd / r) ** 2)), q)
q = np.where((ax > .062) & (hv[:, 2] > 1.49) & (hv[:, 1] > -.04), 1.9, q); q = np.where((ax > .035) & (hv[:, 2] < px(0, 660)[2]) & (hv[:, 2] > px(0, 820)[2]) & (hv[:, 1] < .01), np.maximum(q, 1.5), q); RG = loops(); hv, hf, q = RG.cut(hv, hf, q); job('Head', hv, hf, 2170, q, .5)
JT_ = {str(n): j for n, j in zip(G.rg['bn'], G.rg['JT'])}
for k in 'LR':
    v, f, _ = G.H_.p['Hand.' + k]; A = G.ARM[k]; x, _, _ = A.local(v); v, f = clip(v, tri(np.asarray(f)), x - (A.Lw - .024)); J = G.J; tip = np.min([np.linalg.norm(v - J[f'finger{i}-{j}.{k}'], axis=1) for i in range(1, 6) for j in (1, 2, 3)], axis=0); te = np.min([np.linalg.norm(v - JT_[f'finger{i}-3.{k}'], axis=1) for i in range(1, 6)], axis=0); q = .5 + 1.0 * np.exp(-(tip / .012) ** 2) + 4.5 * np.exp(-(te / .009) ** 2); job('Hand.' + k, v, f, 780, q, 1.)
# --- jacket: outer shell without small relief
e, c, h, u, a, up = G.fields(G.jv, G.jw); ja = G.jacket_off(G.jv, e, c, h, u, a, up, None) + .0009; jo = G.jv + G.jn * ja[:, None]; q = .7 + .8 * np.exp(-(np.minimum(np.abs(e - G.TRIM), np.abs(c - .014 - .022 * up)) / .006) ** 2); job('Jacket', jo, G.jf, 1080, q, 3.)
tq, tn, tf, ta = G.TOPQ; o = G.top_off(ta, tq[:, 2], False) + .0008; to = tq + tn * o[:, None]; to[:, 1] -= G.hug(tq); job('Top', to, tf, 420, None, 12.)
# --- trousers
tv, tn, tf = G.TROQ; o = G.trouser_off(tv, False)[0] + .0018; tp = tuck(tv + tn * o[:, None], .0060); kz = .59; q = .6 + 1.1 * np.exp(-((tv[:, 2] - .565) / .07) ** 2) + .7 * np.exp(-((tv[:, 2] - .88) / .05) ** 2); job('Trousers', tp, tf, 1080, q, 4.)
np.savez(P / 'work/_job.npz', **JOB); print(subprocess.run([str(VP), str(P / 'scripts/reduce.py'), str(P / 'work/_job.npz')], capture_output=True, text=True).stdout); R = np.load(P / 'work/_job.npz'); red = lambda n: (R[n + '|rv'], R[n + '|rf'].astype('i4'))
TIP_ = float(json.loads((P / 'work/face_tip.json').read_text())); SK = (.80, .62, .54); L.add('Head', *RG.join(*red('Head')), SK)
for k in 'LR': L.add('Hand.' + k, *red('Hand.' + k), SK)
for k, sx in (('L', 1), ('R', -1)):                           # eyes: only the part the lids can show
    g_ = S_['globe']; ic, gc = px(*[640 - g_['iris'][0], g_['iris'][1]]) * [-sx, 0, 1], px(640 - g_['hw'], g_['py']) * [-sx, 0, 1]; tip_ = TIP_; an = np.linspace(0, 2 * PI, 12, endpoint=False); dr = np.c_[np.cos(an), 0 * an, np.sin(an)]
    def on_globe(p): q_ = ((p[:, 0] - gc[0]) / g_['r'][0] * 1e3) ** 2 + ((p[:, 2] - gc[2]) / g_['r'][2] * 1e3) ** 2; p = p.copy(); p[:, 1] = tip_ + (g_['front'] + g_['r'][1] * (1 - np.sqrt(np.clip(1 - q_, 0, 1)))) * 1e-3 - .0001; return p
    lim = gc + dr * [g_['r'][0] * .97e-3, 0, g_['r'][2] * .97e-3]; i1 = ic + dr * g_['iris'][2] * S_['k']; rows = [on_globe(lim), on_globe((lim + i1) / 2), on_globe(i1), on_globe(ic + dr * g_['iris'][3] * S_['k'])]; v, f = grid(np.array(rows), cap1=True); v[-1] = on_globe(ic[None])[0]; t_ = tri(f); c_ = np.cross(v[t_[:, 1]] - v[t_[:, 0]], v[t_[:, 2]] - v[t_[:, 0]]).sum(0); L.add('Eye.' + k, v, [x[::-1] for x in f] if c_[1] > 0 else f, (.93, .91, .88))
def orient(f):
    """turns the faces of a connected part to agree with the first one"""
    f = [list(q) for q in f]; E = {}
    for i, q in enumerate(f):
        for a_, b_ in zip(q, q[1:] + q[:1]): E.setdefault((min(a_, b_), max(a_, b_)), []).append(i)
    seen = np.zeros(len(f), bool)
    for s0 in range(len(f)):
        if seen[s0]: continue
        st = [s0]; seen[s0] = 1
        while st:
            i = st.pop(); q = f[i]
            for a_, b_ in zip(q, q[1:] + q[:1]):
                for j in E[(min(a_, b_), max(a_, b_))]:
                    if seen[j]: continue
                    r_ = f[j]; same = any((x_, y_) == (a_, b_) for x_, y_ in zip(r_, r_[1:] + r_[:1])); f[j] = r_[::-1] if same else r_; seen[j] = 1; st.append(j)
    return f
def lined(name, v, f, form_off, depth=.026, thick=.0042, col=(.13, .13, .14), sel=lambda l: True, form=G.BODY):
    """closes the borders of a shell: rim, then a strip of lining that runs back until it lies on the form"""
    n = vnorm(v, f); V, F, o = [], [], 0
    for l in border(f):
        if len(l) < 8 or not sel(v[l]): continue
        l = np.array(l); p = v[l]; nn = n[l]; ed_ = edges([list(x) for x in f]); s_ = np.zeros_like(v); np.add.at(s_, ed_[:, 0], v[ed_[:, 1]]); np.add.at(s_, ed_[:, 1], v[ed_[:, 0]]); inw = s_[l] / np.bincount(ed_.ravel(), minlength=len(v))[l][:, None] - p; inw = inw + (np.roll(inw, 1, 0) + np.roll(inw, -1, 0)) * .5; inw = un(inw - nn * (inw * nn).sum(1, keepdims=True)); r1 = p - nn * thick; r2 = r1 + inw * depth; fm = form(p); dd, _, qn, _, nm = fm.near(r2); r2 = qn + nm * (form_off if fm is G.BODY else -.007); k = len(l); V += [p, r1, r2]
        for i in range(k): j = (i + 1) % k; F += [[o + j, o + i, o + k + i, o + k + j], [o + k + j, o + k + i, o + 2 * k + i, o + 2 * k + j]]
        o += 3 * k
    L.add(name, np.vstack(V), F, col)
jv, jf = red('Jacket'); L.add('Jacket', jv, jf, GREEN); JL = (jv, jf)
tv, tf = red('Top'); L.add('Top', tv, tf, BLACK); trv, trf = red('Trousers'); trf = [list(map(int, x)) for x in trf]
for l in border(np.asarray(red('Trousers')[1])):                                         # the hem inside the boot is closed: a ring turned in to the leg
    l = np.array(l); q = trv[l]
    if q[:, 2].mean() > .6: continue
    c = q.mean(0); r2 = c + (q - c) * [.72, .72, 1] + [0, 0, .004]; o = len(trv); trv = np.vstack([trv, r2]); k = len(l); trf += [[int(l[(i + 1) % k]), int(l[i]), o + i, o + (i + 1) % k] for i in range(k)]
L.add('Trousers', trv, trf, GREEN)
# --- collar
U = G.CU(17); Hh = np.array([-.10, .5, 1.]); X = lambda s: np.array([G.colpt(U, np.full(17, h), s)[0] for h in Hh]); po, pi_ = X(1), X(-1); n_ = un(po - pi_); po = po + n_ * .0008; f_ = []; id_ = lambda s, r, c: s * 51 + r * 17 + c
for r in range(2):
    for c in range(16): f_ += [[id_(0, r, c), id_(0, r, c + 1), id_(0, r + 1, c + 1), id_(0, r + 1, c)], [id_(1, r, c + 1), id_(1, r, c), id_(1, r + 1, c), id_(1, r + 1, c + 1)]]
for c in range(16): f_.append([id_(0, 2, c), id_(0, 2, c + 1), id_(1, 2, c + 1), id_(1, 2, c)])
for r in range(2): f_ += [[id_(1, r, 0), id_(0, r, 0), id_(0, r + 1, 0), id_(1, r + 1, 0)], [id_(0, r, 16), id_(1, r, 16), id_(1, r + 1, 16), id_(0, r + 1, 16)]]
cv = np.vstack([po.reshape(-1, 3), pi_.reshape(-1, 3)]); v_, F_ = cv, f_; t = tri(F_); cc_ = np.cross(cv[t[:, 1]] - cv[t[:, 0]], cv[t[:, 2]] - cv[t[:, 0]]); F_ = orient(F_); t = tri(F_[:1]); cc_ = np.cross(cv[t[0, 1]] - cv[t[0, 0]], cv[t[0, 2]] - cv[t[0, 0]]); L.add('Collar', cv, [x[::-1] for x in F_] if cc_ @ n_[0, 0] < 0 else F_, GREEN)
# --- sash and its lower band, open edges run into the body
def belt(name, z, off, col, S=28, zf=lambda a: 0 * a):
    a = np.linspace(-PI, PI, S, endpoint=False); rows = np.array([G.TR.pt(a, zi + zf(a), oi + 0 * a) for zi, oi in zip(z, off)]); v, f = grid(rows); L.add(name, v, outward(v, f), col)
belt('Sash', [1.012, 1.016, 1.040, 1.072, 1.1005, 1.097], [.0005, .0095, .0100, .0104, .0100, .0010], GREEN)
belt('Sash.lower', [1.014, 1.0075, 1.0265, 1.0262], [.0010, .0150, .0125, .0060], BLACK, S=24, zf=lambda a: .004 * np.cos(2 * a))
for n, (v, f, c) in G.m.p.items():                            # tabs: a slab of 2x2 quads with sides
    if not n.startswith('Tab'): continue
    g = np.asarray(v[:1600]).reshape(40, 40, 3); g = g[np.ix_([0, 20, 39], [0, 20, 39])]; q = g.reshape(-1, 3); a, r = G.TR.local(q); skn = G.TR.pt(a, q[:, 2], .006 + 0 * a); ring = [0, 1, 2, 5, 8, 7, 6, 3]; fs = [[r_ * 3 + c_, r_ * 3 + c_ + 1, r_ * 3 + c_ + 4, r_ * 3 + c_ + 3] for r_ in range(2) for c_ in range(2)] + [[ring[i], 9 + i, 9 + (i + 1) % 8, ring[(i + 1) % 8]] for i in range(8)]; vv = np.vstack([q, skn[ring]]); t = tri(fs); nr = np.cross(vv[t[0, 1]] - vv[t[0, 0]], vv[t[0, 2]] - vv[t[0, 0]]); L.add(n, vv, [x[::-1] for x in fs] if nr @ (q[4] - skn[4]) < 0 else fs, c)
# --- sleeves
for k, A in G.ARM.items():
    x = np.array([-.012, .010, .03, .075, .125, .175, .215, .243, .262, .280, .300, .330, .375, .425, .462, A.Lw + .0105]); x[6:11] += A.Le - .271; an = np.linspace(0, 2 * PI, 12, endpoint=False) + PI / 12; X_, An = np.meshgrid(x, an, indexing='ij'); p = A.point(X_, An, G.sleeve_r(A, X_, An, False) + .0012 - np.array([.0095, .0055, .0018] + [0] * 13)[:, None]); X2, A2 = np.meshgrid(np.array([A.Lw + .0105, A.Lw - .018]), an, indexing='ij'); r2 = np.stack([G.sleeve_r(A, X2[0], an, False) - .0030, A.R(X2[1], an) - .004]); q = A.point(X2, A2, r2); v, f = grid(np.concatenate([p, q]), cap0=True); L.add('Sleeve.' + k, v, outward(v, f), LEATHER)
# --- jacket lining: round the armholes it runs onto the sleeve, elsewhere back to the body
SLT = {k: Tree(L.p['Sleeve.' + k][0], tri(L.p['Sleeve.' + k][1])) for k in 'LR'}
def form_for(p): c = p.mean(0); return SLT['L' if c[0] > 0 else 'R'] if abs(c[0]) > .08 and len(p) < 60 else G.BODY
lined('Jacket.lining', *JL, .0025, depth=.024, form=form_for); print('LOOPS', [(len(l), JL[0][l].mean(0).round(2).tolist()) for l in border(JL[1])])
# --- boots
for k, b in BO.BT.items():
    us = np.r_[0, BO.u_of(np.array([.43, .36, .29, .235, .19])), BO.UB, np.array([.70, .76, .815, .87, .925, .97, 1.0]) ]; us = np.r_[us[:7], np.linspace(BO.UB, 1, 9)[1:-1], .965, 1.]; ph = np.linspace(-PI, PI, 12, endpoint=False); U_, H_ = np.meshgrid(us, ph, indexing='ij'); p = b.pt(U_, H_, .0006); top = [b.pt(0, ph, -.040) + [0, 0, -.026], b.pt(0, ph, -.012) + [0, 0, -.022], b.pt(0, ph, -.0048) + [0, 0, .0006]]; v, f = grid(np.concatenate([top, p]), cap1=True); L.add('Boot.' + k, v, outward(v, f), LEATHER); BTR = Tree(v, tri(L.p['Boot.' + k][1]))      # the first ring closes the top round the leg
    V, F, o = [], [], 0
    for z in BO.STUDZ:
        for sg in (1, -1):
            uu, p_ = BO.flapmid(b, z, sg); c = b.pt(uu, p_, .0002); n = un(b.pt(uu, p_, .01) - b.pt(uu, p_, 0.)); x_ = un(np.cross(n, [.3, .2, .9])); y_ = np.cross(n, x_); best = None
            for a0 in np.linspace(0, PI / 3, 12, endpoint=False):                       # turned until the faceted boot cuts into its rim least; the rim lies on the boot, a raised one showed its open back at the edge of the shaft
                an = a0 + np.linspace(0, 2 * PI, 6, endpoint=False); g = BTR.near(c + .0106 * (np.cos(an)[:, None] * x_ + np.sin(an)[:, None] * y_))[2]; md = (g + np.roll(g, 1, 0)) / 2; dm, _, qm, _, nm2 = BTR.near(md); h_ = ((md - qm) * nm2).sum(1).min()
                if best is None or h_ > best[0]: best = h_, g
            g = best[1]; q = np.vstack([g - n * .0004, g.mean(0) + n * .0062]); V.append(q); F += [[o + i, o + (i + 1) % 6, o + 6] for i in range(6)]; o += 7
    L.add('Studs.' + k, np.vstack(V), F, BO.GOLD); r = BO.sole_ring(18); f_, sd = r[:, 0], r[:, 1]; sh = lambda d: r - un(np.c_[f_ - .07, sd * 2.5]) * d
    rows = [BO.world(b, *sh(d).T, z) for d, z in ((.018, BO.soletop(f_) + .005), (.0, BO.soletop(f_) - .0002), (0, BO.solebot(f_)))]; v, f = grid(np.array(rows), cap1=True); v[-1, 2] -= .005; L.add('Sole.' + k, v, outward(v, f), BO.SOLE)
    hf = np.array([-.0565, -.052, -.035, -.004, -.004, -.035, -.052]); hs = np.array([0, .018, .0285, .0285, -.0285, -.0285, -.018]); rows = [BO.world(b, hf * s_ + (1 - s_) * -.03, hs * s_, z) for s_, z in ((1., BO.solebot(hf) + .0015), (.97, 0 * hf))]; v, f = grid(np.array(rows), cap0=True, cap1=True); L.add('Heel.' + k, v, outward(v, f), BO.SOLE)
# --- hair: shell and the locks that make the outline
# one closed skin: columns begin at the tips of the detailed clumps that make the outline (valleys between), run up as ridges and grooves on the outer surface of the detailed hair and merge toward the crown
from scipy.ndimage import map_coordinates as mapc
hl = Mesh.load(P / 'work/hair.npz').p; HV, HF = np.vstack([hl['Hair.locks'][0], hl['Hair.shell'][0]]), np.vstack([tri(np.asarray(hl['Hair.locks'][1])), tri(hl['Hair.shell'][1] if isinstance(hl['Hair.shell'][1], np.ndarray) else [list(x) for x in hl['Hair.shell'][1]]) + len(hl['Hair.locks'][0])]); HT = Tree(HV, HF); rg_ = np.random.default_rng(11)
na_, nb_ = 240, 110; ga = np.linspace(-PI, PI, na_, endpoint=False); gb = np.linspace(-1.2, PI / 2 - .01, nb_); GA, GB = np.meshgrid(ga, gb, indexing='ij'); dirs = lambda a, b: np.stack([np.sin(a) * np.cos(b), -np.cos(a) * np.cos(b), np.sin(b)], -1); D_ = dirs(GA, GB); base = HR.rs(GA, GB); t_ = HT.ray((HR.O + D_ * .19).reshape(-1, 3), -D_.reshape(-1, 3), .19)[0].reshape(base.shape); RE = .19 - t_; ok_ = np.isfinite(RE) & (RE > base); w_ = ok_.astype(float); RE = np.where(ok_, RE, 0); bl = lambda q: gaussian_filter(q, (1.5, 1.2), mode=('wrap', 'nearest')); ENV = np.where(bl(w_) > .05, bl(RE) / np.maximum(bl(w_), 1e-6), base + .008)
def env(a, b): return mapc(np.pad(ENV, ((0, 1), (0, 0)), mode='wrap'), [((np.asarray(a) + PI) / (2 * PI) * na_) % na_, (np.asarray(b) + 1.2) / (PI / 2 - .01 + 1.2) * (nb_ - 1)], order=1, mode='nearest')
e0f = lambda a: np.interp((a + PI) % (2 * PI) - PI, np.r_[HR.u, PI], np.r_[HR.E0, HR.E0[0]])
lk = np.load(P / 'work/locks.npz'); pp = lk['p']; tipz = pp[:, -1]; ta = HR.azs(tipz); ov = HR.zmin(tipz) - tipz[:, 2]; need = np.interp(np.abs(ta), [0, 35, 60, 75, 80, 104, 112, 180], [6., 6.5, 5.5, 5.5, 9., 8., 4.8, 5.4]) * rg_.uniform(.7, 1.45, len(ta)) * np.where(np.abs(ta) > 118, rg_.choice([.8, 1., 1.7], len(ta)), 1); sel = []
for i in np.argsort(-ov + rg_.uniform(0, .004, len(ov))):
    if ov[i] > -.006 and all(abs((ta[i] - ta[j] + 180) % 360 - 180) > (need[i] + need[j]) / 2 for j in sel): sel.append(i)
FRP = HR.FRP; _, _, q_, _, nm_ = HR.T0.near(FRP); FRP = q_ + nm_ * .0036; aF = HR.sph(FRP)[0]; sel = [i for i in sel if not aF[0] - .035 < HR.sph(tipz[i])[0] < aF[-1] + .035]     # the fringe is set point by point: three masses
if (len(sel) + len(FRP) // 2) % 2: sel = sel[:-1]
near_ear = lambda a: (np.abs(np.degrees((a + PI) % (2 * PI) - PI)) > 76) & (np.abs(np.degrees((a + PI) % (2 * PI) - PI)) < 106)
Tp = np.vstack([tipz[sel], FRP[1::2]]); e_ = near_ear(HR.sph(Tp)[0]) & (np.abs(HR.sph(Tp)[0]) < np.radians(98)); Tp[e_, 2] = np.maximum(Tp[e_, 2], 1.5695) + np.random.default_rng(5).uniform(0, .005, e_.sum()); n = len(Tp); aT, bT, _ = HR.sph(Tp); o_ = np.argsort(aT); fr_ = (np.arange(n) >= len(sel))[o_]; Tp, aT, bT = Tp[o_], aT[o_], bT[o_]; gap_ = (np.roll(aT, -1) - aT) % (2 * PI); aV = aT + gap_ * rg_.uniform(.40, .60, n); iv = np.flatnonzero(fr_ & np.roll(fr_, -1)); aV[iv] = aF[2:-1:2];
A2 = np.stack([aT, aV], 1).ravel(); tipc = np.arange(2 * n) % 2 == 0; E2 = e0f(A2); eV = e0f(aV) + rg_.uniform(.002, .009, n) * np.clip(gap_ / .14, .4, 1.4) * np.where(near_ear(aV), .3, 1) / .09 - np.where(near_ear(aV), .035, 0)
def place(a, b, h): return HR.O + dirs(a, b) * np.maximum(env(a, b) + h, HR.rs(a, b) + np.where(near_ear(a), .0010, .0022))[..., None]
def under(p, dep=.004):
    """the same points, just inside the skin"""
    _, _, q, _, nm = HR.T0.near(p); return q - nm * dep
edge = np.zeros((2 * n, 3)); edge[0::2] = Tp; edge[1::2] = HR.O + dirs(aV, eV) * (np.maximum(env(aV, eV) - .0025, HR.rs(aV, eV) + .0018))[:, None]; iv = np.flatnonzero(fr_ & np.roll(fr_, -1)); edge[2 * iv + 1] = FRP[2:-1:2] - nm_[2:-1:2] * .0010; ez = edge[:, 2]; far_ = tipc & (np.abs((A2 + PI) % (2 * PI) - PI) > np.radians(100)); edge[far_, 2] = np.minimum(ez, np.maximum(np.minimum(np.roll(ez, 1), np.roll(ez, -1)) - .007, HR.zmin(edge) - .005))[far_]; dd, _, q, _, nm = HR.T0.near(edge); so = ((edge - q) * nm).sum(1); sd_ = np.abs(np.abs(np.degrees((A2 + PI) % (2 * PI) - PI)) - 112) < 13; edge = np.where((sd_ & (so > .006))[:, None], q + nm * .006, edge); so = np.where(sd_, np.minimum(so, .006), so); mn = np.where(near_ear(A2), .0014, .0024); edge = np.where((so < mn)[:, None], q + nm * mn[:, None], edge)
bE = HR.sph(edge)[1]; E2 = np.where(np.repeat(fr_, 2), np.minimum(E2, bE + .04), E2); top_ = PI / 2 - .03; swirl = lambda t: .16 * t * np.interp(np.abs(np.degrees(A2)), [0, 40, 180], [1.2, .8, .4]) * np.where(np.abs(A2) < .6, 1, np.sign(np.sin(A2))); TT = [.075, .19, .34, .455]; cut_ = eV * 0; cut_[np.argsort(-(HR.O + dirs(aV, eV) * .09)[:, 2] + 9 * (np.abs(aV) > .80))[:2]] = 1; oth = np.flatnonzero(np.abs((aV + PI) % (2 * PI) - PI) > .85); cut_[oth[::3]] = .8; print('deep grooves at', np.degrees(aV[cut_ > 0]).round().tolist()); GR = np.repeat(.7 + 1.9 * cut_, 2)     # masses: every few locks a deep groove runs up from the hem
bs_ = np.maximum(E2, bE); sl_ = (np.roll(bs_, -3) - np.roll(bs_, 3)) / np.maximum((np.roll(A2, -3) - np.roll(A2, 3)) % (2 * PI), .02); nl_ = np.sqrt(1 + sl_ ** 2); uE = bs_ + .035 / nl_; uA = A2 - .035 * sl_ / nl_      # the inner rim runs in square to the hairline, also where that is steep
rows = [HR.O + dirs(uA, uE) * (HR.rs(uA, uE) - np.where(near_ear(A2), .0045, .0035))[:, None], edge]
end_ = np.where(np.abs(A2) < .80, rg_.integers(3, 5, 2 * n), rg_.integers(1, 5, 2 * n)); lift_ = lambda j: np.where(tipc, np.where(end_ == j, .0052, np.where(end_ == j + 1, -.0012, 0)) * np.where(np.abs(A2) < .75, .6, 1), 0)     # every lock ends at its own height: the end stands off, the next one begins under it
for j, t in enumerate(TT): b_ = np.where(tipc, bE, 0) ; b_[1::2] = bE[1::2]; bs_ = np.maximum(bE, E2); b_ = bs_ + (top_ - bs_) * t; rows.append(place(A2 + swirl(t), b_, np.where(tipc, [.0010, .0016, .0016, .0012][j], np.array([-.0022, -.0026, -.0024, -.0016])[j] * GR) * np.where(near_ear(A2) & (j == 0), .4, 1) + rg_.uniform(-.0006, .0006, 2 * n) + lift_(j)))
bs_ = np.maximum(bE, E2)
nr_ = len(rows); f = [[r * 2 * n + c, r * 2 * n + (c + 1) % (2 * n), (r + 1) * 2 * n + (c + 1) % (2 * n), (r + 1) * 2 * n + c] for r in range(nr_ - 1) for c in range(2 * n)]; V = [np.concatenate(rows)]; o = (nr_ - 1) * 2 * n; cur = 2 * n; aa = A2; bb = bs_; N_ = nr_ * 2 * n; ph_ = 0
def stitch(o0, m2, o1, m): return [q for j in range(m) for q in ([o0 + 2 * j, o0 + 2 * j + 1, o1 + j], [o0 + 2 * j + 1, o0 + (2 * j + 2) % m2, o1 + (j + 1) % m], [o0 + 2 * j + 1, o1 + (j + 1) % m, o1 + j])]
for t, half in ((.56, True), (.69, False), (.82, True), (.93, False)):
    if half: aa, bb, m_ = aa[::2], bb[::2], cur // 2
    else: m_ = cur
    sw = .16 * t * np.interp(np.abs(np.degrees(aa)), [0, 40, 180], [1.2, .8, .4]) * np.where(np.abs(aa) < .6, 1, np.sign(np.sin(aa))); p = place(aa + sw, bb + (top_ - bb) * t, np.where(np.arange(m_) % 2 == 0, .0026, -.0022) + rg_.uniform(-.0008, .0044, m_) * (np.arange(m_) % 2 == 0)); V.append(p); f += stitch(o, cur, N_, m_) if half else [[o + c, o + (c + 1) % m_, N_ + (c + 1) % m_, N_ + c] for c in range(m_)]; o = N_; N_ += m_; cur = m_
V.append(place(np.array([0.]), np.array([top_]), 0.)); f += [[o + c, o + (c + 1) % cur, N_] for c in range(cur)]; V = np.vstack(V)
def split(q, sg):
    """a quad of the outer skin is cut along the diagonal that leaves both halves facing out, also where the hairline is steep"""
    if len(q) < 4 or min(q) < 2 * n: return [q]
    c = [((q[0], q[1], q[2]), (q[0], q[2], q[3])), ((q[1], q[2], q[3]), (q[1], q[3], q[0]))]; o = un(V[list(q)].mean(0) - HR.O) * sg; w = [min(un(np.cross(V[x[1]] - V[x[0]], V[x[2]] - V[x[0]])) @ o for x in p) for p in c]; return [list(x) for x in c[int(w[1] > w[0] + .05)]]
_s = np.sign(sum(np.cross(V[q[1]] - V[q[0]], V[q[2]] - V[q[0]]) @ (V[q[0]] - HR.O) for q in f[-cur * 3:])); f = [x for q in f for x in split(q, _s)]
t = tri(f); nr = np.cross(V[t[:, 1]] - V[t[:, 0]], V[t[:, 2]] - V[t[:, 0]]); k_ = slice(8 * n, None); L.add('Hair', V, [x[::-1] for x in f] if (nr[k_] * (V[t[k_, 0]] - HR.O)).sum() < 0 else f, HR.HAIR); print('hem points', n); (P / 'work/hem.json').write_text(json.dumps(2 * n))
cnt = {}
for n, (v, f, c) in L.p.items(): L.p[n] = (v, tri(np.asarray(f) if isinstance(f, np.ndarray) else f), c); cnt[n.split('.')[0]] = cnt.get(n.split('.')[0], 0) + len(L.p[n][1])
L.save(P / 'work/low.npz'); print('LOW', sum(cnt.values()), cnt)
