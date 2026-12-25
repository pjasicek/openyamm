"""Step 1h: the game mesh (LOD0) from the same functions as the detailed parts: quadric reduction for skin and gloves, set grids for everything else; every opening is lined. Writes work/low.npz."""
import subprocess, sys
import suit as SU, hair as HR
from suit import *
L = Mesh(); JOB = {}; VP = P.parent / 'claude_shared/meshlab_venv/bin/python'; H = Mesh.load(P / 'work/head.npz'); TIP_ = float(json.loads((P / 'work/face_tip.json').read_text()))
def job(n, v, f, target, q=None, bw=2.): JOB.update({n + '|v': np.asarray(v, float), n + '|f': np.asarray(tri(f), 'i4'), n + '|q': np.ones(len(v)) if q is None else q, n + '|n': np.array([target, bw])})
px = lambda x, y: np.array([(x - 640) * S_['k'], 0, S_['z0'] - (y - 556) * S_['k']])
class loops:
    """eyelids and lips as closed loops of quads laid on the detailed face, tied to the reduced skin round them"""
    def __init__(s):
        S = s.S = json.loads((P / 'scripts/face.json').read_text()); s.k = S['k']; s.tip = float(json.loads((P / 'work/face_tip.json').read_text())); W = {c.get('name'): np.array(c['to'], float) for c in S['wrap']}; v, f, _ = H.p['Skin']; s.T = Tree(v, tri(np.asarray(f))); g = S['globe']
        def globe(x, z): r = ((x - g['hw'] * s.k) / g['r'][0] * 1e3) ** 2 + ((z - s.z(g['py'])) / g['r'][2] * 1e3) ** 2; return s.tip + (g['front'] + g['r'][1] * (1 - np.sqrt(np.clip(1 - r, 0, 1)))) * 1e-3
        up, lo, fold = spline(W['upper lid'], 11), spline(W['lower lid'], 11), spline(np.array(S['lidfold'][0], float), 11); sn = np.sin(np.linspace(0, PI, 11)); oc, ic = up[0], up[-1]
        def ring(u, l, a, b): return np.vstack([[[oc[0] - a, oc[1] - .25 * a]], u[1:-1], [[ic[0] + b, ic[1] + .1 * b]], l[1:-1][::-1]])
        dn = lambda d: lo + np.c_[0 * sn, d * sn ** .6]; uu = lambda d: fold + np.c_[0 * sn, -d * sn ** .5]; E = [ring(up + [0, 2.5], lo - [0, 2.5], -2.5, -2.5), ring(up, lo, 0, 0), ring(up * .5 + fold * .5, dn(4), 5, 3), ring(fold + [0, 1.], dn(11), 11, 6), ring(uu(4), dn(20), 15, 9), ring(uu(15), dn(32), 25, 14)]
        s.eye = []
        for i, r in enumerate(E):
            x, z = (640 - r[:, 0]) * s.k, s.z(r[:, 1]); y = globe(x, z) + (.0010 if i == 0 else -.0009) if i < 2 else s.ray(x, z); s.eye.append(np.c_[x, y, z])
        mt, ms, ml = (spline(W[n], 10) for n in ('mouth top', 'stomion', 'mouth low')); c = np.array(W['stomion'][0], float); t = np.sin(np.linspace(0, PI / 2, 10)) ** .6
        def lring(u, l, a): u, l = u[1:], l[1:]; left = np.vstack([[[c[0] - a, c[1]]], u]); r = np.vstack([left, (left[:-1] * [-1, 1] + [1280, 0])[::-1], (l[:-1] * [-1, 1] + [1280, 0]), l[::-1]]); return r
        o = lambda q, d: q + np.c_[0 * t, d * t]; M = [lring(ms, ms, -2), lring(ms * .45 + mt * .55, ms * .5 + ml * .5, -.5), lring(mt, ml, 1.5), lring(o(mt, -4), o(ml, 5), 6), lring(o(mt, -14), o(ml, 16), 15)]; s.mouth = []
        for i, r in enumerate(M):
            x, z = (640 - r[:, 0]) * s.k, s.z(r[:, 1]); y = s.ray(x, z)
            if i: y[19:] = (y * .5 + (np.roll(y, 1) + np.roll(y, -1)) * .25)[19:]
            s.mouth.append(np.c_[x, y, z])
        a = s.mouth[1][:, 1]; m = np.r_[a[0], (a[1:18] + a[35:18:-1]) / 2, a[18]]; m = np.convolve(np.pad(m, 2, mode='edge'), [.1, .2, .4, .2, .1], 'valid') + .0026 * np.sin(np.linspace(0, PI, 19)) ** .5 + .0005; s.mouth[0][:, 1] = np.r_[m, m[17:0:-1]]     # the line between the lips: an even groove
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
# --- head and neck down to the choker; what the hair hides goes
hv, hf, _ = H.p['Skin']; hf = tri(np.asarray(hf)); nk = lambda v, d=0.: v[:, 2] - NC[2] - (v[:, 1] - NC[1]) * math.tan(SU._nt) + d
az = np.degrees(np.arctan2(np.abs(hv[:, 0]), -(hv[:, 1] - HR.Y0))); hl = np.where(az < 60, HR.HL(np.radians(np.minimum(az, 60) * np.sign(hv[:, 0]))) + .012, np.interp(az, [60, 75, 110, 180], [1.60, 1.56, 1.50, 1.47])); hv, hf = clip(hv, hf, np.minimum(nk(hv, .004), hl - hv[:, 2]))
q = np.full(len(hv), .30); fr = hv[:, 1] < -.055; ax = np.abs(hv[:, 0])
for (x, y), r_, w in (((533, 444), .0165, 6.), ((640, 663), .023, 6.), ((574, 664), .012, 4.5), ((640, 570), .017, 4.4), ((640, 490), .016, 2.0), ((582, 580), .016, 3.6), ((600, 528), .016, 2.8), ((535, 390), .022, 1.8), ((640, 785), .032, 2.0), ((560, 745), .030, 2.0), ((480, 590), .045, 1.7), ((460, 690), .032, 2.2)):
    c = px(x, y); dd = np.hypot(ax - abs(c[0]), hv[:, 2] - c[2]); q = np.where(fr, np.maximum(q, w * np.exp(-(dd / r_) ** 2)), q)
