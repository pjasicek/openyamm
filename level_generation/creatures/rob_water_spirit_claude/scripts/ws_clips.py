"""Water spirit clip corrections (GLB level, after the splice): the base gorgon is an archer, the variant casts a water
burst with open hands (Maestro xm1046a: both arms rise over the head, then fling out wide and forward).
- Attack: the arm chains (UpperArm, ForeArm) are turned toward authored world directions on a 30 fps grid, blended in
  and out of the base Attack (whose tail, body and head stay); the fingers open while the arms work.
- Every clip: the left hand, which held the bow, relaxes to the right hand's curl (its finger keys slerped toward the
  rest rotation, KEEP of the base angle).
Directions are in the model's space: +X the creature's left, +Y up, +Z forward. Usage: ws_clips.py <in glb> <out glb>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
import glb_pose as gp  # noqa: E402

KEEP = 0.27            # left finger curl kept from the bow grip (54.5 deg -> ~15 deg, the right hand's)
FPS = 30
# (fraction of the clip, upper arm direction, forearm direction) for the left side; the right mirrors x
POSES = [(0.30, (0.45, 0.85, 0.15), (0.20, 0.95, 0.15)),
         (0.45, (0.40, 0.90, 0.10), (0.15, 0.97, 0.12)),
         (0.55, (0.85, 0.30, 0.45), (0.75, 0.35, 0.55)),
         (0.75, (0.80, 0.10, 0.50), (0.70, 0.00, 0.70))]
W_IN, W_FULL, W_OUT, W_END = 0.0, 0.30, 0.75, 1.0
FINGERS = ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb')


def ease(u):
    u = float(np.clip(u, 0, 1))
    return u * u * (3 - 2 * u)


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def target(f, side):
    s = 1.0 if side == 'L' else -1.0
    if f <= POSES[0][0]:
        k = POSES[0]
        return unit(np.array(k[1]) * [s, 1, 1]), unit(np.array(k[2]) * [s, 1, 1])
    for a, b in zip(POSES, POSES[1:]):
        if f <= b[0]:
            t = ease((f - a[0]) / (b[0] - a[0]))
            u = (1 - t) * np.array(a[1]) + t * np.array(b[1])
            fo = (1 - t) * np.array(a[2]) + t * np.array(b[2])
            return unit(u * [s, 1, 1]), unit(fo * [s, 1, 1])
    k = POSES[-1]
    return unit(np.array(k[1]) * [s, 1, 1]), unit(np.array(k[2]) * [s, 1, 1])


def weight(f):
    if f < W_FULL:
        return ease((f - W_IN) / (W_FULL - W_IN))
    if f <= W_OUT:
        return 1.0
    return 1.0 - ease((f - W_OUT) / (W_END - W_OUT))


def min_rot(a, b):
    a, b = unit(a), unit(b)
    c = np.cross(a, b)
    d = float(np.dot(a, b))
    if d < -0.9999:
        return np.eye(3)   # not reached by these targets
    k = np.array([[0, -c[2], c[1]], [c[2], 0, -c[0]], [-c[1], c[0], 0]])
    return np.eye(3) + k + k @ k / (1 + d)


def slerp_dir(a, b, t):
    a, b = unit(a), unit(b)
    om = np.arccos(np.clip(np.dot(a, b), -1, 1))
    if om < 1e-6:
        return a
    return unit((np.sin((1 - t) * om) * a + np.sin(t * om) * b) / np.sin(om))


g = gp.Glb(sys.argv[1])
m = gp.Model(g)
doc = g.json
names = [n.get('name') for n in doc['nodes']]
idx = {n: i for i, n in enumerate(names)}
anims = {a['name']: a for a in doc['animations']}


def set_channel(anim, node, times, quats):
    """Points the node's rotation channel in this clip at new keys (adds the channel when the clip has none)."""
    tin = g.append_accessor(np.asarray(times, np.float32).reshape(-1, 1), 'SCALAR')
    tout = g.append_accessor(np.asarray(quats, np.float32), 'VEC4')
    anim['samplers'].append({'input': tin, 'output': tout, 'interpolation': 'LINEAR'})
    for ch in anim['channels']:
        if ch['target']['node'] == node and ch['target']['path'] == 'rotation':
            ch['sampler'] = len(anim['samplers']) - 1
            return
    anim['channels'].append({'sampler': len(anim['samplers']) - 1, 'target': {'node': node, 'path': 'rotation'}})


