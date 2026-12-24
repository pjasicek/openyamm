"""Step 1g: the game mesh (LOD0), built from the same functions as the detailed one: grids for tubes and sheets, quadric reduction for skin, vest, trousers, glove and bandanna; every opening lined and closed. Writes work/low.npz."""
import subprocess
import garments as G, boots as BO, headgear as HG
from limb import *
from iron import iron
import nets
def ears(v, f):
    """the hollow of the ear must not come out behind its rim: points of faces that show their back to the side are smoothed until none does"""
    f = np.asarray(f); y, z = [q.ravel() for q in np.meshgrid(np.linspace(-.065, .01, 90), np.linspace(1.545, 1.615, 90))]; E = edges(f)
    for it in range(60):
        T = Tree(v, f); pts = set()
        for sx in (1, -1):
            for ang in (0, .45, -.45):
                d = un(np.array([-sx, ang, 0])); o = np.c_[np.full(len(y), sx * .2), y - ang * .13, z]; t, i, _ = T.ray(o, d); bad = ~np.isnan(t) & ((T.fn[i] @ d) > .02); pts |= set(f[i[bad]].ravel().tolist())
        if not pts: break
        w = np.zeros(len(v)); w[list(pts)] = 1; v = smooth(v, E, 1, .5, w)
    print('ears:', it, 'rounds, left', len(pts)); return v, f
L = Mesh(); PI = math.pi; SK = G.SKIN; VP = P.parent / 'claude_shared/meshlab_venv/bin/python'; JOB = {}; N_ = json.loads((P / 'scripts/budget.json').read_text())
def job(n, v, f, q=None, bw=2.): JOB.update({n + '|v': np.asarray(v, float), n + '|f': np.asarray(tri(f), 'i4'), n + '|q': 1 + .02 * np.sin(np.asarray(v)[:, 2] * 300) if q is None else q, n + '|n': np.array([N_[n], bw])})
bump = lambda x, w: np.exp(-(x / w) ** 2)
def sheet_low(name, q, th, col, flip=False):
    """a thin closed sheet: outer grid q, the same grid th behind it, edges shared by a strip"""
    n = vnorm(*G.grid_t(q)).reshape(q.shape) * (-1 if flip else 1); i = q - n * th; v1, f1 = grid(q, close_u=False); v2, f2 = grid(i, close_u=False); R, C = q.shape[:2]; k = R * C; ring = [c for c in range(C)] + [r * C + C - 1 for r in range(1, R)] + [(R - 1) * C + c for c in range(C - 2, -1, -1)] + [r * C for r in range(R - 2, 0, -1)]; t1 = tri(f1).tolist(); fs = t1 + [[x + k for x in g[::-1]] for g in t1] + [[ring[j], ring[j - 1], ring[j - 1] + k, ring[j] + k] for j in range(len(ring))]; v = np.vstack([v1, v2]); fs = orient(fs); L.add(name, v, outward(v, fs), col)
def fan(A, B, V):
    """triangles between two chains of vertex numbers that start and end side by side"""
    o = []; i = j = 0; V = np.asarray(V)
    while i < len(A) - 1 or j < len(B) - 1:
        a = np.linalg.norm(V[A[i + 1]] - V[B[j]]) if i < len(A) - 1 else 9; b = np.linalg.norm(V[B[j + 1]] - V[A[i]]) if j < len(B) - 1 else 9
        if a < b: o.append([A[i], A[i + 1], B[j]]); i += 1
        else: o.append([A[i], B[j + 1], B[j]]); j += 1
    return [q for q in o if len(set(q)) == 3]
