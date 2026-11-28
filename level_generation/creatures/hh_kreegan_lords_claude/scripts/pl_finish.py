#!/usr/bin/env python3
"""Stage 3 of the Pit Lord body: from work/body/clips_raw.glb to work/body/hh_pitlord_body.glb.
- fingers: the donor's finger curl as a change from its rest, on our rest finger locals (the grip);
- soles: per frame the lower sole back to the floor (walk/run/attack/strike/hit/standing/fidget/roar), the
  lowest body point for the death; PL_Dead = the death's last pose held 1 s;
- only the PL_* clips kept (old Drudge/Carbine/Demon clips and the retarget `Standing` dropped), buffer compacted;
- Socket_Scythe under B_R_Hand: origin at the right grip, +Y along the haft toward the blade (through the left
  grip in PL_Standing at t = 0). Reports the left grip's distance to the haft line per clip and the impact times.
pl_finish.py"""
import json
import math

import numpy as np
from scipy.ndimage import gaussian_filter1d

from pl_common import WORK, add_clip, compact, glb_pose, idx, unit

FINGERS = ['Finger0', 'Finger01', 'Finger02', 'Finger0.001', 'Finger0.002', 'Finger1', 'Finger11', 'Finger12',
           'Finger2', 'Finger21', 'Finger22', 'Finger3', 'Finger31', 'Finger32', 'Finger4', 'Finger41', 'Finger42']
DONOR = {'PL_Standing': '2HandAxeIdle', 'PL_Walking': '2HandAxeWalkSlow', 'PL_Running': '2HandAxeRunForward',
         'PL_Attack': '2HandAxeAttack4', 'PL_Strike': '2HandAxeAttack1', 'PL_Hit': '2HandAxeGetHitF1',
         'PL_Death': '2HandAxeDeath1', 'PL_Fidget': '2HandAxeIdleAlert1', 'PL_Roar': '2HandAxeBoost1'}
FPS = 30
# shoulder flex (degrees, forward) of the right arm where the low-guard haft brushes the thighs (pl_haft_clear.py)
FLEX = {'PL_Walking': 14.0, 'PL_Fidget': 12.0, 'PL_Roar': 12.0}


def qmul(a, b):
    x1, y1, z1, w1 = a
    x2, y2, z2, w2 = b
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])


def qinv(q):
    return np.array([-q[0], -q[1], -q[2], q[3]])


def grip_point(W, ti, s):
    """The fist centre: the mean of the four finger bases and their first joints."""
    pts = []
    for f in '1234':
        pts.append(W[ti[f'B_{s}_Finger{f}'], :3, 3])
        pts.append(W[ti[f'B_{s}_Finger{f}1'], :3, 3])
    return np.mean(pts, axis=0)


def socket_frame(W, ti):
    """(origin, unit axis) of the haft through the right grip toward the left grip, as a matrix in the right hand's
    frame: returns (R_local 3x3, p_local 3)."""
    rg, lg = grip_point(W, ti, 'R'), grip_point(W, ti, 'L')
    hand = W[ti['B_R_Hand']]
    Rh = hand[:3, :3] / np.linalg.norm(hand[:3, :3], axis=0)
    y_local = unit(Rh.T @ (lg - rg))
    x_local = unit(np.array([1.0, 0, 0]) - y_local * y_local[0])
    z_local = np.cross(x_local, y_local)
    return np.stack([x_local, y_local, z_local], axis=1), (np.linalg.inv(hand) @ np.append(rg, 1))[:3]


def haft_line(W, ti, R_local, p_local):
    hand = W[ti['B_R_Hand']]
    Rh = hand[:3, :3] / np.linalg.norm(hand[:3, :3], axis=0)
    return (hand @ np.append(p_local, 1))[:3], unit(Rh @ R_local[:, 1])


def line_dist(p, o, a):
    v = p - o
    return float(np.linalg.norm(v - (v @ a) * a))


def rot3(W, i):
    return W[i, :3, :3] / np.linalg.norm(W[i, :3, :3], axis=0)


