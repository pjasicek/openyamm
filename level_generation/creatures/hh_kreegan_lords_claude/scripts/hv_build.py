#!/usr/bin/env python3
"""Sin-Harvester body: the installed Kreegan body (hh_drudge.glb) with a second, smaller arm pair on the ribcage sides,
HV_* clips built from the body's own accepted clips, and sockets for the blades, grafts and spell release.

    hv_build.py [--set '{"key": value}'] [--out <glb>]

The lower arms copy every LOD's own arm triangles (dominant arm-chain weight, cut 'cut' model units below the shoulder
joint along the upper arm), turned onto 'dir', scaled by 'scale' about 'pivot' (left side; the right is mirrored) and
capped at the cut. New bones B_<s>_Arm2_* (parent B_Spine1) carry them; their inverse binds are the copied bones'
binds times G^-1. Clips: the lower arms take the same-side main arm's local rotation change (damped, optionally late)
on top of fixed offsets (elbow bend, wrist), the fingers the Carbine_Standing grip.
"""
import argparse
import json
from pathlib import Path

import numpy as np

import hv_glb as H
from hv_glb import glb_pose, qmul, qinv, qaxis, qpow

PROJECT = Path(__file__).resolve().parents[1]
SRC = H.REPO / 'assets_source/worlds/hesper/models/hh_drudge.glb'
OUT = PROJECT / 'work/body/hh_harvester_body.glb'

P = {
    'scale': 0.85,
    'cut': 0.10,                 # model units along the old upper arm below the shoulder joint
    'pivot': [0.11, 1.28, 0.25],  # new left shoulder joint (rest), inside the ribcage side
    'dir': [0.3, -1.0, 0.75],   # new left upper-arm direction at bind
    'roll': 0.0,                 # degrees about the new upper-arm direction
    'elbow': 15.0,               # forearm bend toward the front (degrees, world, at bind)
    'elbow_in': -35.0,             # extra turn of the bend axis toward the body
    'wrist': [0.0, 0.0, 0.0],    # hand offset (world degrees about x, y, z at bind)
    'wrist_up': 35.0,            # hand cocked back up about the elbow axis (degrees)
    'blade_cross': 0.5,
    'limp_dir': [0.55, -1.0, 0.0],  # lower upper-arm direction (body frame) when dead         # 1: blade square to the knuckle line; less: tilted toward blade_dir
    'attack_l_gains': [0.95, 0.95, 0.7],  # the off-side lower arm follows its main arm closely in the claw
    'attack_lag': 0.0,           # seconds the blade arm trails the claw
    'cast_back': 0.0,            # degrees the lower upper arms swing back during the cast
    'cast_out': 25.0,            # and out to the side
    'cast_unbend': 40.0,         # and straighten the elbow (hands down beside the thighs)
    'cast_dir': [0.5, -1.0, -0.25],  # lower upper-arm direction (body frame) held through the cast
    'cast_elbow': 20.0,          # its elbow bend
    'cast_mid_dir': [0.32, -1.0, -0.05],  # the waypoint between
    'cast_in': 0.08, 'cast_out_s': 0.001,  # seconds to sweep there and back
    'k_upper': 0.45, 'k_fore': 0.5, 'k_hand': 0.4,
    'blade_dir': [0.25, -1.0, 0.5],  # world direction of the blade (hilt -> tip) in HV_Standing, left side
}

CLIPS = [
    # name, source, lower-arm mode, lag seconds, gains (upper, fore, hand) or None for the defaults
    ('HV_Standing', 'Demon_Standing', 'copy', 0.0, None),
    ('HV_Walking', 'Demon_Walking', 'copy', 0.08, (0.6, 0.6, 0.5)),
    ('HV_Attack', 'Drudge_MM9_Claw', 'attack', 0.0, (0.6, 0.8, 0.6)),
    ('HV_Cast', 'Demon_Cast_FireBolt', 'hold', 0.0, None),
    ('HV_Hit', 'Demon_Hit', 'copy', 0.03, None),
    ('HV_Death', 'Drudge_Death', 'death', 0.06, (0.5, 0.5, 0.5)),
    ('HV_Dead', 'Drudge_Dead', 'dead', 0.0, (0.5, 0.5, 0.5)),
    ('HV_Fidget', 'Demon_Fidget', 'copy', 0.05, None),
]
EXCLUDE = {'Rifle', 'RifleGlow', 'Socket_Muzzle'}


