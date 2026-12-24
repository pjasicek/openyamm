"""Moves the attack's path keys a little (hand 6 cm, direction about 20 degrees, right hand on the shaft 8 cm) so that wrists, elbows and reach stay human. python tune_attack.py <seed> <sign> -> work/tmp/att_<seed>_<sign>.json"""
import json, sys
import numpy as np
from solve import *
import fast
BODY = {}; SH = np.linspace(-.60, .98, 36); TOR = r_['BF'][r_['BV'][r_['BF']][:, :, 2].min(1) > .12]
seed, sg = int(sys.argv[1]), int(sys.argv[2]); rng = np.random.default_rng(seed); K = len(ATT['t']); z0 = np.r_[np.ravel(ATT['G']), np.ravel(ATT['D']), ATT['s'], ATT.get('bulge', [-.10, -.12, .03, -.06, -.12, 0.]), ATT['t']]; sc = np.r_[np.full(3 * K, .06), np.full(3 * K, .30), np.full(K, .07), np.full(6, .06), np.full(K, .03)]
def un(x): z = z0 + x * sc; return {**ATT, 'sign': sg, 'G': z[:3 * K].reshape(-1, 3).tolist(), 'D': z[3 * K:6 * K].reshape(-1, 3).tolist(), 's': np.clip(z[6 * K:7 * K], .24, .55).tolist(), 'bulge': z[7 * K:7 * K + 6].tolist(), 't': np.maximum.accumulate(np.clip(z[7 * K + 6:], .14, 1.24) + np.arange(K) * 1e-4).tolist()}
def score(x, show=False):
    al, ar, w, t, G, D, R, X = attack(un(x), True); d = np.degrees; o = 0; blow = (t > .74) & (t < 1.0); m = []
    for a, v in ((al, np.ones(len(t))), (ar, np.where(w > .5, 1., .6))):
        lim = np.where(blow, 34, 21); e = [np.maximum(np.abs(d(a['dev'])) - lim, 0), .6 * np.maximum(np.abs(d(a['flex'])) - 45, 0), .4 * np.maximum(np.abs(d(a['tw'])) - 80, 0), .3 * np.maximum(np.abs(d(a['tu'])) - 75, 0), 400 * np.maximum(a['short'], 0), .4 * np.maximum(d(a['bend']) - 125, 0)]; e = np.array(e) * v; o += (e ** 2).mean() * 6 + (e.max(1) ** 2).sum() * .5
        acc = np.diff(np.stack([d(a[k]) for k in ('dev', 'flex', 'tw', 'tu')]), axis=1); o += (np.maximum(np.abs(acc) - 22, 0) ** 2).sum() * .1; m.append(e.max(1).round(0).tolist())
    for f in range(len(t)):                                # spear, hands and forearms against the real body
        if f not in BODY: BODY[f] = np.einsum('vj,jab,vjb->va', r_['BW'], R[f], r_['BV'][:, None] - H[None], optimize=True) + r_['BW'] @ X[f]
        pt = [G[f] + D[f] * z for z in SH]; rad = [.034 if z > .60 else .024 for z in SH]
        for a, on in ((al, 1), (ar, 1)): e, wr_ = a['E'][f], a['W'][f]; pt += [e + (wr_ - e) * u for u in (.0, .18, .35, .6, .85, 1.)] + [wr_ + (wr_ - e) / .26 * q for q in (.04, .08, .12)]; rad += [.046, .050, .050, .046, .040, .038, .045, .048, .042]
        dd = fast.inside(np.array(pt), BODY[f], TOR, r_['BF'], .06)[0]; h = np.maximum(np.array(rad) - dd, 0) * 1000; o += (h ** 2).sum() * .10
    for a in (al, ar): v = np.degrees(np.arccos(np.clip((np.einsum('nab,nab->n', a['Rh'][1:], a['Rh'][:-1]) - 1) / 2, -1, 1))); o += (np.maximum(v - 28, 0) ** 2).sum() * .2; eb = np.linalg.norm(np.diff(a['E'] - X[:, IX['B_Spine2']], axis=0), axis=1); o += (np.maximum(eb - .055, 0) ** 2).sum() * 2e4
    for n_ in ('R_Forearm', 'L_Forearm', 'R_UpperArm', 'L_UpperArm'):      # no jerk of the arm bones
        q = R[:, I(n_)]; v = np.degrees(np.arccos(np.clip((np.einsum('nab,nab->n', q[1:], q[:-1]) - 1) / 2, -1, 1))); o += (np.maximum(np.abs(np.diff(v)) - 15, 0) ** 2).sum() * .4
    tp = G + D * 1.005; sp = np.linalg.norm(np.diff(tp, axis=0), axis=1) / (t[1] - t[0]); thr = (t[1:] > .62) & (t[1:] < .84); sl = np.where(thr, 13., np.where(t[1:] < .62, 6.0, 6.5)); o += (np.maximum(sp - sl, 0) ** 2).sum() * 4; o += 12 * max(9.0 - sp[thr].max(), 0) ** 2
    i0, i1 = int(np.argmin(np.where((t > .36) & (t < .70), tp[:, 1] * -1, 9))), int(tp[:, 1].argmin()); i0 = min(max(i0, int(np.searchsorted(t, .50))), i1 - 4); L = tp[i1] - tp[i0]; q = tp[i0:i1 + 1] - tp[i0]; off = np.linalg.norm(q - (q @ L / (L @ L))[:, None] * L, axis=1); o += (np.maximum(off - .05, 0) * 100).sum() * .6      # one straight thrust
    k = np.diff(tp[:, 1])[i0:i1]; o += (np.maximum(k, 0) * 1000).sum() * .2; o += (np.maximum(.03 - tp[:, 2], 0) * 1000).sum() * .1
    b = (G + D * 1.005)[:, 1]; i = int(b.argmin()); o += (max(abs(t[i] - .84) - .04, 0) * 100) ** 2 + (max(b.min() + 1.45, 0) * 60) ** 2      # the blade is furthest in front of him at the blow
    o += 3.0 * (np.maximum(np.abs(x) - .5, 0) ** 2).sum() + .8 * (x ** 2).sum(); return (o, m) if show else o
import time; T0 = time.time(); x = np.zeros(len(z0)); f = score(x); s = .30; n = 0; print(seed, 'start', round(f, 1), flush=True)
while time.time() - T0 < float(sys.argv[3]):
    dx = rng.normal(size=len(x)) * s * (rng.random(len(x)) < rng.choice([.06, .15, .4])); y = np.clip(x + dx, -1.6, 1.6); g = score(y); n += 1
    if g < f: x, f = y, g; s = min(s * 1.15, .8)
    else: s = max(s * .985, .04)
o, m = score(x, True); print(seed, sg, 'tries', n, 'score', round(o, 1), 'over the limits (sideways, bent, forearm, shoulder, reach, elbow): left', m[0], 'right', m[1]); json.dump({k: v for k, v in un(x).items()}, open(P / f'work/tmp/att_{seed}_{sg}.json', 'w'))
