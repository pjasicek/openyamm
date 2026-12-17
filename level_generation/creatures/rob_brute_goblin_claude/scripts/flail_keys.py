#!/usr/bin/env python3
"""Keys for the flail's chain (joints Flail_1, Flail_2, Flail_3, Flail_Ball from flail_graft.py) by a small chain
simulation per clip, at 384 Hz, keyed at 48 fps.

Particles: the cap's anchor (pinned to Sword), the three link hooks and the ball's centre; segment lengths from the
graft's pivots, the ball 0.077 m beyond its ring. Each step: Verlet inertia with gravity and a little air drag; in
Attack a pull toward the chain straight out of the handle, a Gaussian around the contact time (events.attack_melee
impact 1.1 s), so the ball lags the hand through the swing and lands in line with the handle on the contact frame;
length constraints (the ball heavy) and a fold limit (110 degrees between neighbouring segments); collisions of the ball and the links with capsules on the body's bones (torso,
head, arms, fists, legs), the handle, the fist and thumb up the grip, and the floor; collisions run last. Joint rotations follow the particles by the smallest turn from each
joint's rest direction (+Y), in order down the chain.

Start: the clip's first pose held for 2 s (the chain settles). Loops (Standing, Walking, Running, Jog, Sprint,
Fidget) run twice, then the second pass crossfades into a third (particle positions, then the constraints and
collisions again), so the loop's last frame runs into its first. Report per clip: the ball's
lowest point, its deepest entry into the body capsules and the floor (should be 0), the largest key-to-key turn.

Re-keying (audit lane F2, 2026-12-12): FLAIL_CLIPS=Death,Dead keys only those clips; a chain channel the clip
already has gets the new keys in place (so the script also runs on a keyed export). FLAIL_REST=Death:Dead lets the
chain come to rest over Death's last FLAIL_REST_S seconds (default 0.6: the air drag rises to 60/s) and holds Death's
last particles through Dead (static, Death's end pose), so the corpse's chain neither swings in Dead nor jumps into it.
Without them the script keys every clip as before.

Usage: flail_keys.py <grafted glb> <out glb> [report json]"""
import json
import os
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, matrix_quaternion, quaternion_matrix  # noqa: E402

IN, OUT = sys.argv[1:3]
REPORT = sys.argv[3] if len(sys.argv) > 3 else None
FPS, SUB = 48, 8
DT = 1.0 / (FPS * SUB)
G = np.array([0.0, -9.81, 0.0])
DRAG = 0.6                     # 1/s
IMPACT, SIGMA, K_HIT = 1.1, 0.09, 30.0      # Attack: pull toward the straight chain (1/s at the peak)
LOOPS = {'Standing', 'Walking', 'Running', 'Jog', 'Sprint', 'Fidget', 'Walk2'}
NAMES = ['Flail_1', 'Flail_2', 'Flail_3', 'Flail_Ball']
BALL_R, LINK_R = 0.075, 0.02      # link: its outer half width (the hooks are 4 cm across)
ONLY = set(filter(None, os.environ.get('FLAIL_CLIPS', '').split(',')))
REST = os.environ.get('FLAIL_REST', '')
REST_FROM, REST_INTO = REST.split(':') if REST else ('', '')
REST_S = float(os.environ.get('FLAIL_REST_S', '0.6'))
INV_MASS = np.array([0.0, 1.0, 1.0, 1.0, 0.12])      # anchor pinned, links light, ball heavy
CAPSULES = [('B_Pelvis', 'B_Neck', 0.13), ('B_Head', 'B_Head', 0.12),
            ('B_L_UpperArm', 'B_L_Forearm', 0.06), ('B_L_Forearm', 'B_L_Hand', 0.05),
            ('B_R_UpperArm', 'B_R_Forearm', 0.06), ('B_R_Forearm', 'B_R_Hand', 0.06),
            ('B_R_Hand', 'Sword', 0.065), ('B_L_Hand', 'B_L_Hand', 0.065),   # the fists (goblin hands are big)
            ('B_L_Thigh', 'B_L_Calf', 0.08), ('B_L_Calf', 'B_L_Foot', 0.06),
            ('B_R_Thigh', 'B_R_Calf', 0.08), ('B_R_Calf', 'B_R_Foot', 0.06)]