# Attack: arms
att = anims['Attack']
dur = max(float(g.accessor(s['input']).max()) for s in att['samplers'])
grid = np.round(np.arange(0, dur + 1e-6, 1 / FPS), 6)
grid[-1] = dur
arm_nodes = {s: (idx[f'UpperArm_{s}'], idx[f'ForeArm_{s}'], idx[f'Hand_{s}']) for s in 'LR'}
finger_nodes = [idx[n] for n in names if n and n[:-3] in FINGERS or (n and any(n.startswith(f) and n[-2:] in ('_L', '_R')
                                                                              for f in FINGERS))]
finger_nodes = sorted(set(i for i in finger_nodes if names[i].endswith(('_L', '_R'))))
keys = {n: [] for s in 'LR' for n in arm_nodes[s][:2]}
fkeys = {n: [] for n in finger_nodes}
for t in grid:
    f = t / dur
    w = weight(f)
    local = m.sample('Attack', float(t))
    for s in 'LR':
        u, fo, h = arm_nodes[s]
        du, df = target(f, s)
        for node, child, want in ((u, fo, du), (fo, h, df)):
            world = m.world(local)
            cur = world[child][:3, 3] - world[node][:3, 3]
            d = slerp_dir(cur, want, w)
            rw = min_rot(cur, d) @ world[node][:3, :3]
            pr = world[m.parent[node]][:3, :3]
            sc = np.linalg.norm(pr, axis=0)
            rl = (pr / sc).T @ rw
            q = gp.matrix_quaternion(np.pad(rl, ((0, 1), (0, 1))) + np.diag([0, 0, 0, 1]))
            trs = local.setdefault(node, [p.copy() for p in m.rest[node]])
            trs[1] = np.asarray(q, float)
            keys[node].append(trs[1].copy())
    for n in finger_nodes:
        base = local.get(n, m.rest[n])[1]
        q = gp.slerp(base, m.rest[n][1], 0.9 * w)
        if names[n].endswith('_L'):
            q = gp.slerp(m.rest[n][1], q, KEEP) if w < 1e-6 else q
        fkeys[n].append(np.asarray(q, float) / np.linalg.norm(q))
for n, q in keys.items():
    set_channel(att, n, grid, q)
for n, q in fkeys.items():
    set_channel(att, n, grid, q)
print('ATTACK', round(dur, 3), 's keys', len(grid), 'arm joints', len(keys), 'fingers', len(fkeys))

# every clip (audit fix F4, 2026-12-12): the right fingers relax toward the open bind hand (RELAX of their own curl
# kept), the left fingers are the right ones mirrored (the bow hand's keys bent and twisted the fingers across each
# other), and the right upper arm turns ARM_OUT degrees out from the body (the resting hand cleared the belly by 7 mm)
RELAX = float(__import__('os').environ.get('WS_RELAX', '0.5'))
ARM_OUT = float(__import__('os').environ.get('WS_ARM_OUT', '6'))
M = np.diag([-1.0, 1.0, 1.0])
bind_w = {j: np.linalg.inv(m.inverse_binds[k]) for k, j in enumerate(m.joints)}


def rot3(q):
    return gp.quaternion_matrix(np.asarray(q, float) / np.linalg.norm(q))[:3, :3]


def quat3(r):
    return np.asarray(gp.matrix_quaternion(np.pad(r, ((0, 1), (0, 1))) + np.diag([0, 0, 0, 1])), float)


def bind_rot(j):
    r = bind_w[j][:3, :3]
    return r / np.linalg.norm(r, axis=0)


def channel(anim, node):
    for ch in anim['channels']:
        if ch['target']['node'] == node and ch['target']['path'] == 'rotation':
            s_ = anim['samplers'][ch['sampler']]
            return g.accessor(s_['input'])[:, 0].astype(float), g.accessor(s_['output']).astype(float)
    return None


