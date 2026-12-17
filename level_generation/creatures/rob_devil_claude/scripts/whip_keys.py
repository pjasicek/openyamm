#!/usr/bin/env python3
"""Whip lash keys by a small rope simulation per clip (gltf venv). The lash's particles are the joints Whip01..WhipNN and
the tip socket; the first is pinned to the grip. Each step: Verlet inertia with gravity, a pull toward the coil (the
bind coil hanging from the grip, turned with the pelvis yaw only, so it hangs by gravity) at rate K(t), optionally a
pull toward an extended lash (forward and down to the floor from the grip) at rate X(t), follow-the-leader length
constraints and the floor. Joint rotations follow the particles by the smallest turn from each bone's rest direction.
Loops are simulated three times and the seam residual is spread; one-shots start and end on Standing's first whip
pose. WHIP_CLIPS=Death (audit lane F2, 2026-12-12, after corpse_fix.sh) keys only those clips (Standing is still
simulated for the one-shots' start pose; Dead is Death's last frame); default every clip.
Args: <in glb> <out glb> <config json> [report json]"""
import json, os, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, quaternion_matrix, matrix_quaternion, slerp
from pygltflib import GLTF2

IN, OUT, CFG = sys.argv[1:4]
REPORT = sys.argv[4] if len(sys.argv) > 4 else None
cfg = json.load(open(CFG))
m = Model(Glb(IN)); doc = m.glb.json
names = [n.get('name') for n in doc['nodes']]; ix = {n: i for i, n in enumerate(names)}
NB = cfg.get('bones', 24)
chain = [ix[f'Whip{i + 1:02d}'] for i in range(NB)] + [ix['Socket_WhipTip']]
grip, pelvis = ix['Whip_Grip'], ix['Bip01 Pelvis']
W0 = m.world({})
rest_p = np.array([W0[j][:3, 3] for j in chain])
seg = np.linalg.norm(np.diff(rest_p, axis=0), axis=1)
R_p0 = W0[pelvis][:3, :3]
radius = np.linspace(cfg.get('r0', 0.018), cfg.get('r1', 0.0045), len(chain))
G = np.array([0, -9.81, 0])
FLOOR_GAP = cfg.get('floor_gap', 0.012)
BEND = cfg.get('bend', 0.0)
FOLD = cfg.get('fold', 0.5)            # 0.5: neighbouring segments turn at most 120 degrees
DFTL = cfg.get('dftl', 0.9)
FRICTION = cfg.get('friction', 0.6)    # share of the sliding velocity a floor contact keeps per substep
TWIST_RELAX = cfg.get('twist_relax', 0.15)
INJECT = cfg.get('inject', 0.3)        # share of a coil pull's move kept as velocity (1: a stiff spring that rings)
INJECT_X = cfg.get('inject_x', 0.6)    # the same for the lash extension (its throw)       # the lash rests this far above the floor: keyed rotations dip between keys
SUB = cfg.get('substeps', 8); FPS = 30.0; DENSE = cfg.get('dense', 3)



def yaw_of(R):
    f = R @ (R_p0.T @ np.array([0, 0, 1.0])); a = np.arctan2(f[0], f[2])
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def sched(pts, t):
    if not pts:
        return 0.0
    ts = [p[0] for p in pts]; vs = [p[1] for p in pts]
    return float(np.interp(t, ts, vs))


def clip_frames(name):
    an = doc['animations'][m.clips[name]]
    ch = next(c for c in an['channels'] if c['target']['node'] == pelvis)
    return m.glb.accessor(an['samplers'][ch['sampler']]['input'])[:, 0].astype(float)


CAPS = [(f'Bip01 {S} Thigh', f'Bip01 {S} Calf', 0.095) for S in 'LR'] + \
       [(f'Bip01 {S} Calf', f'Bip01 {S} Foot', 0.075) for S in 'LR'] + [('Bip01 Pelvis', 'Bip01 Spine1', 0.16),
        ('Bip01 Spine1', 'Bip01 Neck', 0.17), ('Xheadpiv', 'Xhead', 0.15)]