q = np.where((ax > .035) & (hv[:, 2] < px(0, 650)[2]) & (hv[:, 2] > px(0, 825)[2]) & (hv[:, 1] < .0), np.maximum(q, 1.4), q); q = np.where(hv[:, 1] > -.045, .15, q); RG = loops(); hv, hf, q = RG.cut(hv, hf, q); job('Head', hv, hf, 1010, q, 1.5)
# --- body: neck to boots without what armour and gloves hide
v, f, a = cc(bv, bf, 1, ba); f = tri(np.asarray(f)); v0 = v; an = np.arctan2(v[:, 0], -(v[:, 1] - np.interp(v[:, 2], TR.z, TR.yc))); hid = np.where((a[:, 0] < .55) & (np.abs(v[:, 0]) < .175), np.minimum(v[:, 2] - C_BOT(an) - .016, C_TOP(an) - .030 - .060 * np.sin(an) ** 2 - v[:, 2]), -1.); gl = np.full(len(v), -1.); gv = v.copy(); n = vnorm(v, f); tr_ = a[:, 0] < .8; cv = np.where(tr_ & (np.abs(v[:, 0]) < .178), np.minimum(v[:, 2] - C_BOT(an), C_TOP(an) - v[:, 2]), -1.); dip = .0055 * ss(-.004, .006, cv)      # the skin dips a little where the breast pieces lie on it
for k, sg in (('L', 1), ('R', -1)):
    A = ARM[k]; i = np.flatnonzero((a[:, 0] > .3) & (v[:, 0] * sg > .10)); x, th, _ = A.local(v[i]); gl[i] = x - GL[k]; gv[i] += n[i] * (SU.glove_off(k, x) + .0003)[:, None]