class loops:
    """eyelids and lips as closed loops of quads laid on the detailed face, tied to the reduced skin round them"""
    def __init__(s):
        S = s.S = json.loads((P / 'scripts/face.json').read_text()); s.k = S['k']; s.tip = float(json.loads((P / 'work/face_tip.json').read_text())); W = {c.get('name'): np.array(c['to'], float) for c in S['wrap']}; v, f, _ = HG.H.p['Skin']; s.T = Tree(v, tri(np.asarray(f))); g = S['globe']
        def globe(x, z): r = ((x - g['hw'] * s.k) / g['r'][0] * 1e3) ** 2 + ((z - s.z(g['py'])) / g['r'][2] * 1e3) ** 2; return s.tip + (g['front'] + g['r'][1] * (1 - np.sqrt(np.clip(1 - r, 0, 1)))) * 1e-3
        up, lo, fold = spline(W['upper lid'], 11), spline(W['lower lid'], 11), spline(np.array(S['lidfold'][0], float), 11); sn = np.sin(np.linspace(0, PI, 11)); oc, ic = up[0], up[-1]
        def ring(u, l, a, b): return np.vstack([[[oc[0] - a, oc[1] - .25 * a]], u[1:-1], [[ic[0] + b, ic[1] + .1 * b]], l[1:-1][::-1]])
        dn = lambda d: lo + np.c_[0 * sn, d * sn ** .6]; uu = lambda d: fold + np.c_[0 * sn, -d * sn ** .5]; E = [ring(up + [0, 2.5], lo - [0, 2.5], -2.5, -2.5), ring(up, lo, 0, 0), ring(up * .5 + fold * .5, dn(4), 5, 3), ring(fold + [0, 1.], dn(11), 11, 6), ring(uu(4), dn(20), 15, 9), ring(uu(15), dn(32), 25, 14)]
        s.eye = []
        for i, r in enumerate(E):
            x, z = (640 - r[:, 0]) * s.k, s.z(r[:, 1]); y = globe(x, z) + (.0010 if i == 0 else -.0009) if i < 2 else s.ray(x, z); s.eye.append(np.c_[x, y, z])
        mt, ms, ml = (spline(W[n], 10) for n in ('mouth top', 'stomion', 'mouth low')); c = np.array([561.5, 660.5]); t = np.sin(np.linspace(0, PI / 2, 10)) ** .6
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
            B = ol[rr]; Bn = np.roll(B, -1, 0); ab = Bn - B; pr = []          # border points follow the ring: pushed off it, pulled back where the cut left a spur, then zipped by their place along it
            for x in l:
                p = V[0][x]; t = np.clip(((p - B)[:, [0, 2]] * ab[:, [0, 2]]).sum(1) / ((ab[:, [0, 2]] ** 2).sum(1) + 1e-15), 0, 1); q = B + t[:, None] * ab; d = np.linalg.norm((p - q)[:, [0, 2]], axis=1); i = int(d.argmin()); out = p - q[i]; ins = Poly(ol[:, [0, 2]]).has(p[None, [0, 2]])[0]; dd = d[i]
                if ins or dd < .0010 or dd > .0032:
                    w = q[i] - c; w[1] = 0; w = un(w) if ins or dd < 3e-4 else un(out * [1, 0, 1]); w = q[i] + w * (.0014 if dd < .0010 or ins else .0032); y = s.ray(w[None, 0], w[None, 2])[0]; V[0][x] = [w[0], y, w[2]]
                pr.append(i + t[i])
            pr = np.array(pr); j0 = int(pr.argmin()); l = np.roll(l, -j0); pr = np.maximum.accumulate(np.roll(pr, -j0)); pr = np.r_[pr, pr[0] + K]; i = j = 0; ob = o + (len(R) - 1) * K
            while i < K or j < len(l):
                if j >= len(l) or (i < K and i + .5 < (pr[j] + pr[j + 1]) / 2): fs.append([ob + rr[i % K], int(l[j % len(l)]), ob + rr[(i + 1) % K]]); i += 1
                else: fs.append([ob + rr[i % K], int(l[j % len(l)]), int(l[(j + 1) % len(l)])]); j += 1
            F += fs
        V = np.vstack(V); F = tri(F); _, i, inv = np.unique(np.round(V, 7), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); F = inv[F]; V = V[i]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; nr = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); print('loops: border', [(len(q)) for q in border(F)], 'faces', len(F)); return V, F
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
def lined(name, v, f, form_off, depth=.026, thick=.0042, col=(.13, .13, .14), sel=lambda l: True, form=lambda p: G.BODY):
    """closes the borders of a shell: rim, then a strip of lining that runs back until it lies on the form"""
    n = vnorm(v, f); V, F, o = [], [], 0
    for l in border(f):
        if len(l) < 8 or not sel(v[l]): continue
        l = np.array(l); p = v[l]; nn = n[l]; ed_ = edges([list(x) for x in f]); s_ = np.zeros_like(v); np.add.at(s_, ed_[:, 0], v[ed_[:, 1]]); np.add.at(s_, ed_[:, 1], v[ed_[:, 0]]); inw = s_[l] / np.bincount(ed_.ravel(), minlength=len(v))[l][:, None] - p; inw = inw + (np.roll(inw, 1, 0) + np.roll(inw, -1, 0)) * .5; inw = un(inw - nn * (inw * nn).sum(1, keepdims=True)); r1 = p - nn * thick; r2 = r1 + inw * (depth if len(l) > 40 else .034); fm = form(p); dd, _, qn, _, nm = fm.near(r2); r2 = qn + nm * (form_off if fm is G.BODY else -.007); k = len(l); V += [p, r1, r2]
        for i in range(k): j = (i + 1) % k; F += [[o + j, o + i, o + k + i, o + k + j], [o + k + j, o + k + i, o + 2 * k + i, o + 2 * k + j]]
        o += 3 * k
    L.add(name, np.vstack(V), F, col)

