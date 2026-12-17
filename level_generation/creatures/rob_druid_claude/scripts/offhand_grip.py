"""The druid's right hand on the spear in Attack (grip audit 2026-12-11, row 26: an off hand within 10 cm of the shaft
must grip it). The base Attack is a two-handed thrust: the right fist already closes round the shaft from about 0.31
to 0.83 s (the gate passes there), but it comes onto the shaft over five frames and leaves over ten, hanging 2-6 cm off
the shaft axis, and one frame (0.69 s) jumps 5 cm off it.

This pins the right hand to the spear for every frame of a window: at each key the hand's world pose is the spear's
world pose times the grip the hand has at --ref-t (hand relative to the spear, where the gate passes), reached by
two-bone IK of the upper arm and forearm (the elbow stays in the plane of its own pose, the swings are the smallest
rotations) and the hand's own rotation. Outside the window the clip is unchanged; the window's edges are the last
frames whose own pose is within 10 cm of the shaft, so the hand comes onto the shaft and leaves it between two frames
(the gate frames of a 48 fps grid, which the keys use: linspace(0, end, round(end * 48) + 1)). The finger keys are
not touched (the right fingers hold one fist pose in Attack).
Twist bones (children of the upper arm and forearm) keep their own local keys.

Usage: offhand_grip.py <in glb> <out glb> --clip Attack --ref-t 0.40 --window 0.18,1.08
       [--side R] [--socket Spear] [--fps 48] [--slide <prop glb> [--roll]]"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
from glb_pose import Glb, Model, matrix_quaternion  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('out')
ap.add_argument('--clip', default='Attack')
ap.add_argument('--ref-t', type=float, required=True)
ap.add_argument('--window', required=True)
ap.add_argument('--side', default='R')
ap.add_argument('--socket', default='Spear')
ap.add_argument('--fps', type=float, default=48.0)
ap.add_argument('--slide', help='the prop GLB: the hand keeps its own place along the shaft (its LOD0 vertices give '
                                'the axis) and only its distance to the shaft and its turn come from the grip')
ap.add_argument('--reach-margin', type=float, default=0.01,
                help='m: with --slide, a grip the arm cannot reach slides along the shaft until the wrist is this much '
                     'inside the straight arm')
ap.add_argument('--roll', action='store_true', help='with --slide: the hand also keeps its own roll round the shaft')
ap.add_argument('--roll-orient', action='store_true',
                help='with --roll: the roll is the twist round the shaft of the hand\'s own turn from the grip, not the '
                     'angle of its own place round the shaft (that angle swings 40-50 deg a frame where the wrist '
                     'crosses near the shaft as it lets go: the druid\'s Attack at 1.07 s)')
ap.add_argument('--flex-limit', type=float,
                help='deg: where the pinned hand bends further than this off the forearm (the shared gate\'s '
                     'wrist_flexion_deg, its limit 70), the elbow swivels round the shoulder-wrist line by the '
                     'smallest angle that brings it under (the hand keeps its pose); the swivel is spread over '
                     'neighbouring frames (--swivel-sigma frames)')
ap.add_argument('--swivel-max', type=float, default=45.0)
ap.add_argument('--tail-own', type=int, default=0,
                help='with --slide: over the window\'s last N frames the hand turns toward its own turn (1/N .. all '
                     'of it on the last), pivoting on the shaft point nearest the wrist, so the shaft stays in the '
                     'palm; it leaves the shaft already in its own turn (no wrist bend, no turn step at the exit)')
ap.add_argument('--swivel-sigma', type=float, default=1.5)
a = ap.parse_args()

g = Glb(Path(a.src))
m = Model(g)
doc = g.json
names = [n.get('name') for n in doc['nodes']]
S = a.side
up, fo, ha, so = (names.index(x) for x in (f'B_{S}_UpperArm', f'B_{S}_Forearm', f'B_{S}_Hand', a.socket))
assert m.parent[fo] == up and m.parent[ha] == fo, 'expects UpperArm -> Forearm -> Hand'
w0, w1 = (float(x) for x in a.window.split(','))
end = m.clip_times(a.clip)[-1]
T = np.linspace(0.0, end, max(2, int(round(end * a.fps)) + 1))


def unit(v):
    return v / np.linalg.norm(v)


def rot_between(u, v):
    """Smallest rotation matrix taking direction u to direction v."""
    u, v = unit(u), unit(v)
    c = float(np.clip(u @ v, -1, 1))
    ax = np.cross(u, v)
    s = np.linalg.norm(ax)
    if s < 1e-9:
        return np.eye(3)
    k = ax / s
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    th = np.arctan2(s, c)
    return np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * K @ K


def rot_only(M):
    return M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0, keepdims=True)


Wr = m.world(m.sample(a.clip, a.ref_t))
G = np.linalg.inv(Wr[so]) @ Wr[ha]          # the hand in the spear's frame at the reference grip
if a.slide:
    pg = Glb(Path(a.slide))
    PV = pg.accessor(pg.json['meshes'][pg.json['nodes'][0]['mesh']]['primitives'][0]['attributes']['POSITION'])
    PV = PV.astype(np.float64)
    C0 = PV.mean(0)
    U0 = np.linalg.eigh(np.cov((PV - C0).T))[1][:, -1]

keys = {up: [], fo: [], ha: []}
report = []
frames = []
for t in T:
    loc = m.sample(a.clip, float(t))
    W = m.world(loc)
    q_up, q_fo, q_ha = (loc.get(j, m.rest[j])[1] for j in (up, fo, ha))
    if not (w0 <= t <= w1):
        frames.append((t, None, None, (q_up, q_fo, q_ha)))
        continue
    Ht = W[so] @ G                           # target hand pose
    ps, pe, pw = W[up][:3, 3], W[fo][:3, 3], W[ha][:3, 3]
    if a.slide:                              # keep the hand's own place along the shaft
        u = unit(W[so][:3, :3] @ U0)
        Ht[:3, 3] += u * ((pw - Ht[:3, 3]) @ u)
        if a.roll:                           # and its own roll round the shaft (the grip turns with it)
            a0 = (W[so] @ np.r_[C0, 1.0])[:3]
            rt = (Ht[:3, 3] - a0) - u * ((Ht[:3, 3] - a0) @ u)
            ro = (pw - a0) - u * ((pw - a0) @ u)
            phi = np.arctan2(np.cross(rt, ro) @ u, rt @ ro)
            if a.roll_orient:                    # the twist round u of own-turn-from-target (quaternion's axis part)
                Rrel = rot_only(W[ha]) @ rot_only(Ht).T
                qw = np.sqrt(max(1 + np.trace(Rrel), 1e-12)) / 2
                qv = np.array([Rrel[2, 1] - Rrel[1, 2], Rrel[0, 2] - Rrel[2, 0], Rrel[1, 0] - Rrel[0, 1]]) / (4 * qw)
                phi = 2 * np.arctan2(qv @ u, qw)
            K =np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]])
            Rr = np.eye(3) + np.sin(phi) * K + (1 - np.cos(phi)) * K @ K
            Ht[:3, :3] = Rr @ Ht[:3, :3]
            Ht[:3, 3] = a0 + Rr @ (Ht[:3, 3] - a0)
    l1, l2 = np.linalg.norm(pe - ps), np.linalg.norm(pw - pe)
    if a.slide:                              # out of reach: slide the grip along the shaft toward the shoulder
        reach = l1 + l2 - a.reach_margin
        wv = Ht[:3, 3] - ps
        if np.linalg.norm(wv) > reach:
            b_ = wv @ u
            disc = b_ * b_ - wv @ wv + reach * reach
            sroots = [-b_ - np.sqrt(disc), -b_ + np.sqrt(disc)] if disc >= 0 else [-b_]
            Ht[:3, 3] += u * min(sroots, key=abs)
    if a.slide and a.tail_own:
        Tw = T[(T >= w0) & (T <= w1)]
        j = len(Tw) - 1 - int(np.argmin(np.abs(Tw - t)))
        if j < a.tail_own:
            b = (a.tail_own - j) / a.tail_own
            Rd = rot_only(W[ha]) @ rot_only(Ht).T
            ang = np.arccos(np.clip((np.trace(Rd) - 1) / 2, -1, 1))
            if ang > 1e-6:
                axv = np.array([Rd[2, 1] - Rd[1, 2], Rd[0, 2] - Rd[2, 0], Rd[1, 0] - Rd[0, 1]]) / (2 * np.sin(ang))
                Kd = np.array([[0, -axv[2], axv[1]], [axv[2], 0, -axv[0]], [-axv[1], axv[0], 0]])
                Rb = np.eye(3) + np.sin(b * ang) * Kd + (1 - np.cos(b * ang)) * Kd @ Kd
                a0 = (W[so] @ np.r_[C0, 1.0])[:3]
                c = a0 + u * ((Ht[:3, 3] - a0) @ u)
                Ht[:3, :3] = Rb @ Ht[:3, :3]
                Ht[:3, 3] = c + Rb @ (Ht[:3, 3] - c)
    frames.append((t, W, Ht, None))

# the gate's wrist flexion (run_gates.py): the hand's swing off the forearm twist bone's rest relation, about the axis
# from the wrist to the mean finger root
W0 = m.world({})
twn = f'B_{S}_ForearmTwist'
tw_i = names.index(twn) if twn in names else fo
fingers0 = [names.index(f'B_{S}_Finger{i}') for i in range(5) if f'B_{S}_Finger{i}' in names]
tr0, hr0 = rot_only(W0[tw_i]), rot_only(W0[ha])
ax_h = hr0.T @ unit(np.mean([W0[k][:3, 3] for k in fingers0], axis=0) - W0[ha][:3, 3])


def arm(W, Ht, psi):
    """two-bone IK to the target hand pose, the elbow swivelled psi (rad) round the shoulder-wrist line"""
    ps, pe, pw = W[up][:3, 3], W[fo][:3, 3], W[ha][:3, 3]
    l1, l2 = np.linalg.norm(pe - ps), np.linalg.norm(pw - pe)
    tw = Ht[:3, 3]
    d = min(np.linalg.norm(tw - ps), l1 + l2 - 1e-5)
    x = unit(tw - ps)
    a_ = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = np.sqrt(max(l1 * l1 - a_ * a_, 0.0))
    v = (pe - ps) - x * ((pe - ps) @ x)
    y = unit(v) if np.linalg.norm(v) > 1e-6 else unit(np.cross(x, [0, 1.0, 0]))
    y = np.cos(psi) * y + np.sin(psi) * np.cross(x, y)
    pe2 = ps + x * a_ + y * h
    # upper arm: swing its world rotation so the elbow goes to pe2
    R1 = rot_between(pe - ps, pe2 - ps)
    Wup = W[up].copy()
    Wup[:3, :3] = R1 @ W[up][:3, :3]
    Lup = np.linalg.inv(W[m.parent[up]]) @ Wup
    # forearm: with the new upper arm, swing so the wrist goes to the target
    Lfo0 = np.eye(4)
    Lfo0[:3, :3] = np.linalg.inv(W[up][:3, :3]) @ W[fo][:3, :3]
    Lfo0[:3, 3] = (np.linalg.inv(W[up]) @ W[fo])[:3, 3]
    Wfo = Wup @ Lfo0
    pw_now = (Wfo @ (np.linalg.inv(W[fo]) @ np.r_[pw, 1.0]))[:3]
    R2 = rot_between(pw_now - Wfo[:3, 3], tw - Wfo[:3, 3])
    Wfo2 = Wfo.copy()
    Wfo2[:3, :3] = R2 @ Wfo[:3, :3]
    Lfo = np.linalg.inv(Wup) @ Wfo2
    # hand: its world rotation is the target's
    Lha_R = np.linalg.inv(Wfo2[:3, :3]) @ Ht[:3, :3]
    Wha = Wfo2 @ np.r_[np.c_[Lha_R, (np.linalg.inv(W[fo]) @ W[ha])[:3, 3]], [[0, 0, 0, 1]]]
    # the twist bone keeps its local key under the new forearm
    tp = rot_only(Wfo2 @ np.linalg.inv(W[fo]) @ W[tw_i])
    rel = (tp @ tr0.T @ hr0).T @ rot_only(Ht)
    flex = np.degrees(np.arccos(np.clip(unit(rel @ ax_h) @ ax_h, -1, 1)))
    return Lup, Lfo, Lha_R, Wha, flex


psi = np.zeros(len(frames))
if a.flex_limit is not None:
    grid = np.radians(np.arange(-a.swivel_max, a.swivel_max + 0.01, 1.0))
    order = np.argsort(np.abs(grid), kind='stable')
    for k, (t, W, Ht, own) in enumerate(frames):
        if W is None:
            continue
        if arm(W, Ht, 0.0)[4] <= a.flex_limit:
            continue
        best = min(grid, key=lambda g_: arm(W, Ht, g_)[4])
        for g_ in grid[order]:
            if arm(W, Ht, g_)[4] <= a.flex_limit:
                best = g_
                break
        psi[k] = best
    need = psi.copy()
    if np.any(need):
        # spread: the largest needed swivel within +-2 frames, then a Gaussian; never below what a frame needs
        r = 2
        wide = np.array([need[max(0, k - r):k + r + 1][np.argmax(np.abs(need[max(0, k - r):k + r + 1]))]
                         for k in range(len(need))])
        ks = np.arange(-6, 7)
        ker = np.exp(-0.5 * (ks / a.swivel_sigma) ** 2)
        sm = np.array([sum(ker[j] * wide[min(max(k + ks[j], 0), len(wide) - 1)] for j in range(len(ks))) / ker.sum()
                       for k in range(len(wide))])
        psi = np.where(np.abs(sm) >= np.abs(need), sm, need)
        inside = np.array([f[1] is not None for f in frames])
        psi[~inside] = 0.0
    print('swivel deg:', ', '.join(f'{frames[k][0]:.3f}:{np.degrees(psi[k]):+.0f}' for k in np.flatnonzero(psi)))

flexes = []
for k, (t, W, Ht, own) in enumerate(frames):
    if W is None:
        for j, q in zip((up, fo, ha), own):
            keys[j].append(q)
        continue
    Lup, Lfo, Lha_R, Wha, flex = arm(W, Ht, psi[k])
    flexes.append((round(float(t), 4), round(float(flex), 1)))
    keys[up].append(matrix_quaternion(rot_only(Lup)))
    keys[fo].append(matrix_quaternion(rot_only(Lfo)))
    keys[ha].append(matrix_quaternion(rot_only(np.eye(4)[:3, :3] @ Lha_R)))
    pw = W[ha][:3, 3]
    tw = Ht[:3, 3]
    report.append((round(float(t), 4), round(float(np.linalg.norm(pw - tw)) * 100, 2),
                   round(float(np.linalg.norm(Wha[:3, 3] - tw)) * 1000, 2),
                   round(float(np.degrees(np.arccos(np.clip((np.trace(rot_only(Wha).T @ rot_only(Ht)) - 1) / 2,
                                                                  -1, 1)))), 3)))
print('wrist flexion (gate) max', max(f[1] for f in flexes), 'at', max(flexes, key=lambda f: f[1])[0])

an = doc['animations'][m.clips[a.clip]]
tin = g.append_accessor(T[:, None], 'SCALAR')
for j, qs in keys.items():
    qs = np.array(qs, float)
    for k in range(1, len(qs)):                 # one hemisphere, no long-way slerp between keys
        if qs[k] @ qs[k - 1] < 0:
            qs[k] = -qs[k]
    ch = next((c for c in an['channels'] if c['target']['node'] == j and c['target']['path'] == 'rotation'), None)
    an['samplers'].append({'input': tin, 'output': g.append_accessor(qs, 'VEC4'), 'interpolation': 'LINEAR'})
    if ch is None:
        an['channels'].append({'sampler': len(an['samplers']) - 1, 'target': {'node': j, 'path': 'rotation'}})
    else:
        ch['sampler'] = len(an['samplers']) - 1
g.write(a.out)
Path(a.out + '.offhand.json').write_text(json.dumps({'clip': a.clip, 'ref_t': a.ref_t, 'window': [w0, w1],
                                                     'frames': report}))
print('moved cm (max)', max(r[1] for r in report), '| reached mm (max)', max(r[2] for r in report),
      '| hand rotation error deg (max)', max(r[3] for r in report), '| frames', len(report))
print('WROTE', a.out)