def mirror_x(v):
    return np.array([-v[0], v[1], v[2]], float)


def build(params, out):
    g = glb_pose.Glb(SRC)
    m = glb_pose.Model(g)
    d = g.json
    nodes = d['nodes']
    idx = {n.get('name'): i for i, n in enumerate(nodes)}
    W0 = m.world({})
    skin = d['skins'][0]
    joints = list(skin['joints'])
    jpos = {j: k for k, j in enumerate(joints)}
    ibm = m.inverse_binds.copy()
    spine1 = idx['B_Spine1']
    k_spine1 = jpos[spine1]
    report = {'params': params}

    def chain(i):
        out = [i]
        for c in nodes[i].get('children', []):
            if nodes[c].get('name') not in EXCLUDE:
                out += chain(c)
        return out

    side_info = {}
    new_ibm = []
    for s in 'LR':
        old_up = idx[f'B_{s}_UpperArm']
        old_fore = idx[f'B_{s}_Forearm']
        mir = (lambda v: np.asarray(v, float)) if s == 'L' else mirror_x
        p_old = W0[old_up][:3, 3]
        u0 = W0[old_fore][:3, 3] - p_old
        u0 /= np.linalg.norm(u0)
        u1 = mir(params['dir'])
        u1 /= np.linalg.norm(u1)
        R = H.rot_between(u0, u1)
        roll = params['roll'] * (1 if s == 'L' else -1)
        R = glb_pose.quaternion_matrix(qaxis(u1, roll)) @ R
        G = np.eye(4)
        G[:3, :3] = R * params['scale']
        G[:3, 3] = mir(params['pivot']) - G[:3, :3] @ p_old
        old_chain = chain(old_up)
        new_index = {}
        for i in old_chain:
            name = nodes[i]['name']
            node = {k: v for k, v in nodes[i].items() if k in ('translation', 'rotation', 'scale')}
            node['name'] = name.replace(f'B_{s}_', f'B_{s}_Arm2_', 1)
            nodes.append(node)
            new_index[i] = len(nodes) - 1
        for i in old_chain:
            kids = [new_index[c] for c in nodes[i].get('children', []) if c in new_index]
            if kids:
                nodes[new_index[i]]['children'] = kids
        t, q, sc = H.decompose(np.linalg.inv(W0[spine1]) @ G @ W0[old_up])
        nodes[new_index[old_up]].update(translation=t.tolist(), rotation=q.tolist(), scale=sc.tolist())
        nodes[spine1].setdefault('children', []).append(new_index[old_up])
        joint_map = {}
        for i in old_chain:
            if i in jpos:
                joints.append(new_index[i])
                new_ibm.append(ibm[jpos[i]] @ np.linalg.inv(G))
                joint_map[jpos[i]] = len(joints) - 1
        side_info[s] = dict(G=G, R=R, p_old=p_old, u0=u0, u1=u1, chain=old_chain, new=new_index, jmap=joint_map)
    skin['joints'] = joints
    all_ibm = np.concatenate([ibm, np.array(new_ibm)])
    skin['inverseBindMatrices'] = H.append_typed(g, all_ibm.transpose(0, 2, 1).reshape(-1, 16), 'MAT4', 5126)

    # --- geometry: every primitive of every mesh (LODs and shadow LODs) ---
    tri_report = []
    for mesh in d['meshes']:
        before = after = 0
        for prim in mesh['primitives']:
            a = prim['attributes']
            data = {k: H.raw_accessor(g, v) for k, v in a.items()}
            ctypes = {k: d['accessors'][v]['componentType'] for k, v in a.items()}
            kinds = {k: d['accessors'][v]['type'] for k, v in a.items()}
            tris = H.raw_accessor(g, prim['indices']).reshape(-1, 3).astype(np.int64)
            before += len(tris)
            sets = [k[-1] for k in a if k.startswith('JOINTS_')]
            add = {k: [] for k in data}
            add_tris = []
            base = len(data['POSITION'])
            for s in 'LR':
                info = side_info[s]
                chain_k = np.array(sorted(info['jmap']))
                arm = sum((data[f'WEIGHTS_{n}'] * np.isin(data[f'JOINTS_{n}'], chain_k)).sum(1) for n in sets)
                pos = data['POSITION'].astype(np.float64)
                tval = (pos - info['p_old']) @ info['u0']
                ok = (arm >= 0.5) & (tval >= params['cut'])
                sel = tris[ok[tris].all(1)]
                if not len(sel):
                    continue
                verts = np.unique(sel)
                remap = -np.ones(len(pos), np.int64)
                remap[verts] = np.arange(len(verts)) + base + sum(len(v) for v in add['POSITION'])
                newpos = (np.c_[pos[verts], np.ones(len(verts))] @ info['G'].T)[:, :3]
                cols = {}
                cols['POSITION'] = newpos
                if 'NORMAL' in data:
                    nn = data['NORMAL'][verts] @ info['R'].T
                    cols['NORMAL'] = nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-12)
                for k in data:
                    if k in ('POSITION', 'NORMAL'):
                        continue
                    if k.startswith('JOINTS_'):
                        jj = data[k][verts].astype(np.int64)
                        mapped = np.full_like(jj, k_spine1)
                        for old_k, new_k in info['jmap'].items():
                            mapped[jj == old_k] = new_k
                        cols[k] = mapped
                    else:
                        cols[k] = data[k][verts]
                new_tris = remap[sel]
                # cap the cut ring(s): boundary loops of the copy lying at the cut
                key = np.round(newpos, 5)
                _, weld = np.unique(key, axis=0, return_inverse=True)
                weld = weld.ravel()
                local = new_tris - new_tris.min() if False else None  # noqa: F841
                first = int(remap[verts].min())
                wt = weld[new_tris - first]
                edges = np.concatenate([wt[:, [0, 1]], wt[:, [1, 2]], wt[:, [2, 0]]])
                und = np.sort(edges, axis=1)
                ue, cnt = np.unique(und, axis=0, return_counts=True)
                boundary = {tuple(e) for e, c in zip(ue, cnt) if c == 1}
                directed = [tuple(e) for e in edges if tuple(sorted(e)) in boundary]
                nxt = {}
                for a_, b_ in directed:
                    nxt.setdefault(a_, b_)
                rep = {}
                for vi, w in enumerate(weld):
                    rep.setdefault(w, vi)
                tv_new = (newpos - info['G'][:3, 3]) @ info['u1'] / params['scale']
                seen = set()
                caps = 0
                for start in list(nxt):
                    if start in seen:
                        continue
                    loop = [start]
                    seen.add(start)
                    cur = nxt.get(start)
                    while cur is not None and cur not in seen:
                        loop.append(cur)
                        seen.add(cur)
                        cur = nxt.get(cur)
                    if cur != start or len(loop) < 3:
                        continue
                    lv = [rep[w] for w in loop]
                    if abs(np.mean(tv_new[lv]) - params['cut']) > 0.06:
                        continue
                    centre = newpos[lv].mean(0)
                    ci = len(newpos)
                    newpos = np.vstack([newpos, centre])
                    nearest = lv[int(np.argmin(np.linalg.norm(newpos[lv] - centre, axis=1)))]
                    for k in cols:
                        if k == 'POSITION':
                            continue
                        val = cols[k][nearest].copy()
                        if k == 'NORMAL':
                            val = -info['u1']
                        cols[k] = np.vstack([cols[k], val[None]])
                    cols['POSITION'] = newpos
                    for i0, i1 in zip(lv, lv[1:] + lv[:1]):
                        # boundary edge i0->i1 runs the same way as in its triangle: the cap runs it reversed
                        add_tris.append([first + i1, first + i0, first + ci])
                    caps += 1
                for k in cols:
                    add[k].append(cols[k])
                add_tris.append(new_tris)
                report.setdefault('caps', []).append((mesh['name'], s, caps, len(sel)))
            if not add['POSITION']:
                after += len(tris)
                continue
            extra_tris = np.concatenate([np.asarray(t, np.int64).reshape(-1, 3) for t in add_tris])
            all_tris = np.concatenate([tris, extra_tris])
            after += len(all_tris)
            for k in data:
                merged = np.concatenate([data[k]] + [np.asarray(c).reshape(-1, data[k].shape[1]) for c in add[k]])
                a[k] = H.append_typed(g, merged, kinds[k], ctypes[k])
            ctype = d['accessors'][prim['indices']]['componentType']
            if all_tris.max() > 65535:
                ctype = 5125
            prim['indices'] = H.append_typed(g, all_tris.reshape(-1, 1), 'SCALAR', ctype)
        tri_report.append((mesh['name'], before, after))
    report['triangles'] = tri_report

    # --- sockets ---
    W1 = glb_pose.Model(g).world({})
    def add_socket(name, parent, world_pos, y_dir, z_hint):
        y = np.asarray(y_dir, float)
        y /= np.linalg.norm(y)
        z = np.asarray(z_hint, float) - y * float(np.dot(z_hint, y))
        z /= np.linalg.norm(z)
        x = np.cross(y, z)
        M = np.eye(4)
        M[:3, :3] = np.c_[x, y, z]
        M[:3, 3] = world_pos
        t, q, _ = H.decompose(np.linalg.inv(W1[parent]) @ M)
        nodes.append({'name': name, 'translation': t.tolist(), 'rotation': q.tolist()})
        nodes[parent].setdefault('children', []).append(len(nodes) - 1)
        return len(nodes) - 1

    model0 = glb_pose.Model(g)
    prim0 = model0.primitives[0]
    pos0 = prim0['positions']
    dom = prim0['joints'][np.arange(len(pos0)), prim0['weights'].argmax(1)]
    jn = [nodes[j]['name'] for j in joints]
    torso = [k for k, n in enumerate(jn) if n in ('B_Spine2', 'Bone_024', 'B_Spine1')]
    tmask = np.isin(dom, torso)
    spine2 = idx['B_Spine2']
    ys = W1[spine2][1, 3]
    band = tmask & (np.abs(pos0[:, 0]) < 0.04) & (np.abs(pos0[:, 1] - (ys - 0.04)) < 0.04)
    front = pos0[band][np.argmax(pos0[band][:, 2])]
    band = tmask & (np.abs(pos0[:, 0]) < 0.04) & (np.abs(pos0[:, 1] - (ys + 0.0)) < 0.04)
    back = pos0[band][np.argmin(pos0[band][:, 2])]
    sockets = {}
    sockets['Socket_Graft1'] = add_socket('Socket_Graft1', spine2, front, [0, 0, 1], [0, 1, 0])
    sockets['Socket_Graft2'] = add_socket('Socket_Graft2', spine2, back, [0, 0, -1], [0, 1, 0])
    for s, side in (('L', 'Left'), ('R', 'Right')):
        hand = idx[f'B_{s}_Hand']
        hv = np.isin(dom, [k for k, n in enumerate(jn) if n == f'B_{s}_Hand'])
        hp = W1[hand][:3, 3]
        fingers = np.mean([W1[idx[f'B_{s}_Finger{f}']][:3, 3] for f in (1, 2, 3, 4)], axis=0)
        across = W1[idx[f'B_{s}_Finger1']][:3, 3] - W1[idx[f'B_{s}_Finger3']][:3, 3]
        hdir = fingers - hp
        normal = np.cross(hdir, across) * (1 if s == 'L' else -1)
        normal /= np.linalg.norm(normal)
        centre = hp + 0.6 * hdir
        # palm surface: hand vertices nearest the line through the centre along the palm normal, on the palm side
        pv = pos0[hv]
        rel = pv - centre
        side_pts = pv[(rel @ normal) > 0]
        if len(side_pts):
            off = (side_pts - centre) @ normal
            near = np.linalg.norm(rel[(rel @ normal) > 0] - np.outer(off, normal), axis=1) < 0.03
            surf = centre + normal * (float(np.median(off[near])) if near.any() else 0.02)
        else:
            surf = centre + normal * 0.02
        sockets[f'Socket_Palm_{s}'] = add_socket(f'Socket_Palm_{s}', hand, surf, normal, hdir)
        report[f'palm_{s}_normal'] = normal.round(3).tolist()
    report['graft1'] = front.round(3).tolist()
    report['graft2'] = back.round(3).tolist()

    # --- clips ---
    anims = {a['name']: a for a in d['animations']}
    carbine = m.sample('Carbine_Standing', 0.0)
    for s in 'LR':
        info = side_info[s]
        # bind world rotations of the new bones (for world-frame offsets)
        Wb = glb_pose.Model(g).world({})
        new_up = info['new'][idx[f'B_{s}_UpperArm']]
        new_fore = info['new'][idx[f'B_{s}_Forearm']]
        new_hand = info['new'][idx[f'B_{s}_Hand']]
        fwd = np.array([0, 0, 1.0])
        axis = np.cross(info['u1'], fwd)
        axis /= np.linalg.norm(axis)
        inward = np.array([-1.0 if s == 'L' else 1.0, 0, 0])
        axis = glb_pose.quaternion_matrix(qaxis(info['u1'], params['elbow_in'] * (1 if s == 'L' else -1))) @ axis
        info['elbow_axis'] = axis
        def local_off(node, R_world):
            Rb = Wb[node][:3, :3] / np.linalg.norm(Wb[node][:3, 0])
            return glb_pose.matrix_quaternion(Rb.T @ R_world @ Rb)
        info['off'] = {
            new_fore: local_off(new_fore, glb_pose.quaternion_matrix(qaxis(axis, params['elbow']))),
            new_hand: local_off(new_hand, glb_pose.quaternion_matrix(qmul(qaxis(axis, -params['wrist_up']),
                qmul(qmul(qaxis([1, 0, 0], params['wrist'][0]), qaxis([0, 1, 0], params['wrist'][1] *
                     (1 if s == 'L' else -1))), qaxis([0, 0, 1], params['wrist'][2] * (1 if s == 'L' else -1)))))),
        }
        limp = np.asarray(params['limp_dir'], float) * np.array([1 if s == 'L' else -1, 1, 1])
        info['limp'] = local_off(new_up, H.rot_between(info['u1'], limp))
        castd = np.asarray(params['cast_dir'], float) * np.array([1 if s == 'L' else -1, 1, 1])
        info['cast'] = local_off(new_up, H.rot_between(info['u1'], castd))
        midd = np.asarray(params['cast_mid_dir'], float) * np.array([1 if s == 'L' else -1, 1, 1])
        info['cast_mid'] = local_off(new_up, H.rot_between(info['u1'], midd))
        info['cast_fore'] = local_off(new_fore, glb_pose.quaternion_matrix(qaxis(axis, params['cast_elbow'])))
        del inward

    rest_q = {i: np.array(nodes[i].get('rotation', [0, 0, 0, 1.0])) for i in range(len(nodes))}

    def lower_rot(old, new, local_main, gains, s, hold_local=None):
        name = nodes[old]['name']
        info = side_info[s]
        if 'Finger' in name:
            return np.asarray(carbine.get(old, m.rest[old])[1], float)
        if hold_local is not None:
            return hold_local
        k = gains[0] if 'UpperArm' in name else gains[1] if 'Forearm' in name else gains[2] if 'Hand' in name \
            else 0.5
        if hold is None:
            # HV_Standing: the bind pose, the main arm's change from its bind (damped) and the fixed offsets
            delta = qmul(qinv(m.rest[old][1]), local_main)
            q = qmul(rest_q[new], qpow(delta, k))
            if new in info['off']:
                q = qmul(q, info['off'][new])
        else:
            # every other clip: the standing pose and the main arm's change from its own standing pose (damped), so
            # each clip starts where HV_Standing is and the lower arms move as the main arms do
            delta = qmul(qinv(standing0.get(old, m.rest[old])[1]), local_main)
            q = qmul(hold[new], qpow(delta, k))
        return q / np.linalg.norm(q)

    new_anims = []
    hold = None
    standing0 = m.sample('Demon_Standing', 0.0)
    cast_back = {}
    for s in 'LR':
        info = side_info[s]
        Wb = glb_pose.Model(g).world({})
        nu = info['new'][idx[f'B_{s}_UpperArm']]
        Rb = Wb[nu][:3, :3] / np.linalg.norm(Wb[nu][:3, 0])
        cast_back[nu] = glb_pose.matrix_quaternion(Rb.T @ glb_pose.quaternion_matrix(
            qmul(qaxis([0, 0, 1], params['cast_out'] * (1 if s == 'L' else -1)),
                 qaxis([1, 0, 0], params['cast_back']))) @ Rb)
        nf = info['new'][idx[f'B_{s}_Forearm']]
        Rf = Wb[nf][:3, :3] / np.linalg.norm(Wb[nf][:3, 0])
        cast_back[nf] = glb_pose.matrix_quaternion(Rf.T @ glb_pose.quaternion_matrix(
            qaxis(info['elbow_axis'], -params['cast_unbend'])) @ Rf)
    for name, src, mode, lag, gains in CLIPS:
        gains = gains or (params['k_upper'], params['k_fore'], params['k_hand'])
        if mode == 'attack':
            lag = params['attack_lag']
        a = json.loads(json.dumps(anims[src]))
        a['name'] = name
        times = np.array(m.clip_times(src))
        length = times[-1]
        loop = name in ('HV_Walking', 'HV_Standing', 'HV_Fidget')
        tin = H.append_typed(g, times.reshape(-1, 1), 'SCALAR', 5126)
        const_in = H.append_typed(g, np.array([[0.0]]), 'SCALAR', 5126)
        rot = {}
        for ti, t in enumerate(times):
            tl = t - lag
            tl = (tl % length) if (loop and length > 0) else max(tl, 0.0)
            pose_lagged = m.sample(src, tl)
            pose_now = m.sample(src, t)
            for s in 'LR':
                info = side_info[s]
                pose = pose_now if (mode == 'attack' and s == 'L') else pose_lagged
                for old, new in info['new'].items():
                    local_main = pose.get(old, m.rest[old])[1]
                    holding = mode == 'hold'
                    h = hold[new] if (holding and hold is not None and 'Finger' not in nodes[old]['name']) \
                        else None
                    side_gains = gains if (mode != 'attack' or s == 'R') else tuple(params['attack_l_gains'])
                    q = lower_rot(old, new, local_main, side_gains, s, h)
                    if mode in ('death', 'dead') and 'Finger' not in nodes[old]['name']:
                        # ease the lower arms limp (straight, along the sides of the body) as the body goes down
                        u = 1.0 if mode == 'dead' else float(np.clip((t - 0.25) / 1.2, 0, 1))
                        u = u * u * (3 - 2 * u)
                        limp_q = qmul(rest_q[new], info['limp']) if new == info['new'][idx[f'B_{s}_UpperArm']] \
                            else rest_q[new]
                        q = glb_pose.slerp(q / np.linalg.norm(q), limp_q / np.linalg.norm(limp_q), u)
                    if name == 'HV_Cast' and 'Finger' not in nodes[old]['name']:
                        # the cast: the lower arms sweep down, out and back, clear of the main hands' rising path,
                        # and return for the release
                        u = float(np.clip(min(t / params['cast_in'], (length - t) / params['cast_out_s']), 0, 1))
                        u = u * u * (3 - 2 * u)
                        if new == info['new'][idx[f'B_{s}_UpperArm']]:
                            target = qmul(rest_q[new], info['cast'])
                            mid = qmul(rest_q[new], info['cast_mid'])
                            # two legs: back along the flank first, then out (the main hands hang at the sides)
                            mid = mid / np.linalg.norm(mid)
                            q = q / np.linalg.norm(q)
                            target = target / np.linalg.norm(target)
                            q = glb_pose.slerp(q, mid, min(1.0, 2 * u)) if u < 0.5 else \
                                glb_pose.slerp(mid, target, 2 * u - 1)
                            rot.setdefault(new, []).append(q)
                            continue
                        elif new == info['new'][idx[f'B_{s}_Forearm']]:
                            target = qmul(rest_q[new], info['cast_fore'])
                        elif new == info['new'][idx[f'B_{s}_Hand']]:
                            target = qmul(rest_q[new], info['off'][new])
                        else:
                            target = rest_q[new]
                        q = glb_pose.slerp(q / np.linalg.norm(q), target / np.linalg.norm(target), u)
                    rot.setdefault(new, []).append(q)
        for new, qs in rot.items():
            qs = np.array(qs)
            for i in range(1, len(qs)):
                if qs[i] @ qs[i - 1] < 0:
                    qs[i] = -qs[i]
            out_q = H.append_typed(g, qs, 'VEC4', 5126)
            a['samplers'].append({'input': tin, 'output': out_q, 'interpolation': 'LINEAR'})
            a['channels'].append({'sampler': len(a['samplers']) - 1, 'target': {'node': new, 'path': 'rotation'}})
            for path, value in (('translation', nodes[new].get('translation', [0, 0, 0])),
                                ('scale', nodes[new].get('scale', [1, 1, 1]))):
                out_c = H.append_typed(g, np.array([value]), 'VEC3', 5126)
                a['samplers'].append({'input': const_in, 'output': out_c, 'interpolation': 'STEP'})
                a['channels'].append({'sampler': len(a['samplers']) - 1, 'target': {'node': new, 'path': path}})
        if name == 'HV_Standing':
            hold = {new: qs[0] for new, qs in rot.items()}
            hold = {new: np.array(rot[new][0]) for new in rot}
        new_anims.append(a)
    d['animations'] = new_anims
    # blade sockets: grip centre of the lower fist (the Trooper's Rifle grip offset in the hand, mirrored for the
    # left), +Y the blade from hilt to tip: params['blade_dir'] in HV_Standing, made to cross the palm (orthogonal to
    # the finger direction); +Z the edge, as far down as it can face.
    m2 = glb_pose.Model(g)
    Ws = m2.world(m2.sample('HV_Standing', 0.0))
    rifle = np.array(nodes[idx['Rifle']]['translation'], float)
    for s in 'LR':
        info = side_info[s]
        hand = info['new'][idx[f'B_{s}_Hand']]
        f1 = info['new'][idx[f'B_{s}_Finger2']]
        grip_local = rifle * np.array([1, 1, -1 if s == 'L' else 1])
        centre = (Ws[hand] @ np.r_[grip_local, 1])[:3]
        fdir = Ws[f1][:3, 3] - Ws[hand][:3, 3]
        fdir /= np.linalg.norm(fdir)
        want = (np.asarray(params['blade_dir'], float) * np.array([1 if s == 'L' else -1, 1, 1]))
        want /= np.linalg.norm(want)
        y = want - fdir * float(want @ fdir) * params.get('blade_cross', 1.0)
        y /= np.linalg.norm(y)
        z = np.array([0, -1.0, 0.35]) - y * float(np.array([0, -1.0, 0.35]) @ y)
        z /= np.linalg.norm(z)
        x = np.cross(y, z)
        M = np.eye(4)
        M[:3, :3] = np.c_[x, y, z]
        M[:3, 3] = centre
        t, q, _ = H.decompose(np.linalg.inv(Ws[hand]) @ M)
        sc = 1.0 / np.linalg.norm(Ws[hand][:3, 0])
        nodes.append({'name': f'Socket_Blade_{s}', 'translation': t.tolist(), 'rotation': q.tolist(),
                      'scale': [sc, sc, sc]})
        nodes[hand].setdefault('children', []).append(len(nodes) - 1)
        report[f'blade_{s}_angle_to_fingers'] = float(np.degrees(np.arccos(abs(y @ fdir))))
    H.compact(g)
    g.write(out)
    report['sockets'] = sockets
    report['joints'] = len(joints)
    report['clips'] = [(a['name'], float(max(H.raw_accessor(g, s['input']).max() for s in a['samplers'])))
                       for a in d['animations']]
    return report


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--set', default='{}')
    ap.add_argument('--out', default=str(OUT))
    args = ap.parse_args()
    params = dict(P)
    params.update(json.loads(args.set))
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    rep = build(params, args.out)
    Path(args.out).with_suffix('.report.json').write_text(json.dumps(rep, indent=1, default=str))
    print(json.dumps({k: rep[k] for k in ('triangles', 'clips', 'joints')}, default=str))
