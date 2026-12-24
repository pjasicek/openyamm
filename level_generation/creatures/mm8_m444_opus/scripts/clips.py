"""Step 2d: the wererat's clips. Body and arms come from the donor (world rotations on our joints); the crouch, the turn of the hips and the lead step in the blow are ours; both wrists are solved
from the forearm and a chosen blade or palm direction, never copied; beard and pouches are simulated against the cloth. Reads work/rig.npz, donor.npz, donor_clips.json (source names stay out of git);
writes work/clips.npz (30 fps, world matrices per joint) and prints the measurements. clips.py [clip ...] redoes only these. Run with claude_shared/gltf_venv."""
import json, math, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d, maximum_filter1d, minimum_filter
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); import plant, corpse, calm; g = np.load(P / 'work/rig.npz'); d = np.load(P / 'work/donor.npz'); SRC = json.loads((P / 'work/donor_clips.json').read_text()); NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}; par = g['parent'].copy(); Bp, BR = g['pos'], g['R']
par[[ix[k] for k in ('BeardC1', 'BeardL1', 'BeardR1')]] = ix['B_Head']      # simulated on the head; in the file they hang on the neck, so that a head turned by the game does not press the beard into the chest
dn = [str(x) for x in d['names']]; DJ = [dn.index(str(x)) if str(x) else -1 for x in g['donor']]; V, W = g['v'], g['w']; PARTS = [str(x) for x in g['parts']]; part = g['part']; PT = np.array(PARTS)[part]
SP, TH, CA, FO = (dn.index(x) for x in ('Bip01 Spine', 'Bip01 L Thigh', 'Bip01 L Calf', 'Bip01 L Foot')); bp = d['bind_p']; seg = lambda a, b: np.linalg.norm(bp[a] - bp[b])
leg = lambda s: np.linalg.norm(Bp[ix[f'B_{s}_Thigh']] - Bp[ix[f'B_{s}_Calf']]) + np.linalg.norm(Bp[ix[f'B_{s}_Calf']] - Bp[ix[f'B_{s}_Foot']]); K = leg('L') / (seg(TH, CA) + seg(CA, FO)); print('leg ratio', round(K, 3))
P0 = d[SRC['stand'] + '|p'][0, SP]; loc = np.array([BR[par[i]].T @ (Bp[i] - Bp[par[i]]) if par[i] >= 0 else Bp[i] for i in range(len(NM))])
SOLE = np.array([n.startswith('Boot') for n in PARTS])[part] & (W[:, [ix[f'B_{s}_{x}'] for s in 'LR' for x in ('Foot', 'Toe0')]].sum(1) > .9); ROLL, BLADE = {}, {}; BODY = PT != 'Sword'
U = lambda *v: np.array(v, float) / np.linalg.norm(v)
CARRY = U(.40, -.02, .92)                                  # the blade at rest: up, slanted to his left before the chest
exec((P / 'scripts/cliplib.py').read_text())
rv = lambda a: Ro.from_rotvec(a).as_matrix(); Rz = lambda a: rv(np.outer(np.atleast_1d(a), (0, 0, 1.)))
LEAN, UP = .285, .36                                       # radians: trunk forward, head up again
def fill(R):
    """Joints that only follow: twist joints, fingers, sword."""
    for s in 'LR':
        c, u, f, h = (ix[f'B_{s}_{x}'] for x in ('Clavicle', 'UpperArm', 'Forearm', 'Hand')); Q = lambda i: R[:, i] @ BR[i].T
        for j, base, a_, b_, k in ((f'B_{s}_UpperArmTwist', u, c, u, -.55), (f'B_{s}_ForearmTwist', f, f, h, .8)):
            a = np.unwrap(twist(np.einsum('nji,njk,nkl->nil', R[:, base], Q(b_) @ Q(a_).transpose(0, 2, 1), R[:, base]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); R[:, ix[j]] = R[:, base] @ rx(k * a)
        ROLL[s] = (round(math.degrees(a.min())), round(math.degrees(a.max())))
    for i, n in enumerate(NM):
        if DJ[i] < 0 and 'Twist' not in n: R[:, i] = R[:, par[i]] @ BR[par[i]].T @ BR[i]
    H = ix['B_L_Hand']; Q = R[:, H] @ BR[H].T; n_ = len(R)
    for i, n in enumerate(NM):                             # the open left hand: fingers a little spread and bent, moving by CURL
        if n.startswith('B_L_Finger'):
            f_, k = int(n[10]), int(n[11:] or 0); ang = np.broadcast_to(CURL[0], n_) * ((.45, .75, .95, 1.05, 1.2)[f_]) * (k + 1) + (0 if f_ else .10 * k); R[:, i] = Q @ rv(np.outer(ang, AXL)) @ BR[i]
    return R
CURL = [.10]; AL, PL = U(.5499, -.1362, -.8241), U(-.8315, .0036, -.5555); PL = PL - AL * (PL @ AL); PL /= np.linalg.norm(PL); AXL = np.cross(AL, PL); HL0 = np.stack([AL, PL, np.cross(AL, PL)], -1)
def palm(R, n, tip=.36):
    """The left hand from its forearm: palm towards n (as far as the forearm's roll allows), hand tipped back by `tip` radians."""
    f, h = ix['B_L_Forearm'], ix['B_L_Hand']; a = -R[:, f][:, :, 0]; n = np.broadcast_to(n, a.shape); q = unit(n - (n * a).sum(1)[:, None] * a); t = np.broadcast_to(tip, len(R))[:, None]; e = np.cos(t) * a - np.sin(t) * q; q = np.cos(t) * q + np.sin(t) * a; R[:, h] = np.stack([e, q, np.cross(e, q)], -1) @ HL0.T @ BR[h]; return R
def pose(R, p, lean=0., spread=4.0, up=0.):
    n = len(R); out = np.zeros((n, len(NM), 3, 3))
    for i, k in enumerate(DJ):
        if k >= 0: out[:, i] = R[:, k]
    up = np.broadcast_to(up, n) + UP
    for n_, k in (('B_Head', 1), ('B_Neck', .4)): out[:, ix[n_]] = out[:, ix[n_]] @ rv(np.outer(-up * k, (0, 1, 0)))
    lean = np.broadcast_to(lean, n) + LEAN
    for s, k in (('L', 1), ('R', -1)):
        for x in ('Thigh', 'Calf'): i = ix[f'B_{s}_{x}']; out[:, i] = rv(np.array([0, -k * math.radians(spread), 0])) @ out[:, i]
    for i, n_ in enumerate(NM):
        f = .35 if n_ == 'B_Pelvis' else .7 if n_ == 'B_Spine' else 1 if n_ in ('B_Spine1', 'B_Neck', 'B_Head') or any(x in n_ for x in ('Clavicle', 'Arm', 'Forearm', 'Hand')) else 0
        if f: out[:, i] = rx(lean * f) @ out[:, i]
    BLADE['donor'] = out[:, ix['B_R_Hand']][:, :, 1].copy(); return out, (p[:, SP] - P0) * K + [Bp[0, 0], Bp[0, 1], K * P0[2]]
def crouch(R, root, dz, dxy=(0, 0)):
    """The pelvis goes down (and along) while the ankles stay; the knees give."""
    p = fk(R, root); n = len(R); keep = {k: (p[:, ix[f'B_{k}_Foot']].copy(), R[:, ix[f'B_{k}_Foot']] @ BR[ix[f'B_{k}_Foot']].T, R[:, ix[f'B_{k}_Toe0']] @ BR[ix[f'B_{k}_Toe0']].T) for k in 'LR'}; root = root + np.stack([np.broadcast_to(dxy[0], n), np.broadcast_to(dxy[1], n), -np.broadcast_to(dz, n)], -1)
    for k, (A, a, b) in keep.items(): R, _ = FEET.ik(R, root, k, A, a, b)
    return R, root
def armik(sh, wr, pole, side):
    """World axes of upper arm and forearm that bring the wrist to wr, elbow towards pole."""
    u, f, h = (ix[f'B_{side}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand')); a, b = np.linalg.norm(Bp[f] - Bp[u]), np.linalg.norm(Bp[h] - Bp[f]); v = wr - sh; l = min(np.linalg.norm(v), .985 * (a + b)); D = v / np.linalg.norm(v); e = np.asarray(pole, float); e = U(*(e - (e @ D) * D)); c = (a * a + l * l - b * b) / (2 * a * l); el = sh + D * a * c + e * a * math.sqrt(1 - c * c); wr = sh + D * l; d1, d2 = U(*(el - sh)), U(*(wr - el)); out = []
    n1 = U(*np.cross(d1, d2))
    for i, dr, r0 in ((u, d1, U(*(Bp[f] - Bp[u]))), (f, d2, U(*(Bp[h] - Bp[f])))): n0 = U(*np.cross(r0, (0, -1., 0))); F0 = np.stack([r0, n0, np.cross(r0, n0)], -1); F1 = np.stack([dr, n1, np.cross(dr, n1)], -1); out.append(F1 @ F0.T @ BR[i])
    return out, math.degrees(math.acos(np.clip(d1 @ d2, -1, 1)))
ARM = {s: [ix[f'B_{s}_{x}'] for x in ('UpperArm', 'Forearm')] for s in 'LR'}; S_REL, D_REL = {}, {}
def arms(R, share=.5, w=0., wl=None):
    """Arms in the stand's own hold plus a share of the donor's movement; w (n): how much of the donor's plain arm instead."""
    C = R[:, ix['B_Spine1']]; w_ = np.broadcast_to(w, len(R)); wl = w_ if wl is None else np.broadcast_to(wl, len(R))
    for s in 'LR':
        w = wl if s == 'L' else w_
        for k, i in enumerate(ARM[s]):
            rel = np.einsum('nji,njk->nik', C, R[:, i]); mv = Ro.from_rotvec((Ro.from_matrix(rel) * Ro.from_matrix(D_REL[s][k]).inv()).as_rotvec() * share); own = (mv * Ro.from_matrix(S_REL[s][k])); q = own * Ro.from_rotvec((own.inv() * Ro.from_matrix(rel)).as_rotvec() * w[:, None]); R[:, i] = C @ q.as_matrix()
    return R
def onchest(R, v, share=1.):
    """A direction that goes with the chest from the stand's chest."""
    q = Ro.from_matrix(R[:, ix['B_Spine1']] @ C0.T); return Ro.from_rotvec(q.as_rotvec() * share).apply(v)
def nod(R): q = np.einsum('nji,njk->nik', R[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T, R[:, ix['B_Head']] @ BR[ix['B_Head']].T); return np.arctan2(q[:, 2, 1], q[:, 2, 2]), np.einsum('nij,j->ni', R[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T, (1., 0, 0))
CHIN = [None]; TURN = .46
def chin(R, room=.03):
    """The head does not nod further towards the chest than in the stand: the beard has no room under it."""
    a, ax = nod(R); lim = CHIN[0] + room; b = np.where(a > lim - .06, lim - .06 + .06 * np.tanh((a - lim + .06) / .06), a) - a; b = np.minimum(b, gaussian_filter1d(b, 1.5, mode='nearest'))
    for n_, k in (('B_Head', 1), ('B_Neck', .5)): R[:, ix[n_]] = rv(ax * (b * k)[:, None]) @ R[:, ix[n_]]
    C = R[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T; q = np.einsum('nji,njk->nik', C, R[:, ix['B_Head']] @ BR[ix['B_Head']].T); y = np.arctan2(q[:, 0, 1] * -1, q[:, 1, 1]); y = np.unwrap(y); s = gaussian_filter1d(soft(y, -TURN, TURN, .25) - y, 1.5, mode='nearest')      # nor does it turn so far that the beard lies on a collar wing
    for n_, k in (('B_Head', 1), ('B_Neck', .5)): R[:, ix[n_]] = rv(C[:, :, 2] * (s * k)[:, None]) @ R[:, ix[n_]]
    q = np.einsum('nji,njk->nik', C, R[:, ix['B_Head']] @ BR[ix['B_Head']].T); y = np.arctan2(q[:, 0, 2], q[:, 2, 2]); s = gaussian_filter1d(soft(y, -.20, .20, .12) - y, 1.5, mode='nearest')
    for n_, k in (('B_Head', 1), ('B_Neck', .5)): R[:, ix[n_]] = rv(C[:, :, 1] * (s * k)[:, None]) @ R[:, ix[n_]]
    return R
# --- beard and pouches: Verlet chains against the clothes' own front, in the frame of the cloth under each point
FRONT = np.isin(PT, ('Jumper', 'Collar', 'Shirt', 'Bandolier', 'Belt', 'Buckle')); F_ = g['f'][FRONT[g['f'][:, 0]]]; bc = np.array([(i, j, 8 - i - j) for i in range(9) for j in range(9 - i)]) / 8; T_ = V[F_]; nn = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); T_ = T_[nn[:, 1] < 0]; q = np.einsum('bi,fic->fbc', bc, T_).reshape(-1, 3)
GX, GZ, GS = -.30, .95, .006; HF = np.full((101, 110), .2); a_, b_ = ((q[:, 0] - GX) / GS).round().astype(int), ((q[:, 2] - GZ) / GS).round().astype(int); ok = (a_ >= 0) & (a_ < 101) & (b_ >= 0) & (b_ < 110) & (np.abs(q[:, 0]) < .30); np.minimum.at(HF, (a_[ok], b_[ok]), q[ok, 1]); HF = minimum_filter(HF, 3)
def front(x):
    i = np.clip((x[..., 0] - GX) / GS, 0, 99.99); k = np.clip((x[..., 2] - GZ) / GS, 0, 108.99); a, b = i.astype(int), k.astype(int); u, w = i - a, k - b; return HF[a, b] * (1 - u) * (1 - w) + HF[a + 1, b] * u * (1 - w) + HF[a, b + 1] * (1 - u) * w + HF[a + 1, b + 1] * u * w
CH = {'BeardC': ('Lock.A',), 'BeardL': ('Lock.C', 'Lock.E'), 'BeardR': ('Lock.B', 'Lock.D'), 'Drop1': ('Drop.0',), 'Drop2': ('Drop.1',), 'Drop3': ('Drop.2',)}; CV = V[FRONT]; CW = W[FRONT]; TREE = cKDTree(CV); FALL = {}
def strands(R, p, loop, lie=False, dur=None):
    n = len(R); hold = 1 - ss(.45, .62, np.arange(n) / (n - 1)) if lie else np.ones(n); S = 4; dt = (dur or (n - 1) / 30) / (n - 1) / S; A = R @ BR.transpose(0, 2, 1)[None]; t = p - np.einsum('njab,jb->nja', A, Bp); order = list(range(n - 1)) * 3 + [n - 1] if loop else list(range(n))
    for pre, of in CH.items():
        beard = pre[0] == 'B'; ids = [ix[f'{pre}{k}'] for k in (1, 2, 3)] if beard else [ix[pre]]; m = np.isin(PT, of); tipz = V[m][:, 2].min(); low = V[m][V[m][:, 2] < tipz + .02].mean(0); X0 = np.array([Bp[i] for i in ids] + [low if not beard else Bp[ids[-1]] - BR[ids[-1]][:, 0] * .06]); L = np.linalg.norm(np.diff(X0, axis=0), axis=1); pi = par[ids[0]]
        thick = np.array([.010] * len(X0)) if beard else np.full(len(X0), .020); gap = front(X0) - X0[:, 1]; clear = np.minimum(np.maximum(gap, .004), thick + .004); wq = np.array([CW[TREE.query(x, 6)[1]].mean(0) for x in X0]); M = np.einsum('kj,njab->nkab', wq, A); tq = np.einsum('kj,nja->nka', wq, t); Mi = np.linalg.inv(M); rest = R[:, pi] @ BR[pi].T; an = p[:, ids[0]]
        st = (.10, .055, .035) if beard else (.012,); drag = .90 if beard else .955
        def push(x, f0, f1, u):
            Mi_ = Mi[f0] * (1 - u) + Mi[f1] * u; tq_ = tq[f0] * (1 - u) + tq[f1] * u; y = np.einsum('kab,kb->ka', Mi_, x - tq_); need = np.maximum(0, y[:, 1] - (front(y) - clear)); need[0] = 0; M_ = M[f1] if u > .5 else M[f0]; return x - np.einsum('kab,kb->ka', M_, np.c_[0 * need, need, 0 * need])
        def step(f0, f1, u, x, xo):
            a = an[f0] * (1 - u) + an[f1] * u; Q = rest[f1] if u > .5 else rest[f0]; v = (x - xo) * drag; sp = np.linalg.norm(v, axis=1, keepdims=True); v *= np.minimum(1, .02 / np.maximum(sp, 1e-9)); xn = x + v + np.array([0, 0, -9.8]) * dt * dt; T = a + (X0 - X0[0]) @ Q.T; xn[1:] += (T - xn)[1:] * (np.array(st) * (hold[f1] if beard else 1))[:, None]; xo = x.copy(); xn[0] = a
            for _ in range(5):
                for k in range(len(L)): e = xn[k + 1] - xn[k]; xn[k + 1] = xn[k] + e / np.linalg.norm(e) * L[k]
                xn = push(xn, f0, f1, u); xn[1:, 2] = np.maximum(xn[1:, 2], .02)
            return xn, xo
        x = an[order[0]] + (X0 - X0[0]) @ rest[order[0]].T; xo = x.copy(); OUT = np.zeros((n, len(X0), 3))
        for _ in range(90 * S): x, xo = step(order[0], order[0], 0, x, xo)
        for c, f in enumerate(order):
            if c:
                for s in range(S): x, xo = step(order[c - 1], f, (s + 1) / S, x, xo)
            OUT[f] = x - x[0]
        if loop: OUT[-1] = OUT[0]
        gf = (lambda q, s: gaussian_filter1d(q[:-1], s, axis=0, mode='wrap')[np.r_[0:n - 1, 0]]) if loop else (lambda q, s: gaussian_filter1d(q, s, axis=0, mode='nearest')); OUT = gf(OUT, 1.0)
        for _ in range(2): fix = np.array([push(an[f] + OUT[f], f, f, 0) - an[f] - OUT[f] for f in range(n)]); OUT = OUT + gf(fix, .6)
        rel = np.einsum('nji,nkj->nki', rest, OUT)
        if pre not in FALL: FALL[pre] = rel[0].copy()
        elif not loop: u_ = 1 - ss(0, .15, np.arange(n) / 30); u_ = u_ if lie else np.maximum(u_, 1 - ss(0, .15, np.arange(n)[::-1] / 30)); rel = rel * (1 - u_[:, None, None]) + FALL[pre] * u_[:, None, None]; OUT = np.einsum('nij,nkj->nki', rest, rel)
        def orient():
            for k, i in enumerate(ids):
                d_ = unit(OUT[:, k + 1] - OUT[:, k]); bx = R[:, par[i]] @ BR[par[i]].T @ BR[i]; r0 = unit(X0[k + 1] - X0[k]); a = np.einsum('nij,j->ni', bx @ BR[i].T, r0); ax = np.cross(a, d_); s_ = np.linalg.norm(ax, axis=1); R[:, i] = rv(ax / np.maximum(s_, 1e-9)[:, None] * np.arctan2(s_, (a * d_).sum(1))[:, None]) @ bx
        orient(); own = W[m][:, ids]; sel = np.nonzero(m)[0][own.sum(1) > .15]; own = W[sel][:, ids]; cq = np.array([CW[q_].mean(0) for q_ in TREE.query(V[sel], 4)[1]]); g0 = np.minimum(front(V[sel]) - V[sel][:, 1], .006); worst = 0
        for it in range(6):                                # the real vertices against the cloth: what is still inside moves its joints out
            q_ = skin(R, fk(R, p[:, 0]), sel); push_ = np.zeros_like(OUT)
            for f in range(n):
                Mv = np.einsum('vj,jab->vab', cq, A[f]); y = np.linalg.solve(Mv, (q_[f] - cq @ t[f])[..., None])[..., 0]; nd = np.maximum(0, y[:, 1] - front(y) + g0); nd[nd > .15] = 0
                for k in range(len(ids)): s_ = nd * np.minimum(1, own[:, k:].sum(1) * 1.2) * (own[:, k] > .1); v_ = s_.argmax(); push_[f, k + 1] = -Mv[v_][:, 1] * s_[v_]
            worst = float(np.linalg.norm(push_, axis=2).max())
            if worst < .001: break
            push_[:, 1:] = np.where((np.linalg.norm(push_, axis=2)[:, 1:] > 0)[..., None], push_[:, 1:], 0); sm_ = gf(push_, .8); OUT += np.where(np.linalg.norm(push_, axis=2, keepdims=True) > np.linalg.norm(sm_, axis=2, keepdims=True), push_, sm_)
            if loop: OUT[-1] = OUT[0]
            orient()
        if worst > .002: print('  strand', pre, 'still in the cloth mm', round(worst * 1000, 1))
    return R
CL, INFO = {}, {}; FEET = plant.Planter(g, fk); PUSH = dict(Walking=(24., 7), Running=(8., 3)); STRIDE = dict(Walking=1.72, Running=3.1, Sprint=4.3); DUR = dict(Walking=.78, Running=.667, Sprint=.60)      # seconds as played: the game walks him at 2.4 to 2.8, chases at 4.9 to 5.6 and, under MAW, 8.3 to 8.7 m/s
FL, FR = (.165, -.215, math.radians(6)), (-.185, -.035, math.radians(-20)); FA = (-.175, -.215, math.radians(-14))      # footprints (ball of the foot): the stand, left foot ahead; FA: where the right foot steps in the blow
def steps(name, n):
    e = n - 1; return {'Standing': dict(L=[(0, e, FL)], R=[(0, e, FR)]), 'Fidget': dict(L=[(0, e, FL)], R=[(0, e, FR)]),
        'Attack': dict(L=[(0, e, FL)], R=[(0, 4, FR, .05), (12, 25, FA, .045), (34, e, FR)]), 'Hit': dict(L=[(0, e, FL)], R=[(0, 1, FR, .045), (8, 14, (FR[0] - .01, FR[1] + .11, FR[2]), .04), (22, e, FR)]),
        'Death': dict(L=[(0, 6, FL), (12, e, 'free')], R=[(0, 1, FR), (4, e, 'free')]), 'Walking': dict(L=[(24, 42, None)], R=[(8, 26, None)]), 'Running': dict(L=[(12, 18, None)], R=[(25, 32, None)]), 'Sprint': dict(L=[(7, 10, None)], R=[(15, 18, None)])}[name]
ONLY = sys.argv[1:]; wanted = lambda n: not ONLY or n in ONLY or n == 'Standing'
if ONLY: CL.update({k: v for k, v in np.load(P / 'work/clips.npz').items()})
def put(name, R, root, loop=False):
    if not wanted(name): return
    R, root = FEET.apply(name, R, root, steps(name, len(R)), STRIDE[name] / (len(R) - 1) if name in STRIDE else 0., push=PUSH.get(name, (0., 6)), fade=dict(Walking=12).get(name, plant.FADE))
    if name in calm.CALM: R, root = calm.calm(name, R, root, FEET, fk)
    CHIN[0] = nod(R)[0].max() if CHIN[0] is None else CHIN[0]; R = fill(R if name == 'Death' else chin(R)); p = fk(R, root); R = strands(R, p, loop, name == 'Death', DUR.get(name)); p = fk(R, root); CL[name + '|R'], CL[name + '|p'], CL[name + '|s'] = R, p, np.array(DUR.get(name, (len(R) - 1) / 30))
    s = skin(R, p, BODY); z = s[..., 2]; J = np.linalg.norm(np.diff(p[:, [ix[x] for x in ('B_Pelvis', 'B_Spine1', 'B_Head', 'B_R_Hand', 'B_L_Hand')]], axis=0), axis=2) * 1000; h = R[:, ix['B_Head']][:, 2, 2]; INFO[name] = {'frames': len(R), 's': round((len(R) - 1) / 30, 3), 'low mm': (round(z.min() * 1000), round(z.min(1).max() * 1000)), 'height0': round(float(z[0].max() - z[0].min()), 3), 'head pitch': (round(math.degrees(math.asin(h.min()))), round(math.degrees(math.asin(h.max())))), 'max step mm pelvis/chest/head/RH/LH': J.max(0).round().astype(int).tolist(), 'roll': dict(ROLL)}
DROP = .082; PALM = U(-.15, -.25, -1)
# --- standing: crouched, sword upright before the chest, left hand open and ahead; breathing layered on it
R, p, t = donor('stand', dur=3.0); R[:], p[:] = R[0], p[0]; br = np.sin(2 * math.pi * t / 3); b2 = np.sin(2 * math.pi * t / 3 + .9); R, root = pose(R, p, lean=.013 * br); root[:, 1] += .02; R, root = crouch(R, root, DROP + .004 * b2, (.004 * np.sin(2 * math.pi * t / 3 - .6), 0))
C0 = R[0, ix['B_Spine1']].copy(); D_REL.update({s: [C0.T @ R[0, i] for i in ARM[s]] for s in 'LR'}); p = fk(R, root); HOLD = {'R': (np.array([-.175, -.385, 1.085]), (-1, .60, -.60)), 'L': (np.array([.440, -.300, 1.075]), (.75, .75, -1.0))}
for s, (wr, pole) in HOLD.items(): M, el = armik(p[0, ix[f'B_{s}_UpperArm']], wr, pole, s); S_REL[s] = [C0.T @ m for m in M]; print('stand elbow', s, round(el), 'shoulder', p[0, ix[f'B_{s}_UpperArm']].round(3))
for s, k in (('L', 1), ('R', -1)): i = ix[f'B_{s}_Clavicle']; R[:, i] = rv(np.outer(.016 * br * k, (0, -1, 0))) @ R[:, i]
R = arms(R, 0.); CURL[0] = .10 + .02 * b2; R = palm(wield(R, unit(CARRY + np.outer(.012 * b2, (0, -1, 0)))), PALM); root = floor(R, root, 'feet', 0); put('Standing', R, root, True); S0, s0 = CL['Standing|R'][0].copy(), CL['Standing|p'][0, 0].copy()
def seat(R, root, fl='feet', sig=.6): return floor(R, root, fl, sig)
def once(name, src, warp=None, ein=.12, eout=.2, lean=0., up=0., dur=None, out=True, dz=DROP, dxy=(0, 0), yaw=None, share=.5, w=0., wl=None):
    """Donor clip -> our body, crouch and arms, eased out of and into the stand. yaw (n): extra turn of the hips; w (n): the donor's plain arms."""
    R, p, t = donor(src, warp, dur=dur); ev = lambda x: np.interp(t, *zip(*x)) if isinstance(x, list) else x; sm = lambda x: gaussian_filter1d(np.broadcast_to(ev(x), len(t)).astype(float), 1.5, mode='nearest'); R, root = pose(R, p, sm(lean), up=sm(up)); root[:, 1] += .02
    if yaw is not None: y = sm(yaw); R[:, ix['B_Pelvis']] = Rz(y) @ R[:, ix['B_Pelvis']]; R[:, ix['B_Spine']] = Rz(y * .5) @ R[:, ix['B_Spine']]
    R = arms(R, share, sm(w), None if wl is None else sm(wl)); R, root = crouch(R, root, sm(dz), (sm(dxy[0]), sm(dxy[1]))); e = 1 - ss(0, ein, t); e = np.maximum(e, ss(t[-1] - eout, t[-1], t)) if out else e; return R, root, t, e
def ease(R, root, e): return blend(fill(R), root, S0, s0, e)
bl = lambda a, b, w: unit(a * (1 - w[:, None]) + b * w[:, None])
def loop(name, src, close, dur, fl, carry, share, arm, palmn, dz, lean, out=0., wl=.7, up=0.):
    if not wanted(name): return
    R, p, t = donor(src, close=close, dur=dur); R, root = pose(R, p, lean, 2.0, up); R = arms(R, arm, 0., wl); R, root = crouch(R, root, dz); q = BLADE['donor']; q = gaussian_filter1d(q[:-1], 1.5, axis=0, mode='wrap')[np.r_[0:len(q) - 1, 0]]
    if out: R = swing(R, out=out)
    CURL[0] = .20; R = palm(wield(R, unit(carry + share * (q - q.mean(0)))), palmn, .10); c = root[:-1].mean(0); root[:, :2] -= c[:2] - s0[:2]; root = floor(R, root, fl, 1.2)
    if fl == 'low': z = gaussian_filter1d(skin(R, fk(R, root), SOLE)[..., 2].min(1), 1.0, mode='wrap'); root[:, 2] -= .55 * np.maximum(z, 0)
    z = skin(R, fk(R, root), SOLE)[..., 2].min(1); root[:, 2] += np.maximum(0, gaussian_filter1d(np.maximum(-z, 0), 1.2, mode='wrap').max() * (z.min() < -.004) * ss(.03, 0, z) - .002); R[-1], root[-1] = R[0], root[0]; put(name, R, root, True)
loop('Walking', 'walk', .05, 1.133, 'loop', U(.22, -.62, .72), .5, .9, U(-1, .25, -.2), .035, -.08, up=.08)
loop('Running', 'run', .033, 1.1, 'low', U(.02, -.62, .78), .5, .9, U(-1, 0, -.3), .02, -.06, up=.08); loop('Sprint', 'run', .033, .633, 'low', U(.02, -.62, .78), .5, .9, U(-1, 0, -.3), .02, -.02, up=.10)
if wanted('Attack'):                                       # backhand: wound up over the left shoulder, level cut to his right; hips turn, right foot steps in
    R, root, t, e = once('Attack', 'attack', [(0, .13), (.10, .22), (.20, .30), (.30, .385), (.467, .55), (.59, .68), (.73, .80), (.99, 1.0), (1.467, 1.42)], ein=.27, eout=.24, lean=[(0, 0), (.18, .16), (.33, .02), (.467, -.22), (.77, -.20), (1.17, -.05), (1.467, 0)], up=[(0, 0), (.467, -.06), (.77, -.12), (1.27, 0)],
        dz=[(0, DROP), (.20, .105), (.467, .075), (.73, .06), (1.07, .075), (1.467, DROP)], dxy=([(0, 0), (.20, .02), (.487, -.03), (.77, -.04), (1.27, 0)], [(0, 0), (.18, .03), (.487, -.115), (.77, -.10), (1.17, -.01), (1.37, 0)]), yaw=[(0, 0), (.20, .18), (.467, -.12), (.73, -.38), (.97, -.32), (1.32, 0)], w=[(0, 0), (.02, .05), (.15, 1), (.87, 1), (1.32, 0)], wl=[(0, 0), (.2, .4), (.87, .4), (1.27, 0)])
    h = math.radians(20) * np.exp(-((t - .607) / .20) ** 2); i = ix['B_L_Foot']; R[:, i] = rx(h) @ R[:, i]      # weight goes over: the rear heel comes up
    R = swing(R, fwd=.66 * np.exp(-((t - .155) / .125) ** 2) + .16 * np.exp(-((t - .467) / .12) ** 2), out=0)      # the wound-up arm stays off the chest and the beard; the cut goes a little higher
    w = ss(0, .17, t) * (1 - ss(.97, 1.37, t)); b = gaussian_filter1d(bl(CARRY, BLADE['donor'], w), .8, axis=0, mode='nearest'); CURL[0] = .10 - .06 * np.exp(-((t - .487) / .2) ** 2); R = palm(wield(R, b, lo=-.44 - .18 * np.exp(-((t - .487) / .09) ** 2)), bl(PALM, np.broadcast_to(U(-.15, -.45, -1), b.shape), w)); R, root = ease(R, seat(R, root), e); put('Attack', R, root)
if wanted('Hit'):
    R, root, t, e = once('Hit', 'hit', dur=.9, dz=[(0, DROP), (.2, .06), (.9, DROP)], share=.45, dxy=(0, [(0, 0), (.2, .05), (.45, .06), (.9, 0)])); CURL[0] = .10; R = palm(wield(R, onchest(R, CARRY, .6)), onchest(R, PALM, .6)); R, root = ease(R, seat(R, root), np.maximum(e, .45)); put('Hit', R, root)
if wanted('Fidget'):
    R, root, t, e = once('Fidget', 'fidget', dur=3.0, share=.35, ein=.25, eout=.35); CURL[0] = .10 + .05 * np.sin(2 * math.pi * t / 1.5) * ss(0, .3, t) * ss(3, 2.7, t); R = palm(wield(R, onchest(R, CARRY, .7)), onchest(R, PALM, .7)); R, root = ease(R, seat(R, root), e); put('Fidget', R, root)
if wanted('Death'):
    R, root, t, e = once('Death', 'death', out=False, dz=[(0, DROP), (.5, 0), (2, 0)], lean=[(0, 0), (.35, -LEAN), (2.1, -LEAN)], up=[(0, 0), (.4, -UP * .7), (2.1, -UP * .7)], w=[(0, 0), (.4, 1), (2.1, 1)]); CURL[0] = .10 + .20 * ss(.8, 1.4, t); R = palm(R, onchest(R, PALM), .1); R, root = ease(R, root, e); R = wield_roll(R, ss(.05, 1.0, t), -102)
    R = chin(R); sf = lambda: skin(R, fk(R, root), BODY & ~np.char.startswith(PT, 'Lock'))[..., 2].min(1); z = sf(); root[:, 2] -= gaussian_filter1d(np.where(z < .004, z - .004, 0), 1); root[:, 2] -= .6 * gaussian_filter1d(np.maximum(sf(), 0), 1.5); root[:, 2] -= gaussian_filter1d(sf(), 1.0) * ss(1.0, 1.4, t); root[:, 2] += np.maximum(0, .002 - sf()); R = settle(R, root, t); R = fill(R); f0 = 55
    D, d0 = corpse.rest(g, fk, R[f0], root[f0], math.radians(-45)); d0 = d0 + [0, 0, .0035]; R, root = blend(R, root, D, d0, ss(37.5, 49.5, np.arange(len(R)))); R = fill(R); sw = ix['Sword']; still = ~np.char.startswith(PT, 'Lock') & (PT != 'Beard') & BODY; BLD = corpse.cutlass(); p = fk(R, root); z = np.minimum(skin(R, p, still)[..., 2].min(1), np.einsum('nj,vj->nv', R[:, sw][:, 2], BLD).min(1) + p[:, sw, 2]); up = np.maximum(0, .0015 - z); up = np.maximum(gaussian_filter1d(maximum_filter1d(up, 3), 1.0), up); up[-10:] = 0; root[:, 2] += up; print('death lifted mm', (up * 1000).round().astype(int).tolist()); put('Death', R, root)
if 'Death|R' in CL: n = 31; CL['Dead|R'] = np.repeat(CL['Death|R'][-1:], n, 0); CL['Dead|p'] = np.repeat(CL['Death|p'][-1:], n, 0)
for c in (x for x in ('Walking', 'Running', 'Sprint') if x in INFO):
    s = skin(CL[c + '|R'], CL[c + '|p'], SOLE); o = []
    for sd in (1, -1):
        i = np.nonzero(V[SOLE][:, 0] * sd > 0)[0]; z = s[:, i, 2]; lo = z.min(1); lim = .012 if c == 'Walking' else .035; k = (lo[:-1] < lim) & (lo[1:] < lim); vy = np.array([s[f + 1, i[z[f].argmin()], 1] - s[f, i[z[f].argmin()], 1] for f in range(len(s) - 1)]) * 30; o.append((round(float(k.mean()), 2), round(float(np.median(vy[k])), 3) if k.any() else None))
    INFO[c]['contact share, speed m/s'] = o; INFO[c]['stride m'] = round(float(np.mean([x[1] for x in o if x[1]])) * (len(s) - 1) / 30, 3)
np.savez_compressed(P / 'work/clips.npz', **CL); [print(k, v) for k, v in INFO.items()]; print('feet', {k: v for k, v in FEET.log.items() if 'mm' in str(k[-1])})
