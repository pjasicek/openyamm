#!/usr/bin/env python3
"""Crescent clearance on the runtime GLB's clips (trace_wings.py: arms through the lower horns in Running and Death,
the head thrown back into the plate in Death). The fan is rigid on Socket_Back, its attachment GLB in that joint's
space; a posed vertex X is taken into the fan's rest frame by inverse(W_socket * inverse(IBM_socket)) and is through
the fan when it lies behind the plate's front face inside the outline (contour.json, wings_v1_info.json).

For every key of every clip (Dead skipped: one key, measured clear), each group (left arm, right arm, head) is tested;
where its deepest vertex is deeper than TOL, the group's driver joint (LeftArm, RightArm, neck) is rotated about its
own pivot so that point moves forward along the fan's front normal: axis = (point - pivot) x normal, angle =
(depth + MARGIN) / lever, up to ITER steps per key. The correction is eased over the neighbouring keys (largest
neighbour times 1, 0.75, 0.4, 0.15; never averaging opposite corrections), capped at MAX_DEG, loop clips closed, and
written into the joint's rotation channel: local' = Wparent^-1 * R * Wparent * local. Other channels are unchanged
(mm9_peasantf5_claude/scripts/arm_clear.py's method with the fan as the obstacle).
Usage: fan_clear.py <in glb> <out glb> <contour json> <wings info json> [--tol 0.003] [--margin 0.015] [--max-deg 35]"""
import argparse, json, sys
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, quaternion_matrix, matrix_quaternion

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('dst'); ap.add_argument('contour'); ap.add_argument('info')
ap.add_argument('--tol', type=float, default=0.003)
ap.add_argument('--margin', type=float, default=0.015)
ap.add_argument('--max-deg', type=float, default=35.0)
ap.add_argument('--iter', type=int, default=6)
ap.add_argument('--skip', default='Dead')
ap.add_argument('--loops', default='Standing,Walking,Running,Jog')
ap.add_argument('--falloff', default='1,0.75,0.4,0.15', help='correction carried to keys 0, 1, 2, ... away')
ap.add_argument('--sigma', type=float, default=1.5, help='Gaussian smoothing of the correction, in keys (0: off)')
ap.add_argument('--report-only', action='store_true')
ap.add_argument('--headdress', help="also test the tier C headpiece from a capped version of the same model")
o = ap.parse_args()

C = json.load(open(o.contour)); I = json.load(open(o.info))
x0b, y0b, x1b, y1b = C['bbox']
xc = 0.5 * (x0b + x1b); k = I['m_per_px']
loop = np.array(C['loops'][0]['points'], float)
LX = I['socket'][0] + (loop[:, 0] - xc) * k          # Blender x = glTF x
LY = I['z_top'] - (loop[:, 1] - y0b) * k               # Blender z = glTF y
LX2, LY2 = np.roll(LX, -1), np.roll(LY, -1)
FRONT = -I['y_front']                                  # Blender y = -glTF z: the front face at glTF z = -y_front


def inside(px, py):
    cond = (LY[None] > py[:, None]) != (LY2[None] > py[:, None])
    d = np.where(LY2 - LY == 0, 1e-12, LY2 - LY)
    xs = LX[None] + (py[:, None] - LY[None]) * (LX2 - LX)[None] / d[None]
    return (np.sum(cond & (px[:, None] < xs), 1) % 2) == 1


glb = Glb(Path(o.src)); model = Model(glb)
names = [n.get('name') for n in glb.json['nodes']]
idx = {n: i for i, n in enumerate(names)}
jn = [names[j] for j in model.joints]
SB = model.joints.index(idx['Socket_Back'])
pr = model.primitives[0]
dom = np.array([jn[pr['joints'][v][np.argmax(pr['weights'][v])]] for v in range(len(pr['positions']))])
GROUPS = {
    'left_arm': (np.where(np.isin(dom, ['LeftArm', 'LeftForeArm', 'LeftHand']))[0], 'LeftArm'),
    'right_arm': (np.where(np.isin(dom, ['RightArm', 'RightForeArm', 'RightHand']))[0], 'RightArm'),
    'head': (np.where(np.isin(dom, ['Head', 'headfront', 'head_end', 'neck']))[0], 'neck'),
}
if o.headdress:
    cap_model = Model(Glb(Path(o.headdress)))
    cap = cap_model.primitives[-1]
    head = model.joints.index(idx['Head'])
    assert np.all(cap['joints'][:, 0] == head) and np.allclose(cap['weights'][:, 0], 1)
    cap_points = np.unique(cap['positions'], axis=0)
    verts, driver = GROUPS['head']
    GROUPS['head'] = (np.r_[verts, len(dom) + np.arange(len(cap_points))], driver)


def skin(w):
    body = model.skinned_positions(w)[0][0]
    if not o.headdress:
        return body
    M = w[idx['Head']] @ model.inverse_binds[head]
    return np.vstack([body, cap_points @ M[:3, :3].T + M[:3, 3]])


def fan_matrix(w):
    return w[idx['Socket_Back']] @ model.inverse_binds[SB]


def deepest(X, verts, w):
    M = fan_matrix(w)
    Mi = np.linalg.inv(M)
    R = X[verts] @ Mi[:3, :3].T + Mi[:3, 3]
    behind = (R[:, 2] < FRONT) & (R[:, 2] > FRONT - 0.35)
    if not behind.any():
        return 0.0, None, None
    cand = np.where(behind)[0]
    ins = inside(R[cand, 0], R[cand, 1])
    if not ins.any():
        return 0.0, None, None
    cand = cand[ins]
    depth = FRONT - R[cand, 2]
    j = int(np.argmax(depth))
    n = M[:3, :3] @ np.array([0.0, 0.0, 1.0]); n /= np.linalg.norm(n)
    return float(depth[j]), X[verts[cand[j]]], n