glb = Glb(IN)
m = Model(glb)
doc = glb.json
names = [n.get('name') for n in doc['nodes']]
ix = {n: i for i, n in enumerate(names)}
sword = ix['Sword']
chain = [ix[n] for n in NAMES]
trans = [np.array(doc['nodes'][j]['translation']) for j in chain]
pivots = np.cumsum([t[1] for t in trans])                 # along Sword +Y
seg = np.r_[np.diff(pivots), 0.077]                       # anchor->hook2, hook2->hook3, hook3->ball ring, ->centre
caps = [(ix[a], ix[b], r) for a, b, r in CAPSULES]
# the body's own skin as a collider too (the capsules miss the big head, the ears and the belly): LOD0 vertices not on
# the flail or the handle, with vertex normals; the ball's spikes reach 121 mm from its centre
SKIN_BALL_R, SKIN_LINK_R = 0.122, 0.024
jn_ = [names[j] for j in m.joints]
skin_sel = []
for p_ in m.primitives:
    if p_['skinned']:
        dom_ = np.array(jn_)[p_['joints'][np.arange(len(p_['joints'])), p_['weights'].argmax(1)]]
        skin_sel.append(~np.isin(dom_, NAMES + ['Sword']))
    else:
        skin_sel.append(None)


def skin_collider(W):
    posed = m.skinned_positions(W)
    pts, nrm = [], []
    for (P, T), sel in zip(posed, skin_sel):
        if sel is None:
            continue
        fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
        vn = np.zeros_like(P)
        for c_ in range(3):
            np.add.at(vn, T[:, c_], fn)
        vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12)
        pts.append(P[sel])
        nrm.append(vn[sel])
    pts, nrm = np.concatenate(pts), np.concatenate(nrm)
    return cKDTree(pts), pts, nrm


def skin_push(x, coll, report):
    """the nearest skin vertex's tangent plane: a particle closer than its radius in front of it (or a little behind)
    moves out along that vertex normal, at most 2 cm a substep (deeper ones are left to the capsules)"""
    tree, pts, nrm = coll
    for k in range(1, 5):
        r = SKIN_BALL_R if k == 4 else SKIN_LINK_R
        for _ in range(3):
            dist, i = tree.query(x[k])
            if dist > r:
                break
            d = float((x[k] - pts[i]) @ nrm[i])
            if d >= r or d < -0.03:
                break
            if k == 4:
                report['skin_mm'] = max(report.get('skin_mm', 0.0), (r - d) * 1000)
            x[k] = x[k] + nrm[i] * min(r - d, 0.02)


def pose(clip, t):
    W = m.world(m.sample(clip, float(t)))
    S = W[sword].copy()
    S[:3, :3] /= np.linalg.norm(S[:3, :3], axis=0)
    return W, S


def straight(S):
    """particle targets with the chain straight out of the handle"""
    a = S[:3, 3] + S[:3, 1] * pivots[0]
    return a + np.outer(np.r_[0, np.cumsum(seg)], S[:3, 1])


# the first link hangs from the cap: past this tilt off the handle's axis its side wires reach the cap
# (work/grip/link_cone.py: clear to 90 deg with the chain 1.5 cm off the cap, flail_graft.py CHAIN_LIFT)
CAP_TOP_LIFT = float(__import__('os').environ.get('CHAIN_LIFT', '0.015'))   # the cap's top is the anchor less the lift
LINK1_CONE = np.radians(float(__import__('os').environ.get('LINK1_CONE_DEG', '85')))