lg = np.where(a[:, 2] > .5, .392 - v[:, 2], -1.); br = SU.brief(v); bv2 = v - n * dip[:, None]; d = np.minimum(np.minimum(np.minimum(-hid, -lg), .012 - gl), -np.where(a[:, 0] < .5, nk(v, -.002), -1.)); d = np.minimum(d, .012 + 0 * d)
q = .22 + 0 * d
for k in 'LR': q += .75 * np.exp(-(np.linalg.norm(v - J['upperarm01.' + k], axis=1) / .070) ** 2) + .55 * np.exp(-(np.linalg.norm(v - J['lowerarm01.' + k], axis=1) / .05) ** 2) + .35 * np.exp(-(np.linalg.norm(v - J['lowerleg01.' + k], axis=1) / .06) ** 2) + .55 * np.exp(-(np.linalg.norm(v - J['upperleg01.' + k] + [0, 0, .02], axis=1) / .085) ** 2)
from scipy.spatial import cKDTree as KD
u, g = clip(bv2, f, d); job('Body', u, g, 1560, q[KD(bv2).query(u)[1]], 6.)
for k, sg in (('L', 1), ('R', -1)):
    A = ARM[k]; u, g = clip(gv, f, np.where(v[:, 0] * sg > 0, gl, -1.)); x, _, _ = A.local(u); tip = np.min([np.linalg.norm(u - J[f'finger{i}-{j}.{k}'], axis=1) for i in range(1, 6) for j in (1, 2, 3)], axis=0); te = np.min([np.linalg.norm(u - JT[f'finger{i}-3.{k}'], axis=1) for i in range(1, 6)], axis=0); hand = ss(A.Lw - .01, A.Lw + .02, x)
    job('Glove.' + k, u, g, 610 if k == 'L' else 530, .10 + .45 * hand + .25 * np.exp(-((x - A.Le) / .035) ** 2) + 1.0 * np.exp(-(tip / .012) ** 2) + 4.2 * np.exp(-(te / .010) ** 2), 4.)
np.savez(P / 'work/_job.npz', **JOB); print(subprocess.run([str(VP), str(P / 'scripts/reduce.py'), str(P / 'work/_job.npz')], capture_output=True, text=True).stdout); R = np.load(P / 'work/_job.npz'); red = lambda n: (R[n + '|rv'], R[n + '|rf'].astype('i4'))
L.add('Head', *RG.join(*red('Head')), SKN)
for k, sx in (('L', 1), ('R', -1)):                           # eyes: only the part the lids can show
    g_ = S_['globe']; ic, gc = px(640 - g_['iris'][0], g_['iris'][1]) * [-sx, 0, 1], px(640 - g_['hw'], g_['py']) * [-sx, 0, 1]; an = np.linspace(0, 2 * PI, 12, endpoint=False); dr = np.c_[np.cos(an), 0 * an, np.sin(an)]
    def on_globe(p): q_ = ((p[:, 0] - gc[0]) / g_['r'][0] * 1e3) ** 2 + ((p[:, 2] - gc[2]) / g_['r'][2] * 1e3) ** 2; p = p.copy(); p[:, 1] = TIP_ + (g_['front'] + g_['r'][1] * (1 - np.sqrt(np.clip(1 - q_, 0, 1)))) * 1e-3 - .0001; return p
    lim = gc + dr * [g_['r'][0] * .97e-3, 0, g_['r'][2] * .97e-3]; i1 = ic + dr * g_['iris'][2] * S_['k']; rows = [on_globe(lim), on_globe((lim + i1) / 2), on_globe(i1), on_globe(ic + dr * g_['iris'][3] * S_['k'])]; v, f = grid(np.array(rows), cap1=True); v[-1] = on_globe(ic[None])[0]; t_ = tri(f); c_ = np.cross(v[t_[:, 1]] - v[t_[:, 0]], v[t_[:, 2]] - v[t_[:, 0]]).sum(0); L.add('Eye.' + k, v, [x[::-1] for x in f] if c_[1] > 0 else f, (.92, .90, .87))