def drive(name, ts):
    """grip point, yaw and the leg and hip capsules (the lash is pushed out of them) per frame"""
    E, Y, Wg, Cp = [], [], [], []
    for t in ts:
        W = m.world(m.sample(name, float(t)))
        E.append(W[chain[0]][:3, 3]); Y.append(yaw_of(W[pelvis][:3, :3])); Wg.append(W[grip])
        Cp.append([(W[ix[a]][:3, 3], W[ix[b]][:3, 3], r) for a, b, r in CAPS])
    drive.caps = Cp
    return np.array(E), np.array(Y), np.array(Wg)


def push_out(p, caps, rad):
    for a, b, r in caps:
        ab = b - a; t = np.clip(((p - a) @ ab) / max(ab @ ab, 1e-9), 0, 1)
        c = a + t[:, None] * ab; d = p - c; n = np.linalg.norm(d, axis=1); lim = r + rad
        hit = (n < lim) & (n > 1e-6); hit[0] = False
        p[hit] = c[hit] + d[hit] / n[hit, None] * lim[hit, None]
    return p


def simulate(name, ts, E, Y, spec, cycles, state=None):
    rel = rest_p - rest_p[0]
    K, X = spec.get('K', [[0, cfg.get('K', 40)]]), spec.get('X', [])
    ext = np.array(spec.get('ext_dir', [0.0, -0.5, 1.0])); ext /= np.linalg.norm(ext)
    damp = spec.get('damp', cfg.get('damp', 0.985))
    p = E[0] + rel @ Y[0].T; pp = p.copy()
    if state is not None:
        p, pp = state[0].copy(), state[1].copy()
    dur = ts[-1] - ts[0]; out = []
    sub = max(2, SUB // spec.get('dense', DENSE)); gap_s = spec.get('floor_gap', FLOOR_GAP)
    gap_s = gap_s if isinstance(gap_s, list) else [[0, gap_s]]
    for cyc in range(cycles):
        res = [p.copy()]
        for k in range(1, len(ts)):
            for s in range(1, sub + 1):
                a = s / sub; t = ts[k - 1] + (ts[k] - ts[k - 1]) * a
                e = E[k - 1] * (1 - a) + E[k] * a
                yw = Y[k - 1] if a < 0.5 else Y[k]
                dt = (ts[k] - ts[k - 1]) / sub
                v = (p - pp) * damp ** (dt * 240.0); pp = p.copy()   # damp is per 1/240 s
                p = p + v + G * dt * dt
                kk = sched(K, t); gap = sched(gap_s, t)
                if kk > 0:
                    tgt = e + rel @ yw.T
                    dlt = (tgt - p) * (1 - np.exp(-kk * dt)); p = p + dlt; pp = pp + (1 - INJECT) * dlt
                xx = sched(X, t)
                if xx > 0:
                    d = yw @ ext
                    s_acc = np.concatenate([[0], np.cumsum(seg)])
                    tgt = e + np.outer(s_acc, d)
                    tgt[:, 1] = np.maximum(tgt[:, 1], radius + gap)
                    dlt = (tgt - p) * (1 - np.exp(-xx * dt)); p = p + dlt; pp = pp + (1 - INJECT_X) * dlt
                p[0] = e
                if BEND > 0: p[1:-1] += BEND * (p[:-2] + p[2:] - 2 * p[1:-1])
                Dsum = np.zeros_like(p); Csum = np.zeros_like(p)
                for rnd in range(2):
                    q_ = p.copy()
                    for i in range(1, len(p)):
                        d = p[i] - p[i - 1]; n = np.linalg.norm(d)
                        p[i] = p[i - 1] + d / max(n, 1e-9) * seg[i - 1]
                        if i >= 2 and FOLD > 0:            # no hairpins: keep p[i] at least FOLD x the two segments from p[i-2]
                            dd = p[i] - p[i - 2]; nn = np.linalg.norm(dd); mn = FOLD * (seg[i - 1] + seg[i - 2])
                            if nn < mn:
                                p[i] = p[i - 2] + (dd / max(nn, 1e-9) if nn > 1e-6 else (p[i - 1] - p[i - 2]) / seg[i - 2]) * mn
                                d = p[i] - p[i - 1]; p[i] = p[i - 1] + d / np.linalg.norm(d) * seg[i - 1]
                    Dsum += p - q_
                    q1 = p.copy()
                    p[:, 1] = np.maximum(p[:, 1], radius + gap)
                    p = push_out(p, drive.caps[k], radius)
                    Csum += p - q1
                pp[:-1] += DFTL * Dsum[1:]               # Mueller's dynamic follow-the-leader velocity correction
                pp += Csum                               # collisions (floor, legs, trunk) are inelastic: no bounce
                on = p[:, 1] <= radius + gap + 1e-4    # floor friction
                v_ = p - pp; v_[on, 0] *= FRICTION; v_[on, 2] *= FRICTION; pp = p - v_
            res.append(p.copy())
        out = res
    return np.array(out), (p.copy(), pp.copy())


def to_rotations(name, ts, P, Wg):
    """local rotations of the chain bones (len(ts), NB, 4) from particle positions"""
    Q = np.zeros((len(ts), NB, 4)); prevR = [None] * NB
    for k in range(len(ts)):
        Wp = Wg[k]
        for i in range(NB):
            j = chain[i]; t_rest, q_rest, _ = m.rest[j]
            L = np.eye(4); L[:3, :3] = quaternion_matrix(q_rest)[:3, :3]; L[:3, 3] = t_rest
            Wc = Wp @ L
            child_t = m.rest[chain[i + 1]][0]
            base = Wc[:3, :3] if k == 0 else prevR[i]      # parallel transport: turn from the previous frame's bone
            d0 = base @ child_t; d0 /= np.linalg.norm(d0)
            d1 = P[k][i + 1] - P[k][i]; d1 /= np.linalg.norm(d1)
            ax = np.cross(d0, d1); s = np.linalg.norm(ax); c = d0 @ d1
            if s < 1e-9:
                Rd = np.eye(3)
            else:
                ax /= s; ang = np.arctan2(s, c)
                K_ = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
                Rd = np.eye(3) + np.sin(ang) * K_ + (1 - np.cos(ang)) * K_ @ K_
            Rw = Rd @ base
            if k > 0:                                      # relax the transported twist toward the rest-based frame
                r0 = Wc[:3, :3] @ child_t; r0 /= np.linalg.norm(r0)
                if r0 @ d1 > -0.5:
                    ax = np.cross(r0, d1); s2 = np.linalg.norm(ax)
                    if s2 < 1e-9: Rr = np.eye(3)
                    else:
                        ax /= s2; a2 = np.arctan2(s2, r0 @ d1)
                        K2 = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
                        Rr = np.eye(3) + np.sin(a2) * K2 + (1 - np.cos(a2)) * K2 @ K2
                    Rrel = (Rr @ Wc[:3, :3]) @ Rw.T            # a turn about d1
                    phi = np.arctan2(0.5 * d1 @ np.array([Rrel[2, 1] - Rrel[1, 2], Rrel[0, 2] - Rrel[2, 0],
                                                           Rrel[1, 0] - Rrel[0, 1]]), 0.5 * (np.trace(Rrel) - 1))
                    a3 = TWIST_RELAX * phi
                    K3 = np.array([[0, -d1[2], d1[1]], [d1[2], 0, -d1[0]], [-d1[1], d1[0], 0]])
                    Rw = (np.eye(3) + np.sin(a3) * K3 + (1 - np.cos(a3)) * K3 @ K3) @ Rw
            prevR[i] = Rw
            Rl = Wp[:3, :3].T @ Rw
            q = matrix_quaternion(Rl); Q[k, i] = q / np.linalg.norm(q)
            Wn = np.eye(4); Wn[:3, :3] = Rw; Wn[:3, 3] = Wc[:3, 3]; Wp = Wn
    for i in range(NB):
        for k in range(1, len(ts)):
            if Q[k, i] @ Q[k - 1, i] < 0: Q[k, i] *= -1
    return Q


roles = cfg['roles']
results = {}; rep = {}; times = {}
order = ['Standing'] + [r for r in (a.get('name') for a in doc['animations']) if r not in ('Standing', 'Dead')]
ONLY = set(filter(None, os.environ.get('WHIP_CLIPS', '').split(',')))
if ONLY:
    order = ['Standing'] + [r for r in order[1:] if r in ONLY]
for name in order:
    spec = roles.get(name, {})
    tk = clip_frames(name)                   # the clip's keys; the whip gets DENSE x as many (its fast lash dips between keys)
    dn = spec.get('dense', DENSE)
    ts = np.concatenate([np.linspace(tk[k], tk[k + 1], dn, endpoint=False) for k in range(len(tk) - 1)] + [tk[-1:]])
    E, Y, Wg = drive(name, ts)
    loop = spec.get('loop', name in cfg.get('loops', []))
    if loop:
        P, st = simulate(name, ts, E, Y, spec, 1)
        for _ in range(2):                         # warm up: again from the end state (the loop's seam)
            P, st = simulate(name, ts, E, Y, spec, 1, st)
    else:
        P, st = simulate(name, ts, E, Y, spec, 1)
    Q = to_rotations(name, ts, P, Wg)
    if os.environ.get('WHIP_DUMP'): np.savez(f"{os.environ['WHIP_DUMP']}_{name}.npz", P=P, ts=ts, E=E)
    n = len(ts)
    if loop:
        ramp = np.linspace(0, 1, n)[:, None]
        for i in range(NB):
            Q[:, i] = Q[:, i] - (Q[-1, i] - Q[0, i])[None] * ramp
            Q[:, i] /= np.linalg.norm(Q[:, i], axis=1, keepdims=True)
    elif 'Standing' in results:
        q0 = results['Standing'][0]
        ein, eout = spec.get('ease', [0.1, 0.15])
        for k, t in enumerate(ts - ts[0]):
            w = 0.0
            if ein > 0 and t < ein: w = 1 - t / ein
            if eout > 0 and name not in ('Death',) and t > ts[-1] - ts[0] - eout: w = max(w, (t - (ts[-1] - ts[0] - eout)) / eout)
            if w > 0:
                w = w * w * (3 - 2 * w)
                for i in range(NB): Q[k, i] = slerp(Q[k, i], q0[i], w)
    results[name] = Q
    tipy = P[:, -1, 1]
    reach = np.linalg.norm(P[:, -1] - P[:, 0], axis=1)
    rep[name] = {'frames': n, 'tip_min_y': round(float(tipy.min()), 3), 'tip_reach_max': round(float(reach.max()), 3),
                 'tip_reach_t': round(float(ts[int(reach.argmax())]), 3)}
    times[name] = ts
results['Dead'] = np.repeat(results['Death'][-1:], 2, 0)
# write: the whip's rotation channels get their own dense time accessor per clip
from pygltflib import Accessor, BufferView, AnimationSampler
g = GLTF2().load(IN); blob = bytearray(g.binary_blob())


def add(arr, typ, minmax=False):
    global blob
    arr = np.ascontiguousarray(arr, dtype=np.float32)
    while len(blob) % 4: blob.append(0)
    off = len(blob); blob += arr.tobytes()
    g.bufferViews.append(BufferView(buffer=0, byteOffset=off, byteLength=arr.nbytes))
    acc = Accessor(bufferView=len(g.bufferViews) - 1, componentType=5126, count=len(arr), type=typ)
    if minmax: acc.min = [float(arr.min())]; acc.max = [float(arr.max())]
    g.accessors.append(acc)
    return len(g.accessors) - 1


done = 0
for an in g.animations:
    if an.name not in results or (ONLY and an.name not in ONLY | {'Dead'}):
        continue
    Q = results[an.name]
    if an.name == 'Dead':
        any_ch = next(c for c in an.channels if c.target.node == pelvis)
        ti = an.samplers[any_ch.sampler].input
    else:
        ti = add(times[an.name][:, None], 'SCALAR', True)
    for ch in an.channels:
        if ch.target.path != 'rotation' or ch.target.node not in chain[:NB]:
            continue
        i = chain.index(ch.target.node)
        an.samplers.append(AnimationSampler(input=ti, output=add(Q[:, i], 'VEC4'), interpolation='LINEAR'))
        ch.sampler = len(an.samplers) - 1; done += 1
g.buffers[0].byteLength = len(blob)
g.set_binary_blob(bytes(blob)); g.save(OUT)
if REPORT:
    json.dump(rep, open(REPORT, 'w'), indent=1)
print('WHIPKEYS channels', done, json.dumps({k: rep[k] for k in ('Standing', 'AttackMelee') if k in rep}))
