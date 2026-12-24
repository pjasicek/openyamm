"""Step 2d: the cloak over every clip: the solver runs on the moving body (cones, collar ring and loose stitches go with the joints). Loops run several cycles after a run-in from the stand and are closed
by a cross-fade with the cycle before; one-shots start from the settled stand and ease back to it; the dead man's cloak settles. Forward speed is a headwind. Writes work/sim/<clip>.npy: particles at the
clip's own frames. cloak_sim.py [clip ...]. Run with claude_shared/gltf_venv."""
import json, os, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as Ro, Slerp
sys.path.insert(0, str(Path(__file__).parent)); from clothlib import *
g = np.load(P / 'work/rig0.npz'); c = np.load(P / 'work/body_clips.npz'); NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}; Bp, BR = g['pos'], g['R']; D = np.load(P / 'work/drape.npz'); (P / 'work/sim').mkdir(exist_ok=True); FPS = 60
LOOP = {k: float(c[k + '|v']) if k + '|v' in c else 0. for k in ('Standing', 'Walk2', 'Jog', 'Running')}; WIND = {'Walk2': 2.3, 'Jog': 1.25, 'Running': 1.0}; CYC = {'Standing': 2, 'Walk2': 6, 'Jog': 8, 'Running': 9}
CN = cones(); B_ = build(); E0 = edges(B_); n = len(D['x']); ap, at, aj = anchors(B_); E_ = with_anchors(E0, n, ap); jp = np.nonzero(B_['j'] <= 1)[0]; rest = D['x'].astype(float); w = np.r_[np.ones(n), np.zeros(len(ap))]; w[jp] = 0; pins = np.r_[jp, n + np.arange(len(ap))]; J_ = lambda s: ix['Bip01 ' + s]
# heavier, calmer cloth where a corner whipped up beside the head or curled into a tip: gravity, damping, top speed, and how little it bends
PHY = {'Attack': (dict(g=-20., damp=2.4, vmax=7., aero=(.5, .06)), 3e-7, 4e-7), 'Attack2': (dict(g=-23., damp=2.6, vmax=6., aero=(.5, .06)), 3e-7, 4e-7), 'AttackRanged': (dict(g=-17., damp=2.2, vmax=8., aero=(.6, .06)), 3e-7, 3e-7), 'Walk2': ({}, 3e-7, 3e-7), 'Jog': (dict(damp=1.8), 3e-7, 4e-7), 'Death': (dict(damp=1.8, mu=.30), 6e-7, 0.)}
if os.environ.get('DEATH'): q_ = json.loads(os.environ['DEATH']); PHY['Death'] = (q_.get('phy', PHY['Death'][0]), q_.get('bend', 6e-7), q_.get('flat', 0.))      # trials of the falling cloak, with OUT=<name>
mask = np.zeros(n + len(ap), 'u4'); mask[n:] = 2 ** 32 - 1; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def at60(k):
    """Joint matrices of a clip at the solver's rate, as turns and moves from the rest pose."""
    R, p, T = c[k + '|R'], c[k + '|p'], float(c[k + '|s']); m = len(R); t = np.linspace(0, T, m); q = np.linspace(0, T, max(2, round(T * FPS) + 1)); use = sorted({J_(x[0]) for x in CN} | {J_(x[3]) for x in CN} | {J_(x) for x in aj} | {J_('Spine3')}); A = np.repeat(np.eye(3)[None, None], len(q), 0).repeat(len(NM), 1); o = np.zeros((len(q), len(NM), 3))
    for j in use: A[:, j] = Slerp(t, Ro.from_matrix(R[:, j]))(q).as_matrix() @ BR[j].T; o[:, j] = np.stack([np.interp(q, t, p[:, j, a]) for a in range(3)], 1) - np.einsum('nab,b->na', A[:, j], Bp[j])
    return A, o, q, T
BLADE = [(ix[j], np.array([-.05, 0, 0]), np.array([.255, 0, 0])) for j in ('Ybasesword', 'Ybasedagger')]
def drive(A, o, k):
    mv = lambda j, x: np.einsum('nab,b->na', A[:, j], x) + o[:, j]; cf = np.stack([np.c_[mv(J_(a), pa), np.full(len(A), ra), mv(J_(b), pb), np.full(len(A), rb)] for a, pa, ra, b, pb, rb, _ in CN], 1); cf = np.concatenate([cf, np.stack([blade(A, o, k, *x) for x in BLADE], 1)], 1) if k not in LOOP and k != 'Death' else cf; s = J_('Spine3'); tg = np.concatenate([np.einsum('nab,vb->nva', A[:, s], rest[jp]) + o[:, s][:, None], np.stack([mv(J_(j), q) for q, j in zip(at, aj)], 1)], 1); return cf, tg
def blade(A, o, k, j, p0, p1):
    """The daggers push the cloth aside while they are out; put away they shrink into the fist."""
    R, p, S, T = c[k + '|R'][:, j], c[k + '|p'][:, j], c[k + '|S'][:, j], float(c[k + '|s']); t = np.linspace(0, T, len(R)); q = np.linspace(0, T, len(A)); M = Slerp(t, Ro.from_matrix(R))(q).as_matrix(); x = np.stack([np.interp(q, t, p[:, a]) for a in range(3)], 1); on = np.interp(q, t, np.convolve(np.r_[S[:1], S, S[-1:]], [.25, .5, .25], 'valid') > .3); return np.c_[x + (M @ p0) * on[:, None], .002 + .010 * on, x + (M @ p1) * on[:, None], .002 + .004 * on]