right_fingers = [n for n in finger_nodes if names[n].endswith('_R')]
arm_r = idx['UpperArm_R']
# which way is "out" for the right arm: the turn about the forward axis that moves the right hand to -x
zr = lambda deg: gp.quaternion_matrix(np.r_[0, 0, np.sin(np.radians(deg) / 2), np.cos(np.radians(deg) / 2)])[:3, :3]  # noqa: E731
par_r = bind_rot(m.parent[arm_r])
hand_rel = bind_w[idx['Hand_R']][:3, 3] - bind_w[arm_r][:3, 3]
out_deg = ARM_OUT if (zr(ARM_OUT) @ hand_rel)[0] < hand_rel[0] else -ARM_OUT
turn = par_r.T @ zr(out_deg) @ par_r          # the world turn in the parent's bind frame
for name, anim in anims.items():
    dur_c = max(float(g.accessor(s_['input']).max()) for s_ in anim['samplers'])
    n_ch = 0
    for rn in right_fingers:
        ln = idx[names[rn][:-2] + '_L']
        ch = channel(anim, rn)
        b_r, b_l = m.rest[rn][1], m.rest[ln][1]
        if ch is None:
            times, keys = np.array([0.0]), np.array([b_r])
        else:
            times, keys = ch
        keys = np.array([gp.slerp(b_r, k / np.linalg.norm(k), 1 - RELAX) for k in keys])
        set_channel(anim, rn, times, keys)
        A_r, A_l = bind_rot(rn), bind_rot(ln)
        Rb_r, Rb_l = rot3(b_r), rot3(b_l)
        out = []
        for k in keys:
            delta = Rb_r.T @ rot3(k)                   # the right finger's turn in its own bind frame
            D = A_r @ delta @ A_r.T                     # ... in model axes
            Dm = M @ D @ M                              # mirrored across the body's middle plane
            out.append(quat3(Rb_l @ (A_l.T @ Dm @ A_l)))
        set_channel(anim, ln, times, out)
        n_ch += 1
    ch = channel(anim, arm_r)
    if ch is not None and ARM_OUT:
        times, keys = ch
        if name == 'Attack':
            wts = np.array([1 - weight(t_ / dur) for t_ in times])   # the cast's own arm poses stay
        else:
            wts = np.ones(len(times))
        new = []
        for k, wt in zip(keys, wts):
            q_out = quat3(turn @ rot3(k))
            new.append(gp.slerp(k / np.linalg.norm(k), q_out, float(wt)))
        set_channel(anim, arm_r, times, new)
    print('HANDS', name, 'finger pairs', n_ch, 'right arm out', round(out_deg, 1), 'deg')

def clear_hand(clip, side, interval, shift, direction):
    """Steer a forearm around brief contacts. Keep all original samples and end poses."""
    start, peak, release, end = interval
    elbow, wrist = idx['ForeArm_' + side], idx['Hand_' + side]
    old_times, _ = channel(anims[clip], elbow)
    extra = np.arange(np.ceil(start * FPS), end * FPS) / FPS
    extra = extra[np.abs(extra[:, None] - old_times).min(axis=1) > 1e-6]
    times = np.sort(np.concatenate([old_times, extra]))
    keys = []
    for t in times:
        world = m.world(m.sample(clip, float(t)))
        forearm = world[wrist][:3, 3] - world[elbow][:3, 3]
        strength = ease((t - start) / (peak - start)) * ease((end - t) / (end - release))
        desired = forearm + strength * shift * unit(direction)
        turn = min_rot(forearm, desired)
        parent = world[m.parent[elbow]][:3, :3]
        keys.append(quat3(np.linalg.solve(parent, turn @ world[elbow][:3, :3])))
    set_channel(anims[clip], elbow, times, keys)


# Right palm against Spine2 during the turn, then left fingers against the flared hood.
clear_hand('Death', 'R', (.27, .41, .46, .62), .035, [-.46, .24, .85])
clear_hand('Death', 'L', (.56, .705, .835, .94), .04, [1, 0, -1])
# During wind-up the original bow draw reverses the right elbow by 31 cm in a
# single frame, dragging the palm through the flared hood. Interpolate directly
# between our low and high poses, keeping the release and recovery untouched.
for node in arm_nodes['R']:
    times, keys = channel(att, node)
    start, end = 2, 10
    for k in range(start + 1, end):
        keys[k] = gp.slerp(keys[start], keys[end], (k - start) / (end - start))
    set_channel(att, node, times, keys)
g.write(sys.argv[2])
print('WROTE', sys.argv[2])