L.add('Body', *red('Body'), SKN)
BC = Tree(*L.p['Body'][:2])
for k in 'LR':
    v, f = red('Glove.' + k); L.add('Glove.' + k, v, f, GLOVE); l = np.array(max(border(f), key=len)); p = v[l]; nn = vnorm(v, f)[l]; A = ARM[k]; x_ = GL[k]; ax_ = un(A.at(np.array([x_ + .02]))[0] - A.at(np.array([x_ - .02]))[0]); d_, _, q_, _, m3 = BC.near(p + ax_ * .005); rows = [p, p - nn * .0022, q_ - m3 * .0004]; g, gf = grid(np.array(rows)); ed = {(int(x), int(y)) for t in f for x, y in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))}; same = (l[0], l[1]) in ed; has = any((q[i], q[(i + 1) % 4]) == (0, 1) for q in gf for i in range(4)); L.add('Glove.lining.' + k, g, [x[::-1] for x in gf] if has == same else gf, tuple(np.array(GLOVE) * .6))
BB = np.random.RandomState(1).dirichlet([.7, .7, .7], 22); BB = np.vstack([np.eye(3), [[.5, .5, 0], [0, .5, .5], [.5, 0, .5]], BB])
def lift(v, f, T, off, pair=0, rounds=14, lim=.03):
    """moves a part out of what it lies on until corners and points between them clear it; pair: the inside of a slab goes with its outside"""
    v = np.array(v, float); f = tri(np.asarray(f) if isinstance(f, np.ndarray) else f); g = f[(f < pair).all(1)] if pair else f; v0 = v.copy()
    for _ in range(rounds):
        q = np.einsum('bk,fkc->fbc', BB, v[g]); s = q.shape; d, _, c, _, n = T.near(q.reshape(-1, 3), .06); h = ((q.reshape(-1, 3) - c) * n).sum(1); d = np.where(h < 0, -d, d); lack = np.where((np.abs(h) > .5 * np.abs(d)) & (d > -lim), np.maximum(off - d, 0), 0); mv = (un(n) * lack[:, None]).reshape(s); add = np.zeros_like(v); w = np.zeros(len(v))
        for k in range(3): wt = BB[None, :, k] * (np.linalg.norm(mv, axis=2) > 0); np.add.at(add, g[:, k], (mv * wt[..., None]).sum(1)); np.add.at(w, g[:, k], (wt ** 2).sum(1) + 1e-6)
        dv = add / np.maximum(w, .25)[:, None]; l = np.linalg.norm(dv, axis=1); dv *= np.minimum(1, .008 / np.maximum(l, 1e-9))[:, None]
        if pair: dv[pair:] = dv[:pair]
        if l.max() < 1e-4: break
        v += dv
    return v, np.linalg.norm(v - v0, axis=1).max()