# ------------------------------------------------------------------ skin
S_ = json.loads((P / 'scripts/face.json').read_text()); px = lambda x, y: np.array([(x - 640) * S_['k'], 0, S_['z0'] - (y - 556) * S_['k']]); hv, hf, _ = HG.H.p['Skin']; hf = tri(np.asarray(hf))
a_, b_, r_ = (lambda d: (np.arctan2(d[:, 0], -d[:, 1]), np.arcsin(np.clip(d[:, 2] / np.linalg.norm(d, axis=1), -1, 1)), np.linalg.norm(d, axis=1)))(hv - HG.C); d1 = -(b_ - HG.eb(a_)) * r_ + .016      # up to 16 mm under the bandanna
hem, vee, arm, neck, ta, ts = G.vest_fields(hv, 0 * hv[:, 0]); d2 = np.where(hv[:, 2] > 1.455, .02, np.where((hv[:, 1] < -.02) & (np.abs(hv[:, 0]) < .115), .017 + .022 * ss(1.405, 1.435, hv[:, 2]) - np.where(vee < .05, vee, 9), hv[:, 2] - 1.422)); d2 = np.minimum(d2, hv[:, 2] - 1.286); hv = hv - vnorm(hv, hf) * (.0045 * ss(.010, .022, np.where((hv[:, 2] < 1.46) & (vee < .05), vee, 0)))[:, None]; hv, hf = clip(hv, hf, np.minimum(d1, d2)); hv, hf = G.biggest(hv, np.asarray(hf))
q = np.full(len(hv), .30); fr = hv[:, 1] < -.06; ax = np.abs(hv[:, 0]); az_ = np.abs(np.arctan2(hv[:, 0], -(hv[:, 1] + .02)))
for (x, y), r, w in (((534, 440), .0175, 6.), ((640, 658), .023, 6.), ((588, 658), .012, 4.5), ((640, 570), .018, 4.6), ((640, 490), .016, 2.4), ((584, 580), .016, 3.6), ((598, 530), .016, 3.0), ((532, 392), .022, 2.0), ((640, 770), .032, 2.2), ((560, 730), .030, 2.0), ((480, 590), .045, 1.7), ((465, 680), .032, 2.6)):
    c = px(x, y); dd = np.hypot(ax - abs(c[0]), hv[:, 2] - c[2]); q = np.where(fr, np.maximum(q, w * np.exp(-(dd / r) ** 2)), q)
q = np.where((ax > .057) & (hv[:, 2] > 1.535) & (hv[:, 1] > -.055) & (hv[:, 1] < .012), 2.4, q); q = np.where((ax > .035) & (hv[:, 2] < px(0, 650)[2]) & (hv[:, 2] > px(0, 810)[2]) & (hv[:, 1] < .01), np.maximum(q, 1.6), q); q = np.where((hv[:, 2] < 1.49) & (az_ < 1.2), np.maximum(q, .6), q); q = np.where((hv[:, 1] > .015) | (b_ if False else (hv[:, 2] > 1.64)), .12, q)
RG = loops(); hv, hf, q = RG.cut(hv, hf, q); job('Head', hv, hf, q, 1.5)
def arm_part(k, keep):
    v, f, _ = HG.H.p['Arm.' + k]; f = tri(np.asarray(f)); ah = np.where(np.abs(v[:, 0]) < .16, G.armhole(v, 0 * v[:, 0]), -9); v = v - vnorm(v, f) * (.0062 * ss(.006, .018, ah))[:, None]; d = np.minimum(np.minimum(keep(v), np.abs(v[:, 0]) - np.where((v[:, 2] < 1.375) & (v[:, 1] < 0), .098, .085)), .026 + .036 * ss(1.28, 1.34, v[:, 2]) - np.where(np.abs(v[:, 0]) < .16, G.armhole(v, 0 * v[:, 0]), -9)); v, f = clip(v, f, d); v, f = G.biggest(v, np.asarray(f)); J, JT_ = G.J, G.JT; tip = np.min([np.linalg.norm(v - J[f'finger{i}-{j}.{k}'], axis=1) for i in range(1, 6) for j in (1, 2, 3)], axis=0); te = np.min([np.linalg.norm(v - JT_[f'finger{i}-3.{k}'], axis=1) for i in range(1, 6)], axis=0); el = np.linalg.norm(v - J['lowerarm01.' + k], axis=1); sh = np.linalg.norm(v - J['upperarm01.' + k], axis=1); return v, f, .35 + 1.1 * np.exp(-(tip / .012) ** 2) + 4.0 * np.exp(-(te / .009) ** 2) + .5 * bump(el, .05) + .25 * bump(sh, .07)
