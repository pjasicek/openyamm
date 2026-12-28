"""The head turn over its whole range (lead H, 28 December): yaw in steps of 5 degrees, pitch at both limits, half way and 0, in every clip the look plays with (all but Death), at every second frame (Attack and Hit: every frame), turned as the engine does
(ActorModelAim.h: half the combined turn at the neck, half at the head). What head, ears and hair touch: sword, arms with armlets and hands, trunk and shoulders, mantle. mm deep beyond the clip without the look, and the least distance to the sword.
look_sweep.py [clips] (LIM=yaw,pitch up,pitch down; CL=file)"""
import sys, os, multiprocessing as mp
from anim import *
import gearlib as SW
from geo import tri
d = dict(np.load(P / os.environ.get('CL', 'work/frozen/clips.npz'))); LY, LP, LD = (int(x) for x in os.environ.get('LIM', '25,10,4').split(',')); names = sys.argv[1:] or ['Standing', 'Walk2', 'Jog', 'Sprint', 'Attack', 'Hit', 'Fidget']
nk, hd, js = ix['B_Neck'], ix['B_Head'], ix['Sword']; HS, NS = kin('B_Head'), kin('B_Neck'); fc = lambda *b: F[np.isin(BASE[F[:, 0]], b)]; NW = r.W[:, NS].sum(1)
HEAD = fc('Head'); SK = fc('Skin'); ARMF = {s: np.vstack([SK[ARM[s][SK].min(1) > .6]] + [fc('Armlet')[(r.V[fc('Armlet')][:, :, 0].mean(1) * (1 if s == 'L' else -1)) > 0]]) for s in 'LR'}; TR_ = SK[(NW[SK].max(1) < .15) & (np.maximum(ARM['L'], ARM['R'])[SK].max(1) < .6) & (r.V[SK].min(1)[:, 2] > 1.1) & (np.abs(r.V[SK][:, :, 0]).min(1) > .1)]      # the shoulders; the neck stump always touches the head
HV_ = np.unique(np.r_[np.unique(HEAD), np.flatnonzero(BASE == 'Teeth')]); HA = np.flatnonzero(BASE == 'Hair'); MANF, MV = fc('Mantle'), np.flatnonzero(BASE == 'Mantle')
SV, SF, SP, o = [], [], [], 0
for k_, (x, f, _) in SW.LO.p.items(): f = tri(f); SV.append(x); SF.append(f + o); o += len(x); SP += [x, x[f].mean(1), x[f][:, [0, 1]].mean(1), x[f][:, [1, 2]].mean(1)]
SV, SF, SP = np.vstack(SV), np.vstack(SF), np.vstack(SP)
def dep(T, q, lim=.06): dd, i, n_, _, nn = T.near(q, lim); so = ((q - n_) * nn).sum(1); return np.where((i < 0) | (so > 0) | (-so < .6 * dd), 0, dd)
def look(R, p, yaw, pit, up):
    a, b = np.radians(yaw), np.radians(pit); q = Ro.from_matrix(rz([a])[0] @ rx([-b])[0]).as_rotvec() / 2; q = Ro.from_rotvec(q).as_matrix(); R2, p2 = R.copy(), p.copy()      # forward is -y: pitch up turns about -x
    for j in NS: R2[j] = q @ R[j]; p2[j] = p[nk] + q @ (p[j] - p[nk])
    c = p2[hd].copy()
    for j in HS: R2[j] = q @ R2[j]; p2[j] = c + q @ (p2[j] - c)
    return R2, p2
G = [(y, t) for y in range(-LY, LY + 1, 5) for t in (0, LP / 2, LP, -LD / 2, -LD)]; G.sort(key=lambda g: g != (0, 0))
def pose(c, f):
    i = int(f); R, p = d[c + '|R'], d[c + '|p']
    if f == i: return R[i], p[i]
    return (R[i] @ Ro.from_rotvec(Ro.from_matrix(R[i].transpose(0, 2, 1) @ R[i + 1]).as_rotvec() / 2).as_matrix()), (p[i] + p[i + 1]) / 2
FINE = np.array([(a, b, 2 - a - b) for a in range(3) for b in range(3 - a)]) / 2
def one(a):
    c, f = a; R, p = pose(c, f); S, sv = SP @ R[js].T + p[js], SV @ R[js].T + p[js]; TS = Tree(sv, SF); out = []; b0 = {}
    for y, t in G:
        R2, p2 = look(R, p, y, t, 1); X = r.skin(R2[None], p2[None])[0]; TH = Tree(X, HEAD); q = X[HV_]; h = X[HA]; w = {'sword': max(dep(TH, S).max(), dep(TS, q).max(), dep(TS, h).max())}
        for s in 'LR': TA = Tree(X, ARMF[s]); am_ = X[ARMF[s]]; w['gap to arm ' + s] = min(TA.near(X[HEAD].mean(1), 1.)[0].min(), TA.near(h, 1.)[0].min(), TH.near(np.einsum('sk,fkc->fsc', FINE, am_).reshape(-1, 3), 1.)[0].min())      # open shells have no inside: the least distance tells
        tm_ = X[TR_]; w['gap to shoulders'] = min(Tree(X, TR_).near(q, 1.)[0].min(), TH.near(np.vstack([tm_.reshape(-1, 3), tm_.mean(1)]), 1.)[0].min()); w['mantle'] = max(dep(TH, X[MV]).max(), 0); w['mantle, hair'] = dep(Tree(X, MANF), h, .02).max()
        near = TH.near(S, 1.)[0].min(); b0 = b0 or dict(w); out.append((c, f, y, t, near, {k: (v if 'gap' in k else v - b0[k]) * 1e3 for k, v in w.items()}, {k: v * 1e3 for k, v in b0.items()}))
    return out
if __name__ == '__main__':
    with mp.get_context('fork').Pool(8) as pool: res = pool.map(one, [(c, f) for c in names for f in (np.arange(0, len(d[c + '|R']) - .9, .5).tolist() if c in ('Attack', 'Hit') else range(0, len(d[c + '|R']), {'Standing': 15, 'Fidget': 4}.get(c, 2)))], 1)
    for c in names:
        q = [x for y in res for x in y if x[0] == c]; n = min(q, key=lambda x: x[4]); n0 = min((x for x in q if x[2] == 0 and x[3] == 0), key=lambda x: x[4]); print(f'== {c}: sword at least {n[4] * 1e3:.0f} mm from the head (yaw {n[2]} pitch {n[3]} frame {n[1]}); without the look {n0[4] * 1e3:.0f}')
        for k in q[0][5]:
            if 'gap' in k: m = min(q, key=lambda x: x[5][k]); print(f'     {k:13s} at least {m[5][k]:.0f} mm (yaw {m[2]} pitch {m[3]} frame {m[1]}); without the look {min(x[6][k] for x in q):.0f}; by |yaw|', {a: round(float(min(x[5][k] for x in q if abs(x[2]) == a))) for a in range(0, LY + 1, 5)}); continue
            m = max(q, key=lambda x: x[5][k]); b = max(x[6][k] for x in q)
            if m[5][k] > .5 or b > .5: print(f'     {k:13s} without {b:.1f} mm; deeper by {m[5][k]:.1f} at yaw {m[2]} pitch {m[3]} frame {m[1]}; by |yaw|', {a: round(float(max(x[5][k] for x in q if abs(x[2]) == a)), 1) for a in range(0, LY + 1, 5)})
