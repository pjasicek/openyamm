"""How vest, front flaps and webbing move: every joint is the tip of a light stick on a spring that wants to stay as modelled on what carries it; weight, inertia and air act on the tip. 16 steps a frame; loops run until they repeat."""
import math, os
import numpy as np
from anim import *
G = np.array([0, 0, -9.81]); NEXT = {}
# spring 1/s^2, damping 1/s, share of the weight, how far it may turn towards the body (degrees), the way out of the body in the parent's axes at rest
def kind(n):
    if n.startswith('B_Vest'): return (62., 11., 1., 14. if n[-1] == '1' else 26., np.array([0, 1., 0]))
    if n.startswith('B_Flap'): return (60., 11., 1., 2., np.array([0, -1., 0]))
    return (900. if n[-1] == '1' else 420., 52. if n[-1] == '1' else 37., .25, 180., None)
def tips():
    o = {}
    for i, n in enumerate(NM):
        if n.startswith(('B_Vest', 'B_Flap')) or '_Web' in n: ch = [j for j in range(len(NM)) if r.par[j] == i]; o[i] = np.linalg.norm(Bp[ch[0]] - Bp[i]) if ch else {'V': .17, 'F': .20}.get(n[2], .13 if n[-2] == '2' else .08)
    return o
FLOOR = {}; LEN_ = tips(); SUB = 16
def turn_to(a, b):
    """smallest rotation from unit vectors a to b"""
    c = np.cross(a, b); d = (a * b).sum(-1); s = np.linalg.norm(c, axis=-1); return Ro.from_rotvec(c / np.maximum(s, 1e-9)[..., None] * np.arctan2(s, d)[..., None]).as_matrix()
CALMED = {'Walk2': .8, 'Jog': .9, 'Sprint': 1.3, 'Hit': 1.7}      # webbing: frames over which it is steadied, so that it answers a stroke of the arm with one swing
GAIT = ('Walk2', 'Jog', 'Sprint')
def steady(name, R, loop):
    s = CALMED[name]
    for i in [i for i, n in enumerate(NM) if '_Web' in n]:
        q = r.par[i]; M = R[:, q].transpose(0, 2, 1) @ R[:, i]
        if loop: a = gaussian_filter1d(M[:-1], s, axis=0, mode='wrap'); a = np.concatenate([a, a[:1]])
        else: a = gaussian_filter1d(M, s, axis=0, mode='nearest')
        u, _, v = np.linalg.svd(a); LOC[i] = u @ v
    for i in sorted(LOC): R[:, i] = R[:, r.par[i]] @ LOC[i]
    LOC.clear(); return R
LOC = {}; OPENING = 20.; FAN = {'1': 7., '2': 0., '3': -9.}
def opened(R, root, i, loop):
    """rotation per frame of a spine's root: with the arm above the shoulder the webbing turns up to 20 degrees round the arm towards the victim's view and the spines spread, as on the sprite's attack frames"""
    s, k = NM[i][2], NM[i][-2]; sg = 1 if s == 'L' else -1; p = r.fk(R, root); S_, E_, H_ = (p[:, ix[f'B_{s}_{b}']] for b in ('UpperArm', 'Forearm', 'Hand')); L = np.linalg.norm(E_ - S_, axis=1) + np.linalg.norm(H_ - E_, axis=1); up = np.maximum((H_ - S_)[:, 2], (E_ - S_)[:, 2] * 2.0) / L; w = np.clip((up + .10) / .45, 0, 1); w = w * w * (3 - 2 * w)
    u = unit(H_ - E_) if k == '3' else unit(E_ - S_); par = r.par[i]; e = -(R[:, par] @ BR[par].T @ BR[i])[:, :, 0]; e = unit(e - u * (e * u).sum(1)[:, None]); g = np.cross(u, [0, 1., 0]); ln = np.linalg.norm(g, axis=1); g = g / np.maximum(ln, 1e-6)[:, None]; g = g * np.where(g @ np.array([sg * .8, 0, -1.]) >= 0, 1, -1)[:, None]
    ang = np.arctan2((np.cross(e, g) * u).sum(1), (e * g).sum(1)); a = np.clip(ang, -math.radians(OPENING), math.radians(OPENING)) * w * np.clip(ln / .35, 0, 1); f = np.radians(FAN[k]) * w; m_ = 'wrap' if loop else 'nearest'; a, f = (gaussian_filter1d(q, 1.6, mode=m_) for q in (a, f)); n = np.cross(u, e)
    return Ro.from_rotvec(u * a[:, None]).as_matrix() @ Ro.from_rotvec(n * -f[:, None]).as_matrix()