job('Arm.R', *arm_part('R', lambda v: np.full(len(v), 1.)), 1.); ux = HG.GX0 + .062
def _k(v): x, a, r = HG.GA.local(v); return np.where(np.linalg.norm(v - G.J['wrist.L'], axis=1) < .13, -.01, ux - x)
job('Arm.L', *arm_part('L', _k), 6.)
v, f = HG.glove_skin(); J, JT_ = G.J, G.JT; tip = np.min([np.linalg.norm(v - J[f'finger{i}-{j}.L'], axis=1) for i in range(1, 6) for j in (1, 2, 3)], axis=0); te = np.min([np.linalg.norm(v - JT_[f'finger{i}-3.L'], axis=1) for i in range(1, 6)], axis=0); job('Glove', v, f, .5 + 1.0 * np.exp(-(tip / .012) ** 2) + 4.0 * np.exp(-(te / .0095) ** 2), 1.)
# ------------------------------------------------------------------ cloth
vo = G.VQ + G.vn * (G.vest_off(G.vv, G.VFi, False) + .0006)[:, None]; hem, vee, arm, neck, ta, ts = G.VFi; ed = np.minimum(np.minimum(hem, arm), vee); q = .6 + .8 * bump(ed, .006) + .7 * bump(G.vv[:, 2] - 1.19, .035) * (np.abs(ta) < 1.5) + .4 * bump(G.vv[:, 0], .02) * (G.vv[:, 1] < 0); job('Vest', vo, G.vf, q, 4.)
tv, tn, tf = G.TROQ; o = G.trouser_off(tv, False) + .0012; tp = G.tuck(tv + tn * o[:, None], .005); q = .5 + 1.2 * bump(tv[:, 2] - .50, .11) + .8 * bump(tv[:, 2] - .92, .05); job('Trousers', tp, tf, q, 4.)
a = np.linspace(-PI, PI, 240, endpoint=False); t = np.linspace(0, .985, 110); A, T_ = np.meshgrid(a, t); v, f = grid(HG.band(A, T_, False), cap1=True); f = outward(v, f); job('Bandanna', v, f, np.r_[1 + 1.2 * np.exp(-T_ / .06).ravel(), 1.], 6.)
v, f, l_, t_ = HG.game_hair(); f = tri(f); v = np.where((t_ < .03)[:, None], v, smooth(v, edges(f), 6, .5)); job('Hair', v, f, np.where(l_, .12, 1. + 2.5 * ss(.24, .12, t_)) * (1 + .5 * ss(.02, -.005, v[:, 1]) * ss(1.60, 1.57, v[:, 2])), 1.)
for k, (v, f, v0, n0) in HG.temple(False).items(): job('Temple.' + k, v, f, None, 3.)
np.savez(P / 'work/_job.npz', **JOB); r = subprocess.run([str(VP), str(P / 'scripts/reduce.py'), str(P / 'work/_job.npz')], capture_output=True, text=True); print(r.stdout, r.stderr[-400:]); R = np.load(P / 'work/_job.npz'); red = lambda n: (R[n + '|rv'], R[n + '|rf'].astype('i4'))
def cap(v, f):
    """closes the hidden ends of a limb with a fan round a middle point"""
    v, f = np.asarray(v), [list(map(int, x)) for x in f]; E_ = {(q[i], q[(i + 1) % 3]) for q in f for i in range(3)}
    for l in border(np.asarray(f)): l = [int(i) for i in l]; l = l[::-1] if (l[0], l[1]) in E_ else l; f += [[l[i], l[(i + 1) % len(l)], len(v)] for i in range(len(l))]; v = np.vstack([v, v[l].mean(0)])
    return v, np.array(f)
def under_hair(v, f, *x):
    """the skin behind the ears, under the roots of the hair, 3 mm deeper: no fleck of it at the edge of the cloth"""
    d = v - HG.C; k = ss(.000, .014, v[:, 1]) * ss(1.545, 1.565, v[:, 2]); return (v - un(d) * (.0032 * k)[:, None], f, *x)
