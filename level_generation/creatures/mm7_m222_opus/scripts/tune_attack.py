# Not used any more: keys of the rejected first attack (2026-12-25). The attack is attack.py with attack_keys.json.
"""Moves the attack's path keys a little (hand 6 cm, blade and edge about 20 degrees, times 30 ms) so that wrist, elbow and reach stay human, sword and arm keep clear of body, helmet and hair, and the cut
comes down fast in front of her. python tune_attack.py <seed> <seconds> -> work/tmp/att_<seed>.json (the best one becomes attack_keys.json by hand)"""
import json, sys, time
from scipy.spatial import cKDTree
import sword
from solve import *
import film
V, F, W = r_['V'], r_['F'], r_['W']; own = np.array(N)[W.argmax(1)]; PT = np.array([str(x) for x in r_['parts']])[r_['part']]; arm_ = np.array([any(q in o for q in ('Arm', 'Forearm', 'Hand', 'Finger')) for o in own]); FB = F[~arm_[F].any(1)]; BLOW = .77
sv = sword.mesh(False)[0]; sv = sv[(np.abs(sv[:, 1]) < .004) | (sv[:, 2] < .07)][::3]
seed, secs = int(sys.argv[1]), float(sys.argv[2]); rng = np.random.default_rng(seed); K = len(ATT['t']); z0 = np.r_[np.ravel(ATT['G']), np.ravel([nrm(x) for x in ATT['D']]), np.ravel([nrm(x) for x in ATT['E']]), ATT['t']]; sc = np.r_[np.full(3 * K, .07), np.full(6 * K, .30), np.full(K, .03)]
def un(x): z = z0 + x * sc; a = lambda i: z[3 * K * i:3 * K * (i + 1)].reshape(-1, 3).tolist(); return {**ATT, 'G': a(0), 'D': a(1), 'E': a(2), 't': (np.maximum.accumulate(np.clip(z[9 * K:], .10, 1.32)) + np.arange(K) * 1e-4).tolist()}
def swept():
    """The room her head with helmet and comb needs when it turns up to the look limits: farthest distance from the head's middle in every direction, in the head's own rest axes."""
    m = np.isin(PT, ['helmet', 'comb', 'head']) & (own == 'B_Head'); hd, nk = I('Head'), I('Neck'); c0 = V[m].mean(0); Q = []
    for y in np.radians([-45, -30, -15, 0, 15, 30, 45]):
        for p in np.radians([-25, 0, 25]): q = rv(np.array([0, 0, y])) @ rv(np.array([p, 0, 0])); hf = rv(Ro.from_matrix(q).as_rotvec() / 2); Q.append((V[m] - H[hd]) @ q.T + H[nk] + hf @ (H[hd] - H[nk]) - c0)
    Q = np.vstack(Q); r = np.linalg.norm(Q, axis=1); u = Q / r[:, None]; g = nrm(rng.normal(size=(1500, 3))); T = cKDTree(u); return c0 - H[hd], cKDTree(g), np.array([r[T.query_ball_point(x, .16)].max() if len(T.query_ball_point(x, .16)) else 0 for x in g])
HC, HD, HR = swept(); TREE = {}
def body(f, R, X):
    if f not in TREE:
        v = np.einsum('vj,jab,vjb->va', W, R[f], V[:, None] - H[None], optimize=True) + W @ X[f]; a = v[FB]; n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); n = nrm(n); P_ = np.concatenate([a.mean(1), a[:, 0] * .6 + a[:, 1:].sum(1) * .2, a[:, 1] * .6 + a[:, 0] * .2 + a[:, 2] * .2, a[:, 2] * .6 + a[:, :2].sum(1) * .2]); TREE[f] = cKDTree(P_), np.tile(n, (4, 1)), P_
    return TREE[f]