def swing(name, R, root, t, loop):
    if os.environ.get('FAST'): return R      # tries: joints as modelled, no swing
    R = R.copy(); n = len(R); cyc = 5 if loop and n > 2 else 1; idx = np.concatenate([np.arange(n - 1)] * cyc + [[n - 1]]) if cyc > 1 else np.arange(n); order = sorted(LEN_, key=lambda i: i)
    for i in order:
        par = r.par[i]; k, c, w, lim, out = kind(NM[i]); L = LEN_[i]; p = r.fk(R, root); A = R[:, par] @ BR[par].T @ BR[i]; A = opened(R, root, i, loop) @ A if '_Web' in NM[i] and NM[i][-1] == '1' and name not in GAIT else A; a = -A[:, :, 0]; o = p[:, i]; on = o[idx]; an = a[idx]; Q = Ro.from_matrix(R[:, par] @ BR[par].T)
        if cyc == 1: on = np.vstack([np.repeat(on[:1], 45, 0), on]); an = np.vstack([np.repeat(an[:1], 45, 0), an])
        x = on[0] + an[0] * L; v = np.zeros(3); D = []; dt = 1 / 30 / SUB; ot = (Q.as_matrix() @ out)[idx] if out is not None else None
        if ot is not None and cyc == 1: ot = np.vstack([np.repeat(ot[:1], 45, 0), ot])
        for f in range(len(on)):
            for q in range(SUB):
                u = (q + 1) / SUB; f0 = max(f - 1, 0); o_ = on[f0] * (1 - u) + on[f] * u; a_ = an[f0] * (1 - u) + an[f] * u; a_ = a_ / np.linalg.norm(a_); vo = (on[f] - on[f0]) * 30; hv = 1. if name != 'Death' or NM[i][2] != 'V' else 1 + 2.5 * min(max((f - len(on) + n - 40) / 6, 0), 1); v = v + dt * (k / hv * (o_ + a_ * L - x) + w * hv * G - c * (v - vo * .75)); x = x + dt * v; d = x - o_; l = np.linalg.norm(d); d = d / l; x = o_ + d * L; v = v - d * ((v - vo) @ d)      # hv: nothing holds the back rag of the dead up any more
                if x[2] < FLOOR.get(NM[i][:6], .014): x[2] = FLOOR.get(NM[i][:6], .014); d = x - o_; d /= np.linalg.norm(d); v = v * .6
                if ot is not None:                               # not into the body
                    b = ot[f]; b = b - a_ * (b @ a_); b = b / np.linalg.norm(b); g_ = np.degrees(np.arctan2(d @ b, d @ a_))
                    sd_ = d - a_ * (d @ a_) - b * (d @ b); hi_ = np.radians(34. if NM[i][-1] == '1' else 46.); u_ = np.arctan2(np.hypot(max(d @ b, 0), np.linalg.norm(sd_) * 1.6), d @ a_)
                    if u_ > hi_: e_ = d - a_ * (d @ a_); e_ /= max(np.linalg.norm(e_), 1e-9); w2 = np.arctan2(np.linalg.norm(d - a_ * (d @ a_)), d @ a_) * hi_ / u_; d = a_ * np.cos(w2) + e_ * np.sin(w2); x = o_ + d * L; v = vo + (v - vo) * .7
                    if g_ < -lim: s_ = d - a_ * (d @ a_) - b * (d @ b); d = a_ * np.cos(np.radians(lim)) - b * np.sin(np.radians(lim)) + s_; d /= np.linalg.norm(d); x = o_ + d * L; v = vo + (v - vo) * .5
            D.append(d)
        D = np.array(D); D = D[-n:] if cyc == 1 else D[-(n):]
        if cyc > 1: D[0] = D[-1] = unit(D[0] + D[-1])
        R[:, i] = turn_to(a, unit(D)) @ A
        for j in kin(NM[i])[1:]: R[:, j] = R[:, r.par[j]] @ BR[r.par[j]].T @ BR[j]
    if name in CALMED: R = steady(name, R, loop)
    R, it, worst = push_out(R, root, loop)
    R = clear_web(R, root, loop); R = clear_web(R, root, loop, .002, FLAPS, 'front flaps')      # belt and hip turn under the flaps: here they are pushed the way the surface looks, also sideways
    if name != 'Death':                                        # one even swing of the front pieces over the belt: steadied against the pelvis, then lifted off again over more frames (panel round 2, point 21)
        for k_ in range(2):
            for i in [i for i in VJ if NM[i][2] == 'F']:
                M = R[:, 0].transpose(0, 2, 1) @ R[:, i]; M = np.concatenate([gaussian_filter1d(M[:-1], 1.6, axis=0, mode='wrap')] * 1 + [M[:1]]) if loop else gaussian_filter1d(M, 1.6, axis=0, mode='nearest'); M[-1] = M[0] if loop else M[-1]; u, _, v = np.linalg.svd(M); R[:, i] = R[:, 0] @ (u @ v)
            R = clear_web(R, root, loop, .003, FLAPS, 'steadied flaps'); R, _, wf = push_out(R, root, loop, 'Flap', 1.8)
        print('   front pieces steadied, left mm', round(wf * 1e3, 1), flush=True)
    if name == 'Death':                                        # the front pieces do not reach through the floor
        for k_ in range(20):
            p = r.fk(R, root); X = r.skin(R, p); bad = 0
            for i, idx in {**VJT, **WJ}.items():
                z = X[:, idx, 2]; q_ = np.maximum(.002 - z.min(1), 0); bad = max(bad, q_.max()); far = X[np.arange(n), idx[z.argmin(1)]]; ax = np.cross(far - p[:, i], [0, 0, 1.]); l_ = np.linalg.norm(ax, axis=1); a_ = q_ / np.maximum(l_, .05); a_ = np.maximum(a_, gaussian_filter1d(a_, 1.)); M = Ro.from_rotvec(ax / np.maximum(l_, 1e-6)[:, None] * np.minimum(a_, .4)[:, None]).as_matrix()
                for j in kin(NM[i]): R[:, j] = M @ R[:, j]
            if bad < .001: break
        print('   vest off the floor, rounds', k_, 'left mm', round(bad * 1e3, 1), flush=True); R = clear_web(R, root, loop, what='on the floor: webbing'); R = lay_rag(R, root)
    if it: print('   vest lifted off the body, rounds', it, 'left mm', round(worst * 1e3, 1), flush=True)
    return R