TIP_ = float(json.loads((P / 'work/face_tip.json').read_text())); L.add('Head', *under_hair(*RG.join(*ears(*iron(*red('Head'), Tree(HG.hv, HG.hf), fixed=(np.abs(red('Head')[0][:, 0]) > .058) & (red('Head')[0][:, 2] > 1.52) & (red('Head')[0][:, 1] > -.062))))), SK); L.add('Arm.R', *cap(*red('Arm.R')), SK); L.add('Arm.L', *cap(*red('Arm.L')), SK); L.add('Glove', *red('Glove'), HG.GLOVE)
for k, sx in (('L', 1), ('R', -1)):                           # eyes: only the part the lids can show
    g_ = S_['globe']; ic, gc = px(*[640 - g_['iris'][0], g_['iris'][1]]) * [-sx, 0, 1], px(640 - g_['hw'], g_['py']) * [-sx, 0, 1]; an = np.linspace(0, 2 * PI, 12, endpoint=False); dr = np.c_[np.cos(an), 0 * an, np.sin(an)]
    def on_globe(p): q_ = ((p[:, 0] - gc[0]) / g_['r'][0] * 1e3) ** 2 + ((p[:, 2] - gc[2]) / g_['r'][2] * 1e3) ** 2; p = p.copy(); p[:, 1] = TIP_ + (g_['front'] + g_['r'][1] * (1 - np.sqrt(np.clip(1 - q_, 0, 1)))) * 1e-3 - .0001; return p
    lim = gc + dr * [g_['r'][0] * .97e-3, 0, g_['r'][2] * .97e-3]; i1 = ic + dr * g_['iris'][2] * S_['k']; rows = [on_globe(lim), on_globe((lim + i1) / 2), on_globe(i1), on_globe(ic + dr * g_['iris'][3] * S_['k'])]; v, f = grid(np.array(rows), cap1=True); v[-1] = on_globe(ic[None])[0]; t_ = tri(f); c_ = np.cross(v[t_[:, 1]] - v[t_[:, 0]], v[t_[:, 2]] - v[t_[:, 0]]).sum(0); L.add('Eye.' + k, v, [x[::-1] for x in f] if c_[1] > 0 else f, (.93, .91, .88))
VL = red('Vest'); vv_, vf_ = np.array(VL[0]), VL[1]; w_ = np.zeros(len(vv_))
for sx in (1, -1):                                            # cloth lies rounded over the breast, not to a point
    k = np.nonzero((vv_[:, 0] * sx > .04) & (vv_[:, 2] > 1.2) & (vv_[:, 2] < 1.34))[0]; a_ = vv_[k[vv_[k, 1].argmin()]]; w_ = np.maximum(w_, ss(.050, .012, np.linalg.norm(vv_ - a_, axis=1)))
ws_ = smooth(vv_, edges([list(map(int, x)) for x in vf_]), 4, .5); VL = (vv_ * (1 - w_[:, None]) + ws_ * w_[:, None], vf_)
L.add('Vest', *VL, G.TEAL)
VS = Tree(VL[0], tri(np.asarray(VL[1])))
for k in 'LR':                                                # the big triangles of the arm's skin under the vest stay under it: pushed in until every point of them is
    v_, f_, c_ = L.p['Arm.' + k]; v_ = np.array(v_); t_ = tri(np.asarray(f_)); BC = np.array([(a_, b_, 1 - a_ - b_) for a_ in np.linspace(0, 1, 7) for b_ in np.linspace(0, 1 - a_, 7)])
    for it in range(25):
        q_ = np.einsum('sk,fkc->fsc', BC, v_[t_]); d_, i_, p_, _, n_ = VS.near(q_.reshape(-1, 3), .05); so = ((q_.reshape(-1, 3) - p_) * n_).sum(1); un_ = G.armhole(q_.reshape(-1, 3), 0 * so) > .009; e_ = np.where((i_ >= 0) & un_, np.maximum(so + .0045 + .0035 * ss(.012, .024, G.armhole(q_.reshape(-1, 3), 0 * so)), 0), 0).reshape(q_.shape[:2]); w_ = e_.max(1); j_ = e_.argmax(1); g_ = w_ > 2e-4
        if not g_.any(): break
        mv = np.zeros_like(v_); ct = np.zeros(len(v_)); nn_ = n_.reshape(*q_.shape)[np.arange(len(t_)), j_]
        for c in range(3): np.add.at(mv, t_[g_, c], -nn_[g_] * w_[g_, None] * .8); np.add.at(ct, t_[g_, c], 1)
        v_ += mv / np.maximum(ct, 1)[:, None]
    d_, i_, p_, _, n_ = VS.near(v_, .05); so = np.where(i_ < 0, 1, ((v_ - p_) * n_).sum(1)); cr = (k == 'L') & (np.abs(v_[:, 0]) < .19) & (v_[:, 2] > 1.262) & (v_[:, 2] < 1.335) & (so > -.002) & (so < .016); lift = np.where(cr, np.maximum(1.302 + .10 * np.clip(np.abs(v_[:, 1] + .02) - .03, 0, .06) - v_[:, 2], 0), 0); v_[:, 2] += lift; print('armpit points lifted', int((lift > 0).sum()), 'mm', round(1000 * float(lift.max()), 1))     # the fold between arm and trunk stays above the armhole's lowest point
    print('arm under the vest', k, it, 'rounds, left mm', round(1000 * float(w_.max()), 1)); L.p['Arm.' + k] = (v_, f_, c_)