def left_ik(m, L, W, ti, delta):
    """Move the left wrist by `delta` (world) with a two-bone IK in the arm's own elbow plane; the hand keeps its world
    rotation. Returns the new locals of the upper arm, forearm and hand written into L."""
    from pl_common import rot_between
    ua, fa, ha = ti['B_L_UpperArm'], ti['B_L_Forearm'], ti['B_L_Hand']
    sh, el, wr = W[ua, :3, 3], W[fa, :3, 3], W[ha, :3, 3]
    l1, l2 = np.linalg.norm(el - sh), np.linalg.norm(wr - el)
    target = wr + delta
    d = target - sh
    dl = float(np.clip(np.linalg.norm(d), abs(l1 - l2) + 1e-4, (l1 + l2) * 0.999))
    dn = unit(d)
    pole = el - sh
    pole = unit(pole - (pole @ dn) * dn)
    a = (l1 * l1 + dl * dl - l2 * l2) / (2 * dl)
    h = math.sqrt(max(l1 * l1 - a * a, 0.0))
    el_new = sh + dn * a + pole * h
    R1 = rot_between(el - sh, el_new - sh)
    wr1 = sh + R1 @ (wr - sh)
    R2 = rot_between(wr1 - el_new, sh + dn * dl - el_new)
    Wn = W.copy()
    Wn[ua, :3, :3] = R1 @ W[ua, :3, :3]
    Wn[fa, :3, :3] = R2 @ R1 @ W[fa, :3, :3]
    Wn[fa, :3, 3] = el_new
    Wn[ha, :3, 3] = sh + dn * dl
    for n in (ua, fa, ha):
        p = m.parent[n]
        loc = np.linalg.inv(Wn[p]) @ Wn[n]
        sc = np.linalg.norm(loc[:3, :3], axis=0)
        trs = L.setdefault(n, [q.copy() for q in m.rest[n]])
        trs[1] = glb_pose.matrix_quaternion(loc[:3, :3] / sc)
    return float(np.linalg.norm(sh + dn * dl - target))


def axis_rot(axis, ang):
    from pl_common import rot_between  # noqa: F401
    k = unit(axis)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + math.sin(ang) * K + (1 - math.cos(ang)) * K @ K


def hand_rel(W, ti, s):
    f, h = ti[f'B_{s}_Forearm'], ti[f'B_{s}_Hand']
    Rf = rot3(W, f)
    return Rf, Rf.T @ rot3(W, h), unit(Rf.T @ (W[h, :3, 3] - W[f, :3, 3]))


def limit_twist(m, L, W, ti, base, limit_deg=85.0):
    """Soft-limit (tanh) each hand's twist about its forearm, relative to the idle (PL_Standing t = 0)."""
    worst = 0.0
    for s in 'LR':
        Rf, rel, axis = hand_rel(W, ti, s)
        d = rel @ base[s].T
        q = glb_pose.matrix_quaternion(d)
        tw = 2 * math.atan2(float(np.dot(q[:3], axis)), float(q[3]))
        tw = (tw + math.pi) % (2 * math.pi) - math.pi
        lim = math.radians(limit_deg)
        new = lim * math.tanh(tw / lim)
        worst = max(worst, abs(math.degrees(tw)))
        if abs(new - tw) < 1e-4:
            continue
        d2 = d @ axis_rot(axis, new - tw) if False else axis_rot(d @ axis, 0) @ d
        swing = d @ axis_rot(axis, -tw)
        rel_new = swing @ axis_rot(axis, new) @ base[s]
        h = ti[f'B_{s}_Hand']
        Wh = W[h].copy()
        Wh[:3, :3] = (Rf @ rel_new) * np.linalg.norm(W[h, :3, :3], axis=0)
        lh = np.linalg.inv(W[m.parent[h]]) @ Wh
        L.setdefault(h, [q_.copy() for q_ in m.rest[h]])[1] = glb_pose.matrix_quaternion(
            lh[:3, :3] / np.linalg.norm(lh[:3, :3], axis=0))
    return worst