GAR = SU.build(False).p; SKT = lambda *k: Tree(*join([(L.p[x][0], tri(np.asarray(L.p[x][1]))) for x in k])); TB, TG = SKT('Body', 'Head'), {k: SKT('Glove.' + k) for k in 'LR'}
half = lambda n: len(GAR[n][0]) // 2
OFF = {'Cuirass': (TB, .0022, 0), 'Pad.L': (TB, .0045, -1), 'Pad.R': (TB, .0045, -1), 'Circlet': (TB, .0012, 0), 'FlapF': (TB, .0050, -1), 'FlapB': (TB, .0050, -1), 'ArmRing': (TB, .0020, 0)}
OK_ = lambda v, f, keep: tri(np.asarray(f) if isinstance(f, np.ndarray) else f)[keep]
for n, q in GAR.items():
    v, f, c = q; v = np.asarray(v); m_ = 0
    if n in ('FlapF.rim', 'FlapB.rim'):                        # the edge scales go where the piece they hang on went
        from scipy.spatial import cKDTree as KD_; b0, b1 = np.asarray(GAR[n[:5]][0]), L.p[n[:5]][0]; h_ = half(n[:5]); b0, b1 = b0[:h_], b1[:h_]; dd, ii = KD_(b0).query(v, k=4); ww = 1 / (dd + .004) ** 2; v = v + ((b1 - b0)[ii] * (ww / ww.sum(1)[:, None])[..., None]).sum(1)
        for j in range(0, len(v), 6):                          # its two inner corners stick 5 mm deep in the edge of the piece, between both faces
            q_ = SU.flap_edge(np.asarray(L.p[n[:5]][0]), n == 'FlapF.rim', v[[j, j + 3]])[0]; o_ = un(v[j + 4:j + 6].mean(0) - v[[j, j + 3]].mean(0)); dq = (q_ - .005 * o_) - v[[j, j + 3]]; v[j] += dq[0]; v[j + 3] += dq[1]; v[[j + 1, j + 2]] += dq.mean(0) * .8
            t_ = v[j:j + 4]; m_n = un(np.cross(t_[1] - t_[0], t_[3] - t_[0])); m_n = m_n * (np.sign(m_n[1]) * (-1 if n == 'FlapF.rim' else 1) or 1); mid_ = v[[j, j + 3]].mean(0) + .0015 * o_; mid_ = mid_ - m_n * ((mid_ - t_.mean(0)) @ m_n); v[j + 4], v[j + 5] = mid_ + m_n * .0024, mid_ - m_n * .0014
    if n in OFF:
        T_, o, pr = OFF[n]
        if pr: v, m_ = lift(v, f, T_, o, half(n))
        else:                                                  # rings: the turned-in edges stay where they are
            S__ = {'Cuirass': len(GAR[n][0]) // 9, 'Belt': len(GAR[n][0]) // 5, 'Choker': len(GAR[n][0]) // 4, 'Circlet': 13, 'ArmRing': 10}[n]; t_ = tri(f); mid = ((t_ >= S__) & (t_ < len(v) - S__)).all(1); v, m_ = lift(v, t_[mid], T_, o)
    if m_ > .0005: print('  lifted', n, round(m_ * 1e3, 1), 'mm')
    L.add(n, v, f, c)
def radial(v, f, T, off, yc, start, ring=0, rounds=6, lim=.03):
    """pushes a band straight out from the body's axis until it clears the outermost surface below it. The nearest surface is no guide on thin pieces: it can be their back."""
    v = np.array(v, float); f = tri(np.asarray(f) if isinstance(f, np.ndarray) else f); v0 = v.copy()
    for _ in range(rounds):
        q = np.einsum('bk,fkc->fbc', BB, v[f]); s = q.shape; q = q.reshape(-1, 3); ax = np.stack([0 * q[:, 0], yc(q[:, 2]), q[:, 2]], 1); d = q - ax; r = np.linalg.norm(d, axis=1); d /= r[:, None]; q0 = np.einsum('bk,fkc->fbc', BB, v0[f]).reshape(-1, 3); r0 = np.hypot(q0[:, 0], q0[:, 1] - yc(q0[:, 2])); t = T.ray(ax + d * start, -d, start)[0]; hit = np.where(np.isfinite(t), start - t, 0); lack = np.where(hit > 0, hit + off - r, 0); lack = np.where(hit - r0 < lim, np.maximum(lack, 0), 0).reshape(s[:2]); need = np.zeros(len(v))
        for k in range(3): np.maximum.at(need, f[:, k], (lack * (BB[None, :, k] > .15)).max(1))
        if ring: need = np.tile(need.reshape(-1, ring).max(0), len(v) // ring)      # rows of `ring` columns: a column moves as one
        if need.max() < 1e-4: break
        d = v - np.stack([0 * v[:, 0], yc(v[:, 2]), v[:, 2]], 1); v += un(d) * need[:, None]
    return v, np.linalg.norm(v - v0, axis=1).max()
_yc = lambda z: np.interp(z, TR.z, TR.yc); _t = SKT('FlapF', 'FlapB', 'Body')
v, f, c = L.p['HipStrap']; v, m_ = radial(v, f, _t, .0002, _yc, .24, 22); L.add('HipStrap', v, f, c); print('  hip strap', round(m_ * 1e3, 1))
v, f, c = L.p['Belt']; v, m_ = radial(v, f, _t, .0012, _yc, .24); L.add('Belt', v, f, c); print('  belt over the scale pieces', round(m_ * 1e3, 1)); BT_ = SKT('Belt'); v, f, c = L.p['Buckle']; v = np.array(v); c0 = v[v[:, 1] > v[:, 1].max() - .002].mean(0); dy = -.6 + BT_.ray(np.array([[0, -.6, c0[2]]]), np.array([[0, 1., 0]]), 1.)[0][0] - v[:, 1].max() + .004; v[:, 1] += min(dy, 0); L.add('Buckle', v, f, c); print('  buckle', round(dy * 1e3, 1))
v, f, c = L.p['Choker']; v, m_ = radial(v, f, SKT('Body', 'Head'), .0014, lambda z: 0 * z + NC[1], .095, lim=.007); L.add('Choker', v, f, c); print('  choker', round(m_ * 1e3, 1))
v, f, c = L.p['ChokerStone']; v = np.array(v); z0 = v[:, 2].mean(); dy = -.6 + SKT('Choker').ray(np.array([[0, -.6, z0]]), np.array([[0, 1., 0]]), 1.)[0][0] - v[:, 1].max() + .002; v[:, 1] += min(dy, 0); L.add('ChokerStone', v, f, c); print('  choker stone', round(dy * 1e3, 1))
for n, q in HR.finish(False).p.items(): L.add(n, *q)
def unflip(v, f):
    """single faces that look the wrong way turned round, by their neighbours across the edges"""
    _, w = np.unique(np.round(v, 5), axis=0, return_inverse=True); g = w.ravel()[f]; M = {}
    for t in range(len(f)):
        for a, b in ((0, 1), (1, 2), (2, 0)): M.setdefault((min(g[t, a], g[t, b]), max(g[t, a], g[t, b])), []).append((t, g[t, a] < g[t, b]))
    N = [[] for _ in f]
    for q in M.values():
        if len(q) == 2: (a, x), (b, y) = q; N[a].append((b, x == y)); N[b].append((a, x == y))
    s = np.zeros(len(f), int); f = f.copy(); k = 0
    for t0 in range(len(f)):
        if s[t0]: continue
        s[t0] = 1; st = [t0]; C_ = [t0]
        while st:
            t = st.pop()
            for u, same in N[t]:
                if not s[u]: s[u] = s[t] * (-1 if same else 1); st.append(u); C_.append(u)
        C_ = np.array(C_); m = C_[s[C_] < 0] if (s[C_] < 0).sum() * 2 <= len(C_) else C_[s[C_] > 0]; f[m] = f[m][:, ::-1]; k += len(m)
    return f, k
def under(n, up, gap=.0009):
    """the inner face of a thin piece kept under its outer one, where the lifting pushed it through"""
    v, f, c = L.p[n]; v = np.array(v, float); f = tri(np.asarray(f) if isinstance(f, np.ndarray) else f); t0 = v.copy()
    for _ in range(12):
        fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-12; m = v[f].mean(1); s_ = (fn * up(m)).sum(1); out, inn = f[s_ > .25], f[s_ < -.25]; free = ~np.isin(np.arange(len(v)), out); T = Tree(v, out); q = np.einsum('bk,fkc->fbc', BB, v[inn]); sh = q.shape[:2]; q = q.reshape(-1, 3); d_, i_, c_, _, nn = T.near(q, .012); so = np.where(i_ < 0, -1, ((q - c_) * T.fn[np.maximum(i_, 0)]).sum(1)); lack = np.maximum(so + gap, 0).reshape(sh); need = np.zeros(len(v))
        for k in range(3): np.maximum.at(need, inn[:, k], (lack * (BB[None, :, k] > .2)).max(1))
        need = np.minimum(need, .004) * free
        if need.max() < 1e-4: break
        _, i_, _, _, _ = T.near(v, .05); v -= T.fn[np.maximum(i_, 0)] * need[:, None]
    L.p[n] = (v, f, c); print('  inner face moved mm', n, round(1e3 * float(np.linalg.norm(v - t0, axis=1).max()), 1), 'left', round(1e3 * float(need.max()), 1))
for n in ('FlapF', 'FlapB'):                                 # the inner face is the outer one turned round, 2.4 mm further in, with the same diagonals: bent, it cannot come through
    v, f, c = L.p[n]; v = np.array(v, float); f = tri(np.asarray(f) if isinstance(f, np.ndarray) else f); h_ = len(v) // 2; out = f[(f < h_).all(1)]; rim_ = f[(f < h_).any(1) & (f >= h_).any(1)]; v[h_:] = v[:h_] - vnorm(v[:h_], out) * .0024; L.p[n] = (v, np.vstack([out, out[:, ::-1] + h_, rim_]), c)
for n in ('Pad.L', 'Pad.R'): under(n, lambda m: np.array([[0, 0, 1.]]))
def lining(n, pick, off=.0012):
    """the inner side of an open piece, where one can look into it: its faces once more, turned round and a little further in"""
    v, f, c = L.p[n]; f = tri(np.asarray(f) if isinstance(f, np.ndarray) else f); nn = vnorm(v, f); k = f[pick(v, f)]; u, i = np.unique(k, return_inverse=True); s = n.split('.'); L.add('.'.join([s[0], 'lining'] + s[1:]), (v - nn * off)[u], i.reshape(-1, 3)[:, ::-1], tuple(np.array(c) * .6))
def collar(n, drop=.012):
    """closes the gap between the top rim of an open piece and the skin inside it"""
    v, f, c = L.p[n]; f = tri(np.asarray(f) if isinstance(f, np.ndarray) else f); ls = border(f); l = np.array(max(ls, key=lambda q: v[q][:, 2].mean() + .001 * (len(q) > 8))); p = v[l]; B_ = SKT('Body'); d_, _, q_, _, m = B_.near(p - [0, 0, drop], .2); print('  collar', n, len(l), 'points, z', p[:, 2].min().round(3), p[:, 2].max().round(3), 'gap mm', round(1e3 * float(d_.min()), 1), round(1e3 * float(d_.max()), 1)); g = np.vstack([p, q_ - un(m) * .001]); k = len(l); i = np.arange(k); j = (i + 1) % k; e = {(int(a), int(b)) for t in f for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))}; q = [(a, b, b + k, a + k) for a, b in zip(i, j)]; q = [x[::-1] for x in q] if (int(l[0]), int(l[1])) in e else q; s = n.split('.'); L.add('.'.join([s[0], 'lining'] + s[1:]), g, tri(q), tuple(np.array(c) * .6))