lined('Vest.lining', *VL, -.0050, depth=.030, thick=.0040, col=G.TEALD)
z_ = np.linspace(1.306, 1.150, 7); VT = Tree(VL[0], tri(VL[1])); fr_ = lambda x: np.array([[x, np.nanmin([VT.ray(np.array([[x + d, -.6, z]]), [0, 1, 0])[0][0] for d in (-.002, 0, .002)]) - .6 + .0014, z] for z in z_]); v, f = grid(np.array([fr_(-.012), fr_(0.) , fr_(.012)]), close_u=False); f = tri(f); c_ = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]).sum(0); L.add('Placket', v, f if c_[1] < 0 else f[:, ::-1], G.TEAL)
trv, trf = red('Trousers'); trf = [list(map(int, x)) for x in trf]
for l in border(np.asarray(red('Trousers')[1])):              # the hem inside the cuff is closed: a ring turned in to the leg
    l = np.array(l); q = trv[l]
    if q[:, 2].mean() > .6: continue
    c = q.mean(0); r2 = c + (q - c) * [.70, .70, 1] + [0, 0, .004]; o = len(trv); trv = np.vstack([trv, r2]); k = len(l); trf += [[int(l[(i + 1) % k]), int(l[i]), o + i, o + (i + 1) % k] for i in range(k)]
L.add('Trousers', trv, trf, G.GREY)
for sx, k in ((1, 'L'), (-1, 'R')): sheet_low('Lapel.' + k, G.lapel(sx, np.array([0, .18, .36, .56, .73, .87, 1.]), np.array([0, .55, 1.]), .0046), .0030, G.TEAL, flip=sx > 0)
q = G.collar(150, 36)[np.ix_(np.round(np.array([0, .045, .11, .18, .26, .34, .42, .5, .58, .66, .74, .82, .89, .955, 1.]) * 149).astype(int), [0, 14, 35])]; n = vnorm(*G.grid_t(q)).reshape(q.shape); sheet_low('Collar', q, .0028, G.TEAL)
for i, (c, n) in enumerate(G.BTN): x = un(np.cross(n, [.3, .2, .9])); y = np.cross(n, x); an = np.linspace(0, 2 * PI, 8, endpoint=False); d = np.cos(an)[:, None] * x + np.sin(an)[:, None] * y; v, f = grid(np.array([c + d * .0080 - n * .003, c + d * .0084 + n * .0014, c + d * .0050 + n * .0052]), cap1=True); v[-1] += n * .0008; L.add('Button%d' % (i + 1), v, outward(v, f), G.BRASS)
def belt(name, z, off, col, S=28, zf=lambda a: 0 * a, rel=None, a=None):
    a = np.linspace(-PI, PI, S, endpoint=False) if a is None else a; rows = np.array([G.TR.pt(a, zi + zf(a), oi + 0 * a + (0 if rel is None or i in (0, len(z) - 1) else rel(a, zi + zf(a)))) for i, (zi, oi) in enumerate(zip(z, off))]); v, f = grid(rows); L.add(name, v, outward(v, f), col)