def main():
    g = glb_pose.Glb(WORK / 'clips_raw.glb')
    m = glb_pose.Model(g)
    ti = idx(g)
    dg = glb_pose.Glb(WORK / 'donor_rest.glb')
    dm = glb_pose.Model(dg)
    di = idx(dg)
    joints = np.asarray(m.joints)
    prim = [p for p in m.primitives if p['skinned']][0]
    pi = m.primitives.index(prim)
    dom = joints[prim['joints'][np.arange(len(prim['joints'])), prim['weights'].argmax(axis=1)]]
    feet = {s: np.isin(dom, [ti[f'B_{s}_Foot'], ti[f'B_{s}_Toe0']]) for s in 'LR'}
    finger_nodes = [ti[f'B_{s}_{f}'] for s in 'LR' for f in FINGERS if f'B_{s}_{f}' in ti]
    anim_nodes = None
    new = {}

    def with_fingers(clip, dclip, t):
        L = m.sample(clip, t)
        dl = dm.sample(dclip, t)
        for n in finger_nodes:
            dn = di.get(g.json['nodes'][n]['name'])
            if dn is None or dn not in dl:
                continue
            change = qmul(qinv(dm.rest[dn][1]), dl[dn][1])
            L.setdefault(n, [p.copy() for p in m.rest[n]])[1] = qmul(m.rest[n][1], change)
        return L
    R_sock, p_sock = socket_frame(m.world(with_fingers('PL_Standing', '2HandAxeIdle', 0.0)), ti)
    dRs, dps = socket_frame(dm.world(dm.sample('2HandAxeIdle', 0.0)), di)
    W_idle = m.world(with_fingers('PL_Standing', '2HandAxeIdle', 0.0))
    base = {s_: hand_rel(W_idle, ti, s_)[1] for s_ in 'LR'}
    twist_report = {}
    ik_report = {}
    for clip, dclip in DONOR.items():
        ts = m.clip_times(clip)
        times = np.array(ts)
        an = g.json['animations'][m.clips[clip]]
        anim_nodes = sorted({c['target']['node'] for c in an['channels']})
        loc = {n: [[], [], []] for n in anim_nodes}
        lows = []
        for t in times:
            L = with_fingers(clip, dclip, t)
            W = m.world(L)
            if clip in FLEX:
                from pl_common import rot_between
                ua = ti['B_R_UpperArm']
                a = math.radians(-FLEX[clip])
                Rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
                Wn = W[ua].copy()
                Wn[:3, :3] = Rx @ Wn[:3, :3]
                lu = np.linalg.inv(W[m.parent[ua]]) @ Wn
                L.setdefault(ua, [q.copy() for q in m.rest[ua]])[1] = glb_pose.matrix_quaternion(
                    lu[:3, :3] / np.linalg.norm(lu[:3, :3], axis=0))
                W = m.world(L)
            # the left hand back onto the haft where the donor's left hand is on its own haft
            DW = dm.world(dm.sample(dclip, t))
            do, da = haft_line(DW, di, dRs, dps)
            dd = line_dist(grip_point(DW, di, 'L'), do, da) * 0.5476
            w = float(np.clip((0.12 - dd) / 0.08, 0.0, 1.0)) if clip in ('PL_Death', 'PL_Roar') else 1.0
            o, a = haft_line(W, ti, R_sock, p_sock)
            lgp = grip_point(W, ti, 'L')
            v = lgp - o
            off = (o + (v @ a) * a) - lgp
            if w > 0 and np.linalg.norm(off) > 1e-4:
                miss = left_ik(m, L, W, ti, off * w)
                W = m.world(L)
                ik_report.setdefault(clip, []).append((round(float(np.linalg.norm(off)), 3), round(w, 2), round(miss, 4)))
            worst = limit_twist(m, L, W, ti, base)
            W = m.world(L)
            twist_report[clip] = max(twist_report.get(clip, 0.0), round(worst, 1))
            p = m.skinned_positions(W)[pi][0]
            lows.append(min(p[feet['L'], 1].min(), p[feet['R'], 1].min()) if clip != 'PL_Death' else p[:, 1].min())
            for n in anim_nodes:
                trs = L.get(n, m.rest[n])
                for k in range(3):
                    loc[n][k].append(np.asarray(trs[k], float))
        lows = np.array(lows)
        shift = -lows
        if clip == 'PL_Running':
            shift = np.maximum(shift, 0.0)   # keep the run's flight phase; only lift a sole under the floor
        if clip != 'PL_Death':
            shift = gaussian_filter1d(shift, 0.8, mode='wrap' if clip in ('PL_Standing', 'PL_Walking', 'PL_Running',
                                                                           'PL_Fidget') else 'nearest')
        pel = ti['B_Pelvis']
        loc[pel][0] = [tr + np.array([0, sh, 0]) for tr, sh in zip(loc[pel][0], shift)]
        new[clip] = (times, {n: tuple(np.array(v) for v in loc[n]) for n in anim_nodes})
        print('SOLE', clip, 'shift min/max', round(float(shift.min()), 4), round(float(shift.max()), 4))
    print('TWIST before limit (deg vs idle)', twist_report)
    for c, v in ik_report.items():
        print('IK', c, 'max offset', max(x[0] for x in v), 'max miss', max(x[2] for x in v))
    t_dead, l_dead = new['PL_Death']
    new['PL_Dead'] = (np.array([0.0, 1.0]), {n: tuple(np.repeat(v[-1:], 2, 0) for v in l_dead[n]) for n in l_dead})
    g.json['animations'] = []
    for clip, (times, loc) in new.items():
        add_clip(g, clip, times, loc)
    # socket
    R, pos_local = R_sock, p_sock
    q = glb_pose.matrix_quaternion(R)
    nodes = g.json['nodes']
    nodes.append({'name': 'Socket_Scythe', 'translation': pos_local.tolist(), 'rotation': q.tolist()})
    nodes[ti['B_R_Hand']].setdefault('children', []).append(len(nodes) - 1)
    compact(g)
    g.write(WORK / 'hh_pitlord_body.glb')
    # report
    m = glb_pose.Model(g)
    ti = idx(g)
    sock = ti['Socket_Scythe']
    rest_world = m.world({i: m.rest[i] for i in range(len(m.rest))})
    height = None
    Ws = m.world(m.sample('PL_Standing', 0))
    pts = m.skinned_positions(Ws)[pi][0]
    height = float(pts[:, 1].max() - pts[:, 1].min())
    rep = {'socket': {'parent': 'B_R_Hand', 'translation': [round(v, 5) for v in pos_local],
                      'rotation_xyzw': [round(v, 5) for v in q]}, 'standing_height': round(height, 4), 'clips': {}}
    for clip in new:
        ts = m.clip_times(clip)
        T = np.arange(ts[0], ts[-1] + 1e-6, 1 / 48)
        d, tips, rg_path = [], [], []
        for t in T:
            W = m.world(m.sample(clip, t))
            S = W[sock]
            axis = unit(S[:3, 1])
            o = S[:3, 3]
            v = grip_point(W, ti, 'L') - o
            d.append(float(np.linalg.norm(v - (v @ axis) * axis)))
            tips.append(o + axis * 1.25 * height * 0.75)
            rg_path.append(o)
        d = np.array(d)
        tips = np.array(tips)
        r = {'len': round(ts[-1], 3), 'left_grip_to_haft_max': round(float(d.max()), 4),
             'p90': round(float(np.percentile(d, 90)), 4), 'max_pct_height': round(100 * float(d.max()) / height, 1)}
        if clip in ('PL_Attack', 'PL_Strike'):
            vel = np.gradient(tips, 1 / 48, axis=0)
            speed = np.linalg.norm(vel, axis=1)
            if clip == 'PL_Attack':
                # blade crossing the front centre line (x = 0, in front) at speed
                front = (tips[:, 2] > tips[0, 2]) & (speed > 0.5 * speed.max())
                cross = [i for i in range(1, len(T)) if front[i] and np.sign(tips[i, 0]) != np.sign(tips[i - 1, 0])]
                k = cross[0] if cross else int(np.argmax(speed))
            else:
                ahead = tips[:, 2] > tips[0, 2]
                k = int(np.argmin(np.where(ahead, tips[:, 1], 1e9)))
            r['impact'] = round(float(T[k]), 3)
            r['blade_at_impact'] = tips[k].round(3).tolist()
            r['peak_speed_t'] = round(float(T[int(np.argmax(speed))]), 3)
        rep['clips'][clip] = r
    (WORK / 'finish_report.json').write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))


if __name__ == '__main__':
    main()