def away(R, i):
    """the way off the body: for the back of the vest as its parent looks; for the front pieces the same, but square to the hanging piece (in a deep stoop the chest looks down into the belt)"""
    if NM[i][2] == 'V': return np.einsum('nab,b->na', R[:, par_(i)] @ BR[par_(i)].T, OUT['V'])
    f = np.einsum('nab,b->na', R[:, par_(i)] @ BR[par_(i)].T, OUT['F']); d = -R[:, i][:, :, 0]; return unit(f - d * (f * d).sum(1)[:, None])
def push_out(R, root, loop, only='', wide=1.):
    n = len(R); JS = [i for i in VJ if NM[i].startswith('B_' + only)]
    for it in range(9):                                        # vest and flaps out of the skin and the trousers, every frame
        p = r.fk(R, root); X = r.skin(R, p); worst = 0; WHO = ''; TURN = {i: np.zeros(n) for i in JS}
        for f in range(n):
            T_ = Tree(X[f], BODY_); TC = Tree(X[f], CLASP_)
            for i in JS:
                i3, w3, own = VJS[i]; P_ = np.einsum('kj,kja->ka', w3, X[f][i3]); fl = NM[i][2] == 'F'; g_ = np.where(own, .004, .003 if fl else .006); d, i_, q, _, nn = T_.near(P_, .07); so = ((P_ - q) * nn).sum(1); dep = np.where((i_ >= 0) & (so < g_) & (own | (so > -.012)), g_ - so, 0); b = away(R[f:f + 1], i)[0]; use = nn @ b > np.where(own, .25 if fl else .1, .3); dep = dep * use / np.maximum(nn @ b, .35)      # own: corners of the cloth; the other points lie in its faces, where skin came through between the corners (panel round 2, point 20)
                if fl:      # in front of the ivory loops: the way out of them, for points in them or close behind (point 11)
                    t_, j_, _ = TC.ray(P_ - b * .004, np.tile(b, (len(P_), 1)), .03); fw = (TC.fn[np.maximum(j_, 0)] @ b) > 0; t2 = TC.ray(P_ + b * (np.nan_to_num(t_) - .0039)[:, None], np.tile(b, (len(P_), 1)), .03)[0]; out_ = np.where(fw, t_, np.where(t_ < .014, t_ + t2, np.nan)) - .004 + .006; dep = np.maximum(dep, np.where(j_ >= 0, np.nan_to_num(out_), 0).clip(0, .03))
                lev = np.maximum(np.linalg.norm(P_ - p[f, i], axis=1), .05); a_ = dep / lev; a_ = np.where(dep < .06, a_, 0); TURN[i][f] = a_.max() if len(a_) else 0; WHO = (NM[i], f, int(own[dep.argmax()]), P_[dep.argmax()].round(3).tolist()) if dep.max() > worst else WHO; worst = max(worst, float(dep.max()))
        if os.environ.get('DBG'): print('   push', it, round(worst * 1e3, 1), WHO)
        if worst < .0015: break
        for i in JS:
            a_ = TURN[i]; a_ = around(a_, loop, wide); ax = np.cross(R[:, i][:, :, 0] * -1, away(R, i)); M = Ro.from_rotvec(unit(ax) * np.minimum(a_, .5)[:, None]).as_matrix(); old = R[:, i].copy(); R[:, i] = M @ old
            for j in kin(NM[i])[1:]: R[:, j] = M @ R[:, j]
    return R, it, worst