belt('Midriff', [1.074, 1.100, 1.146], [.0022, .0006, -.0090], SK, S=20)
af = np.r_[np.linspace(-PI, -.75, 9, endpoint=False), -.75, -.45, -.24, -.10, .02, .14, .28, .48, .75, np.linspace(.75, PI, 9, endpoint=False)[1:]]; as_ = np.r_[np.linspace(-PI, -.80, 7, endpoint=False), -.80, -.46, -.18, .0, .18, .46, .80, np.linspace(.80, PI, 7, endpoint=False)[1:]]; rows = []
for q in (0., .55, 1., 1.50, 2., 2.46, 3.): z, o = G.sash_pt(as_, q, False); rows.append(G.TR.pt(as_, z, o))
z, o = G.sash_pt(as_, 0., False); v, f = grid(np.array([G.TR.pt(as_, z + .004, .0008 + 0 * o), *rows])); L.add('Sash', v, outward(v, f), G.RED)
belt('Belt', [G.BZ0 + .003, G.BZ0, G.BZ1, G.BZ1 - .003], [.0085, .0156, .0136, .0010], G.LEATHER, a=af[::1], zf=G.belt_z)
v, f = G.ring_buckle(14, 5); L.add('Buckle', v, f, G.STEEL)
for k, T in G.TAILS.items(): q = G.tail(T['pts'], T['wid'], G.RED, k, tw=T['tw'], seed=T['seed']); i = np.round(np.linspace(0, 1, 7) ** .95 * (q.shape[0] - 1)).astype(int); sheet_low('Tail.' + k, q[np.ix_(i, [0, 8, 17, 25])], .0024, G.RED)
a = np.linspace(0, 2 * PI, 8, endpoint=False); b = np.array([-1.05, -.35, .35, 1.05]); A, B = np.meshgrid(a, b); d = np.stack([np.cos(B) * np.cos(A), np.cos(B) * np.sin(A), np.sin(B)], -1); v, f = grid(G.KNOT['c'] + d * G.KNOT['r'] * 1.06, cap0=True, cap1=True); L.add('Knot', v, outward(v, f), G.RED)
# ------------------------------------------------------------------ cuffs, shoes
for k, b in BO.BT.items():
    a = np.linspace(0, 2 * PI, 14, endpoint=False); rows = [BO.cuff_pt(k, .305, a, -.0055), BO.cuff_pt(k, .3435, a, -.0050), BO.cuff_pt(k, .3455, a, .0010), BO.cuff_pt(k, .270, a, .0004), BO.cuff_pt(k, .207, a, .0022), BO.cuff_pt(k, .196, a, .0040), BO.cuff_pt(k, .1955, a, -.0040), BO.cuff_pt(k, .245, a, -.0100)]; v, f = grid(np.array(rows), close_v=True); L.add('Cuff.' + k, v, outward(v, f), BO.DARK)
    us = np.r_[BO.u_of(np.array([.272, .225, .190, .165, .148, .131])), np.array([.565, .63, .70, .76, .815, .87, .925, .965, 1.0])]; us[6:] = np.linspace(us[5], 1, 11)[1:-1][np.array([0, 1, 2, 3, 4, 6, 7, 8, 8])] if False else us[6:]; us = np.sort(us); ph = np.linspace(-PI, PI, 10, endpoint=False); U_, H_ = np.meshgrid(us, ph, indexing='ij'); q = BO.QF(U_); rad = (np.hypot(q[..., 0] - q[..., 2], q[..., 1] - q[..., 3]) + 2 * q[..., 4]) / 4; v, f = grid(b.pt(U_, H_, .0004 + .55 * BO.relief(U_, H_, rad)), cap0=True, cap1=True); L.add('Shoe.' + k, v, outward(v, f), BO.TAN); ST = Tree(v, tri(L.p['Shoe.' + k][1]))
    rows, ph_, uc = BO.strap_rows(k, 11); q = np.array(rows).transpose(1, 0, 2)[:, [0, 1, 3, 4]]
    for c_, h_ in ((0, -.0015), (1, .0032), (2, .0032), (3, -.0015)): _, _, p_, _, n_ = ST.near(q[:, c_]); q[:, c_] = p_ + n_ * h_
    v, f = grid(q, close_u=False); t = tri(f); c_ = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); L.add('Strap.' + k, v, f if (c_ * ST.near(v[t].mean(1))[4]).sum() > 0 else [x[::-1] for x in f], BO.DARK)
    r = BO.sole_ring(18); f_, sd = r[:, 0], r[:, 1]; sh = lambda d: r - un(np.c_[f_ - .07, sd * 2.5]) * d; rows = [BO.world(k, *sh(d).T, zz) for d, zz in ((.020, BO.soletop(f_) + .005), (.0, BO.soletop(f_)), (0, BO.solebot(f_)))]; v, f = grid(np.array(rows), cap1=True); v[-1, 2] -= .005; L.add('Sole.' + k, v, outward(v, f), BO.SOLE)
    rows = [BO.world(k, BO.HF * s_ + (1 - s_) * -.03, BO.HS * s_, zz) for s_, zz in ((1., BO.solebot(BO.HF) + .0015), (.97, 0 * BO.HF))]; v, f = grid(np.array(rows), cap0=True, cap1=True); L.add('Heel.' + k, v, outward(v, f), BO.SOLE)
    c, n, x, y = BO.buckle_frame(k); d, _, p_, _, n_ = ST.near(c[None]); c = p_[0] + n_[0] * .0048; pts = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]) * [.0125, .0120]; o_, i_ = pts * 1.14, pts * .84; rows = np.array([c + q_[:, :1] * x + q_[:, 1:] * y + n * h_ for q_, h_ in ((o_, -.0025), (o_, .0010), (i_, .0010), (i_, -.0025))]); v, f = grid(rows); L.add('ShoeBuckle.' + k, v, f if np.cross(v[f[4][1]] - v[f[4][0]], v[f[4][2]] - v[f[4][0]]) @ n > 0 else [g[::-1] for g in f], BO.BRASS)