def score(x, show=False):
    a, t, G, D, R, X = attack(un(x), True); d = np.degrees; blow = (t > .60) & (t < .92); lim = np.where(blow, 33, 21); o = 0
    e = np.array([np.maximum(np.abs(d(a['dev'])) - lim, 0), .6 * np.maximum(np.abs(d(a['flex'])) - 45, 0), .4 * np.maximum(np.abs(d(a['tw'])) - 78, 0), .3 * np.maximum(np.abs(d(a['tu'])) - 75, 0), 400 * np.maximum(a['short'], 0), .4 * np.maximum(d(a['bend']) - 122, 0)]); o += (e ** 2).mean() * 6 + (e.max(1) ** 2).sum() * .5
    acc = np.diff(np.stack([d(a[k]) for k in ('dev', 'flex', 'tw', 'tu')]), axis=1); o += (np.maximum(np.abs(acc) - 20, 0) ** 2).sum() * .1; B = a['Rh'] @ SWORD; low = 0
    for f in range(len(t)):
        tr, nn, PP = body(f, R, X); s = G[f] + sv @ B[f].T; low += np.maximum(.03 - s[:, 2].min(), 0) * 1e3; e_, wr = a['E'][f], a['W'][f]; pt = np.vstack([s, [e_ + (wr - e_) * u for u in (.0, .2, .4, .6, .8, 1.)], G[f][None]]); rad = np.r_[np.full(len(s), .010), .052, .058, .056, .050, .046, .044, .050]
        dd, i = tr.query(pt); sg = ((pt - PP[i]) * nn[i]).sum(1); dd = np.where((sg < 0) & (dd < .10), -dd, dd); ql = (pt - X[f, I('Head')]) @ R[f, I('Head')] - HC; rl = np.linalg.norm(ql, axis=1); hh = np.maximum(HR[HD.query(ql / rl[:, None])[1]] + rad - .012 - rl, 0) * 1000; o += (hh ** 2).sum() * .012; h = np.maximum(rad - dd, 0) * 1000; o += (h ** 2).sum() * .02
    v = np.degrees(np.arccos(np.clip((np.einsum('nab,nab->n', a['Rh'][1:], a['Rh'][:-1]) - 1) / 2, -1, 1))); o += (np.maximum(v - 26, 0) ** 2).sum() * .2; o += (np.maximum(np.abs(np.diff(v)) - 12, 0) ** 2).sum() * .1
    for n_ in ('R_Forearm', 'R_UpperArm'): q = R[:, I(n_)]; v = np.degrees(np.arccos(np.clip((np.einsum('nab,nab->n', q[1:], q[:-1]) - 1) / 2, -1, 1))); o += (np.maximum(np.abs(np.diff(v)) - 11, 0) ** 2).sum() * .4 + (np.maximum(v - 27, 0) ** 2).sum() * .3
    es = np.degrees(np.arccos(np.clip((B[:, :, 0] * np.r_[np.diff(G + B @ sword.tip(), axis=0), [[0, 0, -1]]]).sum(1) / np.maximum(np.linalg.norm(np.r_[np.diff(G + B @ sword.tip(), axis=0), [[0, 0, -1]]], axis=1), 1e-6), -1, 1))); cut = (t > .62) & (t < .88); o += (np.maximum(es[cut] - 22, 0) ** 2).sum() * .3      # the edge leads
    tp = G + B @ sword.tip(); sp = np.linalg.norm(np.diff(tp, axis=0), axis=1) / (t[1] - t[0]); sl = np.where((t[1:] > .55) & (t[1:] < .92), 22., 9.0); o += (np.maximum(sp - sl, 0) ** 2).sum() * 2; b = int(np.argmin(np.abs(t - BLOW))); fr = X[b, I('Spine2')]
    o += 6 * max(13. - sp[b - 1], 0) ** 2 + 4e4 * max(abs(tp[b, 0]) - .05, 0) ** 2 + 4e3 * max(tp[b, 1] - fr[1] + .80, 0) ** 2 + 2e4 * max(abs(tp[b, 2] - 1.45) - .10, 0) ** 2      # at the blow: tip on the middle line, well in front, at face to chest height
    x2 = tp[(t > .58) & (t < .95), 0]; o += (np.maximum(np.abs(x2) - .12, 0) ** 2).sum() * 4e3; o += low * .3 + 3. * (np.maximum(np.abs(x) - .6, 0) ** 2).sum() + .6 * (x ** 2).sum(); return (o, e.max(1).round(0).tolist(), dict(blow=tp[b].round(2).tolist(), speed=round(float(sp[b - 1]), 1), top=round(float(sp.max()), 1))) if show else o
T0 = time.time(); x = np.zeros(len(z0)); f = score(x); s = .30; n = 0; print(seed, 'start', round(f, 1), flush=True)
while time.time() - T0 < secs:
    dx = rng.normal(size=len(x)) * s * (rng.random(len(x)) < rng.choice([.04, .12, .4])); y = np.clip(x + dx, -1.8, 1.8); g = score(y); n += 1
    if g < f: x, f = y, g; s = min(s * 1.15, .8)
    else: s = max(s * .985, .04)
o, m, q = score(x, True); print(seed, 'tries', n, 'score', round(o, 1), 'over the limits (sideways, bent, forearm, shoulder, reach, elbow)', m, q); json.dump({k: v for k, v in un(x).items()}, open(P / f'work/tmp/att_{seed}.json', 'w'))