def rotvec_matrix(r):
    a = np.linalg.norm(r)
    if a < 1e-12:
        return np.eye(3)
    kk = r / a; K = np.array([[0, -kk[2], kk[1]], [kk[2], 0, -kk[0]], [-kk[1], kk[0], 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


def matrix_rotvec(R):
    a = np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))
    if a < 1e-9:
        return np.zeros(3)
    v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (2 * np.sin(a))
    return v * a


rep = {}
for ai, an in enumerate(glb.json['animations']):
    clip = an['name']
    if clip in o.skip.split(','):
        continue
    ch = {names[c['target']['node']]: c['sampler'] for c in an['channels'] if c['target']['path'] == 'rotation'}
    times = np.array(model.clip_times(clip))         # every key of the clip (static channels keep two keys)
    corr = {g: [] for g in GROUPS}
    before = {g: [0.0, None] for g in GROUPS}
    for t in times:
        local = model.sample(clip, float(t))
        for g, (verts, joint) in GROUPS.items():
            ui = idx[joint]
            Rc = np.eye(3)
            base_q = local[ui][1].copy()
            for it in range(o.iter):
                w = model.world(local)
                dep, p, nrm = deepest(skin(w), verts, w)
                if it == 0 and dep > before[g][0]:
                    before[g] = [dep, float(t)]
                if dep < o.tol or o.report_only:
                    break
                piv = w[ui][:3, 3]
                lever = p - piv
                ax = np.cross(lever, nrm); L = np.linalg.norm(lever)
                if np.linalg.norm(ax) < 1e-6 or L < 1e-3:
                    break
                Rc = rotvec_matrix(ax / np.linalg.norm(ax) * (dep + o.margin) / L) @ Rc
                Wp = w[model.parent[ui]][:3, :3]; Wp = Wp / np.linalg.norm(Wp, axis=0)
                local[ui][1] = matrix_quaternion(Wp.T @ Rc @ Wp @ quaternion_matrix(base_q))
            corr[g].append(matrix_rotvec(Rc))
    out = {}
    for g, (verts, joint) in GROUPS.items():
        Cr = np.array(corr[g])
        out[g] = {'worst_before_cm': round(before[g][0] * 100, 1), 'at_s': before[g][1]}
        if o.report_only or np.linalg.norm(Cr, axis=1).max() < np.radians(0.2):
            continue
        is_loop = clip in o.loops.split(',')
        FALL = tuple(float(x) for x in o.falloff.split(','))
        need = np.linalg.norm(Cr, axis=1)
        # a loop's last key is its first pose: work on the cycle (keys 0..n-2) and copy key 0 to the end
        cyc = Cr[:-1] if is_loop else Cr
        mag = np.linalg.norm(cyc, axis=1); Cn = cyc.copy(); best = mag.copy(); n = len(cyc)
        for kk in range(n):
            for dd, fw in enumerate(FALL[1:], 1):
                for jj in (kk - dd, kk + dd):
                    if is_loop:
                        jj %= n
                    if 0 <= jj < n and mag[jj] * fw > best[kk]:
                        best[kk] = mag[jj] * fw; Cn[kk] = cyc[jj] * fw
        if o.sigma > 0:
            # Gaussian over the keys (wrapping on loops), rescaled so every key still gets its needed correction
            Cs = gaussian_filter1d(Cn, o.sigma, axis=0, mode='wrap' if is_loop else 'nearest')
            ms = np.linalg.norm(Cs, axis=1); need_c = need[:-1] if is_loop else need
            ratio = np.where(need_c > np.radians(0.2), need_c / np.maximum(ms, 1e-9), 0)
            Cn = Cs * max(1.0, float(ratio.max()))
        Cr = np.concatenate([Cn, Cn[:1]]) if is_loop else Cn
        mag = np.linalg.norm(Cr, axis=1); cap = np.radians(o.max_deg)
        Cr = Cr * np.where(mag > cap, cap / np.maximum(mag, 1e-9), 1)[:, None]
        # the joint's channel gets its own sampler on every key of the clip (the corrected rotation per key)
        ui = idx[joint]
        Qn = np.zeros((len(times), 4))
        for kk, t in enumerate(times):
            local = model.sample(clip, float(t))
            w = model.world(local)
            Wp = w[model.parent[ui]][:3, :3]; Wp = Wp / np.linalg.norm(Wp, axis=0)
            Qn[kk] = matrix_quaternion(Wp.T @ rotvec_matrix(Cr[kk]) @ Wp @ quaternion_matrix(local[ui][1]))
            if kk and np.dot(Qn[kk], Qn[kk - 1]) < 0:
                Qn[kk] = -Qn[kk]
        an['samplers'].append({'input': glb.append_accessor(times[:, None], 'SCALAR'),
                               'output': glb.append_accessor(Qn, 'VEC4'), 'interpolation': 'LINEAR'})
        chan = next(c for c in an['channels'] if c['target']['node'] == ui and c['target']['path'] == 'rotation')
        chan['sampler'] = len(an['samplers']) - 1
        ch[joint] = chan['sampler']
        out[g].update({'max_correction_deg': round(float(np.degrees(np.linalg.norm(Cr, axis=1).max())), 1),
                       'keys_corrected': int((np.linalg.norm(Cr, axis=1) > np.radians(0.5)).sum()),
                       'keys': len(times)})
        model = Model(glb)
    rep[clip] = out
    print('FANCLEAR', clip, json.dumps(out))
if not o.report_only:
    glb.write(o.dst)
json.dump(rep, open(str(o.dst) + '.fanclear.json', 'w'), indent=1)