# ------------------------------------------------------------------ gauntlet
an = np.linspace(0, 2 * PI, 14, endpoint=False); X_ = lambda x, da: HG.GA.point(np.full(14, x), an, HG.cuff_r(np.tile(np.maximum(x, HG.GX0), (2, 14)), np.tile(an, (2, 1)), False)[0] + da); g0, gl = HG.GX0, HG.GA.Lw
AL = Tree(L.p['Arm.L'][0], tri(np.asarray(L.p['Arm.L'][1]))); w_ = HG.GA.point(np.full(14, g0 + .030), an, np.full(14, 1e-4)); o_ = X_(g0 + .030, -.002); d_ = un(w_ - o_); t_ = AL.ray(o_, d_)[0]; in_ = o_ + d_ * (np.where(np.isfinite(t_), t_, np.linalg.norm(w_ - o_, axis=1) * .3) + .0015)[:, None]      # the lining runs in until it lies on the arm
v, f = grid(np.array([in_, X_(g0 + .004, -.0036), X_(g0 - .0010, -.0012), X_(g0 + .001, .0010), X_(g0 + .035, .0006), X_(g0 + .080, .0006), X_(gl - .055, .0006), X_(gl - .022, .0006), X_(gl - .014, -.0030)])); L.add('GloveCuff', v, outward(v, f), HG.GLOVE)
v, f = grid(np.array([X_(HG.WS[0] - .001, -.001), X_(HG.WS[0], .0034), X_(HG.WS[1], .0034), X_(HG.WS[1] + .001, -.001)])); L.add('GloveStrap', v, outward(v, f), HG.GLOVE)
# ------------------------------------------------------------------ bandanna, knot, tails
bv, bf = red('Bandanna'); L.add('Bandanna', bv, bf, HG.TEAL); l = np.array(border(np.asarray(bf))[0]); p = bv[l]; dd = un(p - HG.C); a_ = np.arctan2(dd[:, 0], -dd[:, 1]); b_ = np.arcsin(dd[:, 2]); r1 = HG.C + HG.dirs(a_, b_ + .02) * (HG.sk(a_, b_ + .02) - .0030)[:, None]; b2 = b_ + .055; r2 = HG.C + HG.dirs(a_, b2) * (HG.sk(a_, b2) - .0035)[:, None]; k = len(l); L.add('Bandanna.lining', np.vstack([p, r1]), [[(i + 1) % k, i, k + i, k + (i + 1) % k] for i in range(k)], G.TEALD)
a = np.linspace(0, 2 * PI, 8, endpoint=False); A, B = np.meshgrid(a, np.array([-1.0, -.33, .33, 1.0])); v, f = grid(HG.knot(A, B), cap0=True, cap1=True); L.add('ScarfKnot', v, outward(v, f), HG.TEAL)
for sx, k in ((1, 'L'), (-1, 'R')): q = HG.leaf(sx, relief=False); sheet_low('ScarfTail.' + k, q[np.ix_([2, 16, 32, 52, 76], [0, 9, 18, 27])], .0022, HG.TEAL)
for k in 'LR':
    v, f = red('Temple.' + k); L.add('Temple.' + k, v, f, HG.HAIR)
# ------------------------------------------------------------------ hair: ridge and valley columns, a lining with fewer rows, both meet at the tips
L.add('Hair', *red('Hair'), HG.HAIR)
for sx, k in ((1, 'L'), (-1, 'R')): S_g, T_g = np.meshgrid(np.arange(4) / 4, np.array([.04, .15, .26, .37, .48, .59, .70, .81, .91, 1.])); v, f = grid(HG.strand(sx, S_g, T_g, 0.), cap1=True); L.add('Strand.' + k, v, outward(v, f), HG.HAIR)
cnt = {}
for n, (v, f, c) in L.p.items(): f = tri(np.asarray(f) if isinstance(f, np.ndarray) else f); v, inv = np.unique(np.round(v, 7), axis=0, return_inverse=True); f = inv.ravel()[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; L.p[n] = (v, f, c); cnt[n.split('.')[0]] = cnt.get(n.split('.')[0], 0) + len(f)
import warp
for n, (v, f, c) in list(L.p.items()): L.p[n] = (warp.part(n, v), f, c)
L.save(P / 'work/low.npz'); print('LOW', sum(cnt.values()), cnt)
print('open borders:', {n: [len(x) for x in border(np.asarray(L.p[n][1]))] for n in L.p if border(np.asarray(L.p[n][1]))})