[collar('Boot.' + k) for k in 'LR']
def rimmed(v, f): b = np.unique(np.concatenate([np.array(l) for l in border(f)])); return np.isin(f, b).any(1)
lining('Hair', lambda v, f: (v[f][:, :, 2].min(1) < 1.475)); lining('Belt', lambda v, f: np.ones(len(f), bool)); lining('HipStrap', lambda v, f: np.ones(len(f), bool)); lining('Cuirass', lambda v, f: rimmed(v, f) & (v[f][:, :, 2].mean(1) < 1.20))
_v, _f, _c = L.p['Hair.lining']; _a = np.arange(12) * TW / 12; _s = np.sin(_a); _q = np.c_[.098 * np.cos(_a), -.018 + np.where(_s > 0, .086, .050) * _s, 0 * _a + 1.585]; _k = len(_v); L.p['Hair.lining'] = (np.vstack([_v, _q]), np.vstack([_f, [[_k, _k + i + 1, _k + i] for i in range(1, 11)]]), _c)      # a dark lid inside the hair: from the nape one would look up into the crown
cnt = {}
for n, (v, f, c) in L.p.items(): L.p[n] = (v, tri(np.asarray(f) if isinstance(f, np.ndarray) else f), c); cnt[n.split('.')[0]] = cnt.get(n.split('.')[0], 0) + len(L.p[n][1])
L.save(P / 'work/low.npz'); print('LOW', sum(cnt.values()), cnt); s = SU.sword(False); w = Mesh(); [w.add(n, q[0], tri(q[1]), {'Blade': BLADE, 'Grip': (.20, .10, .08), 'GuardStone': STONE}.get(n, GOLD)) for n, q in s.items()]; w.save(P / 'work/sword.npz'); print('SWORD', {n: len(q[1]) for n, q in w.p.items()})