def clear_web(R, root, loop, gap=.004, WF=None, what='webbing'):
    """the spines bend round what they would go into: each joint turns away from the trunk, the vest, the trousers and the hand and forearm of its own side; only points that stand clear in the stand count (panel round 1, points 5 and 10)"""
    WFREE = WF or WEBS; n = len(R); md = 'wrap' if loop else 'nearest'; sel = slice(0, n - 1) if loop else slice(0, n)
    for it in range(14):
        X = r.skin(R, r.fk(R, root)); p = r.fk(R, root); worst = 0; RV = {i: np.zeros((n, 3)) for i in WFREE}
        for f in range(n):
            T_ = {s: Tree(X[f], WALL[s]) for s in 'LRTB'}
            for i, q in WFREE.items():
                dep, nn = 0, None
                for w_, far in ((('T', .10), (NM[i][2], .032))[:2 if NM[i][-2] == '3' else 1] if '_Web' in NM[i] else (('B', .05),)):      # the hand and forearm stop only the lowest spine, the others are rooted there
                    d, i_, y, _, n2 = T_[w_].near(X[f][q], far); so = ((X[f][q] - y) * n2).sum(1); e_ = np.where((i_ >= 0) & (np.abs(so) > .5 * d) & (so < gap), gap - so, 0); dep, nn = (e_, n2) if nn is None else (np.maximum(dep, e_), np.where((e_ > dep)[:, None], n2, nn))
                k = int(dep.argmax()); worst = max(worst, float(dep[k]))
                if dep[k] > .0005: a = X[f][q[k]] - p[f, i]; l = max(np.linalg.norm(a), .04); c = np.cross(a / l, nn[k]); RV[i][f] = c / max(np.linalg.norm(c), .3) * min(dep[k] / l, .35)
        if worst < .0015: break
        for i, v in RV.items():
            a_ = np.linalg.norm(v, axis=1)
            if not a_.any(): continue
            w = around(a_, loop); ax = gaussian_filter1d(v[sel], 1.5, axis=0, mode=md); ax = np.vstack([ax, ax[:1]]) if loop else ax; l = np.linalg.norm(ax, axis=1); M = Ro.from_rotvec(ax / np.maximum(l, 1e-9)[:, None] * np.minimum(w, .35)[:, None]).as_matrix()
            for j in kin(NM[i]): R[:, j] = M @ R[:, j]
    print(f'   {what} bent round the body, rounds', it, 'left mm', round(worst * 1e3, 1), flush=True); return R
def lay_rag(R, root):
    """the hem of the back rag sinks on belt and trousers until its cloth touches (from f43 on the body lies still)"""
    b2 = ix['B_VestB2']; q = np.nonzero((r.W[:, b2] > .05) & np.isin(BASE, ('Vest', 'VestIn', 'Tufts')))[0]; X = r.skin(R[-1:], r.fk(R[-1:], root[-1:])); T_ = Tree(X[0], BODY_); best = 0
    def turned(R, a): ax = unit(np.cross(-R[:, b2][:, :, 0], [0, 0, -1.])); M = Ro.from_rotvec(ax * np.atleast_1d(a)[:, None]).as_matrix(); R = R.copy(); R[:, b2] = M @ R[:, b2]; return R
    def depth(a): x = r.skin(turned(R[-1:], a), r.fk(R[-1:], root[-1:]))[0][q]; d, i_, y, _, nn = T_.near(x, .1); so = ((x - y) * nn).sum(1); return np.maximum(-so, 0) * (i_ >= 0)
    d0 = depth(0.)
    for a in np.radians(np.arange(1, 26)):
        if np.maximum(depth(a) - np.maximum(d0, .0015), 0).max() > 0: break
        best = a
    f = np.arange(len(R)); print('   back rag laid down deg', round(math.degrees(best), 1), 'deepest mm', round(1e3 * float(depth(best).max()), 1), flush=True); return turned(R, best * np.clip((f - 42) / 6, 0, 1) ** 2 * (3 - 2 * np.clip((f - 42) / 6, 0, 1)))