def push_out(x, W, S, report):
    ax = S[:3, 1]
    d1 = x[1] - x[0]
    n1 = np.linalg.norm(d1)
    if n1 > 1e-9 and np.arccos(np.clip(d1 @ ax / n1, -1, 1)) > LINK1_CONE:
        side = d1 - ax * (d1 @ ax)
        side /= max(np.linalg.norm(side), 1e-12)
        x[1] = x[0] + n1 * (np.cos(LINK1_CONE) * ax + np.sin(LINK1_CONE) * side)
    for k in range(1, 5):
        r = BALL_R if k == 4 else LINK_R
        for a, b, cr in caps + [(None, None, 0.024), ('fist', None, 0.07)]:
            if a is None:            # the handle below the cap (its bands are 2 cm thick); the lower hooks up to the cap
                top = pivots[0] - 0.02 if k == 1 else pivots[0] - CAP_TOP_LIFT
                p0, p1 = S[:3, 3] - S[:3, 1] * 0.15, S[:3, 3] + S[:3, 1] * top
            elif a == 'fist':        # the fist round the grip, the thumb up the handle
                p0, p1 = S[:3, 3] - S[:3, 1] * 0.04, S[:3, 3] + S[:3, 1] * 0.07
            else:
                p0, p1 = W[a][:3, 3], W[b][:3, 3]
            d = p1 - p0
            u = np.clip((x[k] - p0) @ d / max(d @ d, 1e-12), 0, 1)
            c = p0 + u * d
            v = x[k] - c
            dist = np.linalg.norm(v)
            need = cr + r
            if k == 4 and a is None:     # the handle: the ball's spikes, not only its core, stay off it (the shared
                need = cr + SKIN_BALL_R + 0.004    # gate counts a handle vertex inside the ball as the flail in itself)
            if dist < need:
                if k == 4 and a is not None:
                    report['body_mm'] = max(report['body_mm'], (need - dist) * 1000)
                x[k] = c + v / max(dist, 1e-9) * need
        if REST and k == 4:
            r = SKIN_BALL_R      # re-keyed corpse clips: the spikes, not only the core, stay above the floor
        if x[k][1] < r:
            if k == 4:
                report['floor_mm'] = max(report['floor_mm'], (r - x[k][1]) * 1000)
            x[k][1] = r


MAX_BEND = np.radians(110.0)       # links fold at most this far against each other
DMIN = [np.sqrt(seg[k] ** 2 + seg[k + 1] ** 2 - 2 * seg[k] * seg[k + 1] * np.cos(np.pi - MAX_BEND)) for k in range(3)]


def constrain(x):
    for _ in range(12):
        for k in range(3):             # fold limit: the hooks two apart keep a minimum distance
            d = x[k + 2] - x[k]
            dist = np.linalg.norm(d)
            wa, wb = INV_MASS[k], INV_MASS[k + 2]
            if dist < DMIN[k] and dist > 1e-9 and wa + wb > 0:
                corr = (dist - DMIN[k]) / dist / (wa + wb) * d
                x[k] += wa * corr
                x[k + 2] -= wb * corr
        for k in range(4):
            d = x[k + 1] - x[k]
            dist = np.linalg.norm(d)
            wa, wb = INV_MASS[k], INV_MASS[k + 1]
            if dist < 1e-9 or wa + wb == 0:
                continue
            corr = (dist - seg[k]) / dist / (wa + wb) * d
            x[k] += wa * corr
            x[k + 1] -= wb * corr


def simulate(clip, dur, x, xp, record, report):
    out = []
    rest = clip == REST_FROM
    n = int(round(dur * FPS))
    for f in range(n + 1):
        for s in range(SUB if f < n else 1):
            t = min((f * SUB + s) * DT, dur)
            W, S = pose(clip, t)
            coll = skin_collider(W)
            x[0] = S[:3, 3] + S[:3, 1] * pivots[0]
            drag = DRAG
            if rest and t > dur - REST_S:
                u = (t - (dur - REST_S)) / REST_S
                drag = DRAG + 60.0 * u * u * (3 - 2 * u)      # the chain comes to rest by the clip's end
            v = (x - xp) * (1 - min(drag * DT, 1.0))
            xp = x.copy()
            x[1:] += v[1:] + G * DT * DT
            if clip == 'Attack':
                k = K_HIT * np.exp(-((t - IMPACT) / SIGMA) ** 2)
                x[1:] += (straight(S)[1:] - x[1:]) * min(k * DT, 1.0)
            constrain(x)
            push_out(x, W, S, report)
            constrain(x)
            skin_push(x, coll, report)
            push_out(x, W, S, report)      # collisions last: the constraints must not pull a link back in
            if s == 0 and record:
                out.append((W, S, x.copy()))
    return out, x, xp


def arc(a, b):
    """shortest-arc quaternion (x, y, z, w) turning unit vector a onto unit vector b"""
    axis = np.cross(a, b)
    s, c = np.linalg.norm(axis), float(a @ b)
    if s < 1e-9:
        if c > 0:
            return np.array([0, 0, 0, 1.0])
        perp = np.cross(a, [1.0, 0, 0]) if abs(a[0]) < 0.9 else np.cross(a, [0, 0, 1.0])
        return np.r_[perp / np.linalg.norm(perp), 0.0]
    ang = np.arctan2(s, c)
    return np.r_[axis / s * np.sin(ang / 2), np.cos(ang / 2)]