def between(A0, o0, A1, o1, m):
    """m frames from one pose to the next, eased."""
    A = np.zeros((m, *A0.shape)); o = np.zeros((m, *o0.shape)); u = ss(0, 1, np.arange(m) / m)
    for j in range(len(NM)): a = Ro.from_matrix(A0[j]); A[:, j] = (a * Ro.from_rotvec(np.outer(u, (a.inv() * Ro.from_matrix(A1[j])).as_rotvec()))).as_matrix(); c0, c1 = A0[j] @ Bp[j] + o0[j], A1[j] @ Bp[j] + o1[j]; o[:, j] = c0 + np.outer(u, c1 - c0) - np.einsum('nab,b->na', A[:, j], Bp[j])
    return A, o
I3, O3 = np.repeat(np.eye(3)[None], len(NM), 0), np.zeros((len(NM), 3))
def trail():
    """The long back catches the wind, the front edges hang beside the front leg: the rear corner trails behind him."""
    u, v = D['u'], D['v']; back = ss(.27, .44, np.minimum(u, 1 - u)); return np.r_[-.35 + .80 * back + 2.4 * back * ss(.65, 1.30, v), np.zeros(len(ap))]
def bell(m):
    """The sprite's walking cloak: a calm bell. The low rear corner stands far behind him, each front edge stays beside the leg on its side. Metres along the way (+y is behind), for m + 1 frames."""
    u, v = D['u'], D['v']; s = np.minimum(u, 1 - u); rear = ss(.25, .46, s) * ss(.72, 1.42, v) ** 1.25; front = (1 - ss(.19, .33, s)) * ss(.42, 1.25, v); A, o, q, T = at60('Walk2'); out = np.zeros((m + 1, len(u))); t = np.arange(m + 1) / m
    for side, sel in (('L', u < .5), ('R', u >= .5)): j = ix[f'Bip01 {side} Foot']; y = -np.einsum('nab,b->na', A[:, j], Bp[j])[:, 1] - o[:, j][:, 1]; y = gaussian_filter1d(y[:-1], 4, mode='wrap'); y = np.r_[y, y[:1]]; out += -(.045 + .30 * np.maximum(y, -.10) + .02)[:, None] * front * sel
    return out + rear * (.165 + .012 * np.sin(4 * np.pi * t))[:, None]
OUT = os.environ.get('OUT', '')
def run(k):
    A, o, q, T = at60(k); m = len(q) - 1; x0 = np.r_[rest, at]; kw = dict(damp=1.2, mask=mask, tag='sim_' + k + OUT, sub=26, aero=(.9, .08), vmax=11.); kw.update(dict(feel=trail(), damp=2.4) if k == 'Walk2' else {}); kw.update(PHY.get(k, ({},))[0]); E = with_anchors(edges(build(), *PHY[k][1:]), n, ap) if k in PHY else E_
    if k in LOOP:
        a, b = between(I3, O3, A[0], o[0], 30); cy = CYC[k]; A_ = np.concatenate([a] + [A[:-1]] * cy + [A[:1]]); o_ = np.concatenate([b] + [o[:-1]] * cy + [o[:1]]); wd = np.zeros((len(A_), 3)); wd[:, 1] = LOOP[k] * WIND.get(k, 1) * ss(0, 40, np.arange(len(A_))); X = solve(x0, w, E, B_['tri'], pins, drive(A_, o_, k)[1], drive(A_, o_, k)[0], wind=wd, **kw)[:, :n]
        last, prev = X[-m - 1:], X[-2 * m - 1:-m]; print(k, 'cycle to cycle mm', round(1000 * float(np.linalg.norm(last - prev, axis=2).max()), 1), 'mean', round(1000 * float(np.linalg.norm(last - prev, axis=2).mean()), 1), flush=True); u = ss(.35, 1, np.arange(m + 1) / m)[:, None, None]; Y = last * (1 - u) + prev * u; Y[-1] = Y[0]
        if k == 'Walk2': Y = Y.astype(float); Y[..., 1] += bell(m); h_ = .385; x_ = np.abs(Y[..., 0]) - h_; Y[..., 0] = np.where(x_ > 0, np.sign(Y[..., 0]) * (h_ + .07 * np.tanh(x_ / .07)), Y[..., 0])      # no corner stands off sideways
    else:
        tail = 50 if k == 'Death' else 0; A_ = np.concatenate([A] + [A[-1:]] * tail) if tail else A; o_ = np.concatenate([o] + [o[-1:]] * tail) if tail else o; cf, tg = drive(A_, o_, k); X = solve(x0, w, E, B_['tri'], pins, tg, cf, **kw)[:, :n].astype(float); t = np.arange(m + 1) / m * T
        if k == 'Death': u = ss(T - .30, T, t)[:, None, None]; Y = X[:m + 1] * (1 - u) + X[-1] * u
        else: u = ss(T - .26, T, t)[:, None, None]; a_ = ss(.90, 1.25, rest[:, 2])[None, :, None]; to = lambda j: np.einsum('nab,vb->nva', A[:, J_(j)], rest) + o[:, J_(j)][:, None]; Y = X * (1 - u) + (to('Spine3') * a_ + to('Pelvis') * (1 - a_)) * u; print(k, 'at the end off the stand mm', round(1000 * float(np.linalg.norm(X[-1] - rest, axis=1).max())), flush=True)
    f = np.linspace(0, m, len(c[k + '|R'])); i = np.minimum(f.astype(int), m - 1); r = (f - i)[:, None, None]; np.save(P / f'work/sim/{k}{OUT}.npy', (Y[i] * (1 - r) + Y[i + 1] * r).astype('f4'))
todo = sys.argv[1:] or ['Fidget', 'Standing', 'Running', 'Walk2', 'Jog', 'Death', 'Attack', 'AttackRanged', 'Hit', 'Attack2']
with ThreadPoolExecutor(5) as ex: list(ex.map(run, todo))