def around(a_, loop, wide=1.):
    """a correction runs in and out softly; in a loop the last frame is the first one and does not count twice (that left 14 to 18 mm at the joint)"""
    md = 'wrap' if loop else 'nearest'; q = a_[:-1] if loop else a_; q = np.maximum(q, gaussian_filter1d(maximum_filter1d(q, 7 if wide == 1 else 11, mode=md), 1.8 * wide, mode=md)); return np.r_[q, q[:1]] if loop else q
par_ = lambda i: r.par[i]
OUT = {'V': np.array([0, 1., 0]), 'F': np.array([0, -1., 0])}; VJ = {i: np.nonzero((r.W[:, i] > .45) & np.isin(BASE, ('Vest', 'VestIn')))[0] for i, n in enumerate(NM) if n.startswith(('B_Vest', 'B_Flap'))}; VJT = {i: np.nonzero((r.W[:, i] > .45) & np.isin(BASE, ('Vest', 'VestIn', 'Tufts')))[0] for i in VJ}; WJ = {i: np.nonzero((r.W[:, kin(n)].sum(1) > .45) & np.isin(BASE, ('Web', 'Spine1', 'Spine2', 'Spine3')))[0] for i, n in enumerate(NM) if '_Web' in n and n[-1] == '1'}; WJ = {i: v for i, v in WJ.items() if len(v)}; BODY_ = F[np.isin(BASE[F[:, 0]], ('Skin', 'Trousers', 'Belt')) & (np.maximum(ARM['L'], ARM['R'])[F].max(1) < .3)]
_fc = lambda m: F[m[F].all(1)]; _tr = np.isin(BASE, ('Skin', 'Vest', 'Trousers', 'Belt')) & (np.maximum(ARM['L'], ARM['R']) < .3); WALL = {'T': _fc(_tr), 'B': BODY_, **{s: _fc(SKIN & (AW[s] > .6)) for s in 'LR'}}; WEBS = {}; CLASP_ = F[BASE[F[:, 0]] == 'Clasp']; VJS = {}
for i_ in VJ:      # points that hold a joint off the body: the corners of the cloth and points in its faces
    fl_ = NM[i_][2] == 'F'; q_ = F[np.isin(BASE[F[:, 0]], ('Vest', 'Tufts') if fl_ else ('Vest',)) & (r.W[F, i_].mean(1) > .30)]; w_ = np.array([(a / 5, b / 5, 1 - a / 5 - b / 5) for a in range(6) for b in range(6 - a) if max(a, b, 5 - a - b) < 5]) if fl_ else np.array([[1 / 3] * 3, [.5, .5, 0], [0, .5, .5], [.5, 0, .5]]);      # the front pieces closely: a loop is no wider than one of their triangles
    a_ = np.unique(np.r_[VJ[i_], VJT[i_]]) if NM[i_][2] == 'F' else VJ[i_]; VJS[i_] = (np.r_[np.repeat(a_[:, None], 3, 1), np.repeat(q_, len(w_), 0)], np.r_[np.tile([[1., 0, 0]], (len(a_), 1)), np.tile(w_, (len(q_), 1))], np.r_[np.ones(len(a_), bool), np.zeros(len(q_) * len(w_), bool)])
FLAPS = {i: q[r.W[q, i] > .6] for i, q in VJT.items() if NM[i].startswith('B_Flap')}
for i_, n_ in enumerate(NM):
    if '_Web' not in n_: continue
    q_ = np.nonzero(np.isin(PT, [f'Web.{n_[2]}'] + [f'Spine{k}.{n_[2]}' for k in (1, 2, 3)]) & (r.W[:, i_] > .4))[0]; X0_ = r.skin(CL0[0], CL0[1])[0] if 'CL0' in globals() else r.V; d_ = Tree(X0_, WALL[n_[2]]).near(X0_[q_])[0]; d_ = np.minimum(d_, Tree(X0_, WALL['T']).near(X0_[q_])[0]); q_ = q_[d_ > .02]
    if len(q_): WEBS[i_] = q_