def qmul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return np.array([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz])


def rot3(q):
    r = quaternion_matrix(q)
    return r[:3, :3]


def rotations(W, S, x, prev):
    """local quaternions of the four joints so each +Y follows its segment: the previous frame's rotation turned by the
    smallest arc onto the new direction (no flips when a segment hangs opposite its rest direction)"""
    qs = []
    parent = S.copy()
    for k in range(4):
        d = x[k + 1] - x[k]
        d /= np.linalg.norm(d)
        local_d = parent[:3, :3].T @ d
        cur = rot3(prev[k]) @ np.array([0.0, 1.0, 0.0])
        q = qmul(arc(cur, local_d), prev[k])
        q /= np.linalg.norm(q)
        qs.append(q)
        T = np.eye(4)
        T[:3, 3] = trans[k]
        R = np.eye(4)
        R[:3, :3] = rot3(q)
        parent = parent @ T @ R
    return np.array(qs)


def new_accessor(values, kind):
    values = np.ascontiguousarray(values, np.float32)
    return glb.append_accessor(values, kind)


summary = {}
rest_end = None      # (particles, last quaternions) of REST_FROM
clips = [c for c in m.clips if not ONLY or c in ONLY]
if REST_INTO in clips and REST_FROM in clips:
    clips = [c for c in clips if c != REST_INTO] + [REST_INTO]     # Dead after Death
for clip in clips:
    dur = m.clip_times(clip)[-1]
    report = {'body_mm': 0.0, 'floor_mm': 0.0}
    W, S = pose(clip, 0.0)
    x = straight(S)
    x[1:] += G * 0.0
    xp = x.copy()
    # settle on the first pose (2 s)
    hold = {'body_mm': 0.0, 'floor_mm': 0.0}
    coll = skin_collider(W)
    for _ in range(int(2.0 / DT)):
        x[0] = S[:3, 3] + S[:3, 1] * pivots[0]
        v = (x - xp) * (1 - 3.0 * DT)
        xp = x.copy()
        x[1:] += v[1:] + G * DT * DT
        constrain(x)
        push_out(x, W, S, hold)
        constrain(x)
        skin_push(x, coll, hold)
        push_out(x, W, S, hold)
    if clip in LOOPS:
        _, x, xp = simulate(clip, dur, x, xp, False, {'body_mm': 0.0, 'floor_mm': 0.0})
    if clip == REST_INTO and rest_end is not None:
        # held: Death's last particles, the anchor on Dead's handle (Dead is Death's end pose)
        frames = []
        for f in range(int(round(dur * FPS)) + 1):
            Wf, Sf = pose(clip, min(f / FPS, dur))
            xf = rest_end[0].copy()
            xf[0] = Sf[:3, 3] + Sf[:3, 1] * pivots[0]
            frames.append((Wf, Sf, xf))
    else:
        frames, x, xp = simulate(clip, dur, x, xp, True, report)
    if clip in LOOPS:
        # seamless loop: crossfade this pass (B) into the next one (A), particle positions, A at the start and B at
        # the end (A's first frame follows B's last), then the constraints and collisions again on the blend
        nxt, _, _ = simulate(clip, dur, x.copy(), xp.copy(), True, {'body_mm': 0.0, 'floor_mm': 0.0})
        blended = []
        for f, ((Wf, Sf, xb), (_, _, xa)) in enumerate(zip(frames, nxt)):
            w = f / (len(frames) - 1)
            w = w * w * (3 - 2 * w)
            xf = (1 - w) * xa + w * xb
            xf[0] = Sf[:3, 3] + Sf[:3, 1] * pivots[0]
            for _ in range(3):
                constrain(xf)
                push_out(xf, Wf, Sf, report)
            blended.append((Wf, Sf, xf))
        frames = blended
    prev = np.tile([0, 0, 0, 1.0], (4, 1)) if not (clip == REST_INTO and rest_end is not None) else rest_end[1]
    quats = []
    for Wf, Sf, xf in frames:
        prev = rotations(Wf, Sf, xf, prev)
        quats.append(prev)
    quats = np.array(quats)      # (frames, 4 joints, 4)
    seam = 0.0
    if clip in LOOPS:
        # the links' roll round their own axes drifts over a loop (each frame turns them by the smallest arc): the
        # last frame runs into the first with every link pointing the same way but rolled. Spread each joint's roll
        # mismatch over the clip, about its own axis on the right of its chain-relative rotation (directions kept).
        q0 = rotations(frames[0][0], frames[0][1], frames[0][2], quats[-1])

        def chain_rel(qs):
            out, acc = [], np.eye(3)
            for k in range(4):
                acc = acc @ rot3(qs[k])
                out.append(acc)
            return out
        A0, B0 = chain_rel(quats[0]), chain_rel(q0)
        delta = []
        for k in range(4):
            Rd = A0[k].T @ B0[k]                       # a turn about local +Y (the same link direction)
            delta.append(np.arctan2(Rd[0, 2] - Rd[2, 0], Rd[0, 0] + Rd[2, 2]))
        n_f = len(quats)
        for f in range(n_f):
            w = f / (n_f - 1)
            rel = chain_rel(quats[f])
            new_rel = []
            for k in range(4):
                c_, s_ = np.cos(-delta[k] * w), np.sin(-delta[k] * w)
                Ry = np.array([[c_, 0, s_], [0, 1, 0], [-s_, 0, c_]])
                new_rel.append(rel[k] @ Ry)
            for k in range(4):
                loc = new_rel[k] if k == 0 else new_rel[k - 1].T @ new_rel[k]
                q = matrix_quaternion(loc)
                quats[f, k] = q if q @ quats[f, k] >= 0 else -q
        q0 = rotations(frames[0][0], frames[0][1], frames[0][2], quats[-1])
        seam = max(float(np.degrees(2 * np.arccos(min(1.0, abs(float(q0[k] @ quats[0, k])))))) for k in range(4))
    for f in range(1, len(quats)):        # continuous hemispheres for LINEAR interpolation
        for k in range(4):
            if quats[f, k] @ quats[f - 1, k] < 0:
                quats[f, k] = -quats[f, k]
    turn = 0.0
    for k in range(4):
        dots = np.abs(np.sum(quats[1:, k] * quats[:-1, k], axis=1)).clip(0, 1)
        turn = max(turn, float(np.degrees(2 * np.arccos(dots)).max()) if len(dots) else 0.0)
    lowest = min(float(xf[4][1]) for _, _, xf in frames) - BALL_R
    times = np.arange(len(quats), dtype=np.float32) / FPS
    times[-1] = dur
    if clip == REST_FROM:
        rest_end = (frames[-1][2].copy(), quats[-1].copy())
    anim = doc['animations'][m.clips[clip]]
    tin = new_accessor(times.reshape(-1, 1), 'SCALAR')
    for k, j in enumerate(chain):
        smp = {'input': tin, 'interpolation': 'LINEAR', 'output': new_accessor(quats[:, k], 'VEC4')}
        old = [c for c in anim['channels'] if c['target'].get('node') == j and c['target']['path'] == 'rotation']
        if old:
            anim['samplers'][old[0]['sampler']] = smp
        else:
            anim['samplers'].append(smp)
            anim['channels'].append({'sampler': len(anim['samplers']) - 1, 'target': {'node': j, 'path': 'rotation'}})
    summary[clip] = {'keys': len(quats), 'ball_lowest_m': round(lowest, 3), 'ball_into_body_mm': round(report['body_mm'], 1),
                     'ball_into_floor_mm': round(report['floor_mm'], 1),
                     'ball_into_skin_mm': round(report.get('skin_mm', 0.0), 1), 'max_key_turn_deg': round(turn, 1), 'loop_seam_deg': round(seam, 1)}
    if clip == 'Attack':
        f = int(round(IMPACT * FPS))
        Wf, Sf, xf = frames[f]
        d = xf[4] - xf[0]
        summary[clip]['contact_frame'] = f
        summary[clip]['contact_ball_vs_handle_deg'] = round(float(np.degrees(np.arccos(np.clip(
            d @ Sf[:3, 1] / np.linalg.norm(d), -1, 1)))), 1)
    print(clip, summary[clip])
glb.write(OUT)
if REPORT:
    json.dump(summary, open(REPORT, 'w'), indent=1)
print('KEYS', OUT)
