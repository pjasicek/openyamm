#!/usr/bin/env python3
"""Executioner copy (grip_solve_ex.py): the scythe haft in the closed right fist, no whip; the socket node
Scythe (child of Bip01 R Hand) takes the grip frame: origin on the handle axis at the fist centre C, +Y along the
handle out of the thumb-index side (towards the blade), +Z the knuckle direction h (the blade points where the
knuckles do: forward in the hold, leading in a slash), +X = Y x Z. Usage: grip_solve_ex.py <rest glb> <scythe glb> <out json>
Was: the whip held in a closed right fist (user feedback 2026-12-11: the handle lay across the back of the hand, the
fingers half open below it, the butt out past the knuckles). After mm6_bar1_claude grip_solve.py (fist solved per
finger around a fixed handle), in the GLB's rest pose (gltf venv, no Blender):

solve <rest glb> <out json>
  1. Palm frame from the rest skeleton: wrist (R Hand), knuckle line (Index1..Pinky1), h = wrist -> knuckles,
     a = index -> pinky across the palm, n = palm normal on the side where the rest fingers curl.
  2. Handle: a square grip across the palm, axis A = -a (butt at the little finger, the lash leaving on the
     thumb-index side), the line under the proximal phalanges (knuckles - 1.2 cm along h), slid out along n until the
     palm skin clears the handle's measured radius; the butt 1.8 cm past the pinky knuckle's centre.
  3. Fingers (index..pinky) from their REST pose: each flexes about the handle axis with three angles found by grid
     search so that sample points along each phalanx sit at handle radius + the finger's half-thickness + 2 mm.
     Thumb: one swing about the hand axis, then its two outer joints, closing over the index finger's middle phalanx.
  4. Checked with linear blend skinning of the rest mesh: finger and palm skin clearance to the handle.
  Writes the fist (local quaternions of the 15 right finger joints, as fist_dv.py's json: `quats`) and the new
  Whip_Grip rest transform (local to R Hand), plus the palm frame for the gate.
apply <in glb> <out glb> <json>
  Moves the whole whip rigidly to the solved grip in the bind pose: whip vertices (weights on Whip_Grip/WhipNN:
  positions and normals), the inverse bind matrices of every whip joint, the Whip_Grip node's rest TRS. Run on the
  textured export before the clips (build_runtime_dv.sh); fist_dv.py keys then holds the fist in every clip and
  whip_keys.py simulates the lash from the new grip."""
import json, sys
from pathlib import Path
import numpy as np
# The index closes 5 deg more at its middle and tip joints than the clearance optimum: the shared grip gate
# (rise_of_baa/scripts/grip_audit_gate.py) wants 100 deg of wrap round the handle, and the optimum gave 99.
EXTRA = {'Index': (0, 5, 5)}
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model, matrix_quaternion, quaternion_matrix

S = 'Bip01 R '
FING = ('Index', 'Middle', 'Ring', 'Pinky')
BUTT_PAST = float(__import__("os").environ.get("BUTT_PAST", "0.018"))
UNDER = 0.012


def unit(v):
    v = np.asarray(v, float); return v / np.linalg.norm(v)


def rotm(axis, ang):
    axis = unit(axis); K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * K @ K


def load(src):
    m = Model(Glb(src)); doc = m.glb.json
    names = [n.get('name') for n in doc['nodes']]; ix = {n: i for i, n in enumerate(names)}
    jn = [names[j] for j in m.joints]
    pr = m.primitives[0]
    dom = np.array([jn[j] for j in pr['joints'][np.arange(len(pr['joints'])), pr['weights'].argmax(1)]])
    return m, names, ix, jn, pr, dom


def frame(m, ix, W):
    P = lambda n: W[ix[n]][:3, 3]
    wrist = P(S + 'Hand'); mcp = {f: P(S + f + '1') for f in FING}
    kn = np.mean(list(mcp.values()), 0)
    h = unit(kn - wrist); a = mcp['Pinky'] - mcp['Index']; a = unit(a - h * (a @ h))
    n = unit(np.cross(h, a))
    return wrist, mcp, kn, h, a, n


def radial(X, C, A):
    v = X - C; al = v @ A
    return np.linalg.norm(v - np.outer(al, A), axis=1), al


def solve(src, prop, out):
    m, names, ix, jn, pr, dom = load(src)
    W0 = m.world({}); X0 = pr['positions']
    wrist, mcp, kn, h, a, n = frame(m, ix, W0)
    # palm side: where the rest distal finger skin sits
    dist = np.isin(dom, [S + f + '3' for f in FING])
    if (X0[dist].mean(0) - kn) @ n < 0:
        n = -n
    thumbv = np.char.startswith(dom.astype(str), S + 'Thumb')
    print('FRAME thumb on palm side (cm)', round(float((X0[thumbv].mean(0) - kn) @ n) * 100, 1),
          'index side', round(float((X0[thumbv].mean(0) - kn) @ a) * 100, 1))
    # handle radius from the handle mesh (Whip_Grip vertices) about its rest axis
    pg = Glb(prop); pp = pg.json['meshes'][0]['primitives'][0]
    PX = np.asarray(pg.accessor(pp['attributes']['POSITION']), float)
    sel = np.abs(PX[:, 1]) < 0.055
    R = float(np.median(np.linalg.norm(PX[sel][:, [0, 2]], axis=1)))
    A = -a
    # half thickness per finger: median skin distance to its joint line
    def chain(f):
        js = [W0[ix[S + f + str(k)]][:3, 3] for k in (1, 2, 3)]
        v3 = X0[dom == S + f + '3']; d3 = unit(js[2] - js[1])
        tip = js[2] + d3 * float(((v3 - js[2]) @ d3).max())
        return js + [tip]
    CH = {f: chain(f) for f in FING + ('Thumb',)}
    half = {}
    for f, js in CH.items():
        v = X0[np.char.startswith(dom.astype(str), S + f)]
        d = np.min([np.linalg.norm(np.cross(v - p, unit(q - p)), axis=1) for p, q in zip(js[:-1], js[1:])], axis=0)
        half[f] = float(np.median(d))
    # handle line: under the proximal phalanges, out along n until the palm skin clears R
    # the palm skin under the knuckles: hand-dominant vertices in a box below the knuckle line; its highest point on
    # the palm side is where the handle rests
    rel = X0 - kn
    palm = (dom == S + 'Hand') & (np.abs(rel @ a) < 0.045) & (rel @ h > -0.04) & (rel @ h < 0.01)
    surf = float((rel[palm] @ n).max())
    C = kn - h * UNDER + n * (surf + R + 0.002)
    print('HANDLE radius cm', round(R * 100, 2), 'palm surface above the knuckle line cm', round(surf * 100, 2),
          '; half-thickness cm', {k: round(v * 100, 2) for k, v in half.items()})

    def cost(pts, want, wt=1.0):
        c = 0.0
        for p, q in zip(pts[:-1], pts[1:]):
            for t in (0.25, 0.5, 0.75, 1.0):
                x = p + (q - p) * t; v = x - C; r = np.linalg.norm(v - A * (v @ A))
                c += wt * ((r - want) ** 2 + (400 * (want - r) ** 2 if r < want - 0.001 else 0.0))
        return c

    def fk(js, ax, angs):
        p = [j.copy() for j in js]
        for k, ang in enumerate(angs):
            Rm = rotm(ax, ang)
            for q in range(k + 1, len(p)):
                p[q] = p[k] + Rm @ (p[q] - p[k])
        return p

    grid = np.radians(np.arange(0, 116, 5))
    world_rot = {}
    report = {}
    for f in FING:
        js = CH[f]; ax = A.copy()
        d = js[1] - js[0]
        if (rotm(ax, 0.3) @ d) @ n < d @ n:
            ax = -ax
        want = R + half[f] + 0.002
        best = (1e9, None)
        for a1 in grid:
            for a2 in grid:
                for a3 in grid[::2]:
                    if a3 > a2 + 1e-6:
                        continue
                    c = cost(fk(js, ax, (a1, a2, a3)), want)
                    if c < best[0]:
                        best = (c, (a1, a2, a3))
        if f in EXTRA:                     # closed a little past the clearance optimum (see EXTRA)
            best = (best[0], tuple(b + np.radians(e) for b, e in zip(best[1], EXTRA[f])))
        a1, a2, a3 = best[1]; acc = 0.0
        for k, ang in zip((1, 2, 3), (a1, a2, a3)):
            acc += ang; world_rot[S + f + str(k)] = rotm(ax, acc) @ (W0[ix[S + f + str(k)]][:3, :3] / np.linalg.norm(W0[ix[S + f + str(k)]][:3, :3], axis=0))
        report[f] = [int(round(np.degrees(x))) for x in best[1]]
        CH[f] = fk(js, ax, best[1])
    # thumb over the index's middle phalanx, around the handle
    js = CH['Thumb']; fdir = h
    # the pad on the index finger's outer surface: its middle phalanx when the thumb reaches it, else further along
    # the curl (distal phalanx), which is where a thick handle puts the thumb's pad
    tlen = float(sum(np.linalg.norm(js[k + 1] - js[k]) for k in range(3)))
    ic = CH['Index']
    for q0, q1 in ((ic[1], ic[2]), (ic[2], ic[3]), (ic[2] * 0.3 + ic[3] * 0.7, ic[3])):
        v = (q0 + q1) / 2 - C; out_i = unit(v - A * (v @ A))
        target = (q0 + q1) / 2 + out_i * (half['Index'] + half['Thumb'])
        if np.linalg.norm(target - js[0]) < 0.80 * tlen:
            break
    want_t = R + 2 * half['Index'] + half['Thumb'] + 0.002
    t1 = js[0]
    rng = np.random.default_rng(1); dirs = rng.normal(size=(240, 3)); dirs /= np.linalg.norm(dirs, axis=1)[:, None]

    def thumb_pts(R1, s2, a2, a3):
        pj = [t1] + [t1 + R1 @ (x - t1) for x in js[1:]]
        tax = unit(np.cross(pj[2] - pj[1], n)) * s2
        return fk(pj, tax, (0.0, a2, a3)), tax

    caps = [(CH[k][q], CH[k][q + 1], half[k]) for k in FING for q in range(3)]

    def seg_dist(x, a0, b0):
        ab = b0 - a0; t = np.clip((x - a0) @ ab / (ab @ ab), 0, 1); return float(np.linalg.norm(x - (a0 + ab * t)))

    def capsule_pen(x):
        pen = 0.0
        for a0, b0, rr in caps:
            ab = b0 - a0; t = np.clip((x - a0) @ ab / (ab @ ab), 0, 1); dd = np.linalg.norm(x - (a0 + ab * t))
            lim = rr + half['Thumb'] * 0.8
            if dd < lim:
                pen += (lim - dd) ** 2
        return pen

    print('THUMB reach cm', round(float(np.linalg.norm(target - t1)) * 100, 1), 'length cm',
          round(float(sum(np.linalg.norm(js[k + 1] - js[k]) for k in range(3))) * 100, 1))
    best = (1e9, None)
    for d in dirs:
        for d1 in np.radians((0, 15, 30, 45, 60, 75, 90)):
            R1 = rotm(d, d1)
            for s2 in (1, -1):
                for a2 in np.radians(np.arange(0, 81, 10)):
                    for a3 in np.radians(np.arange(0, 81, 20)):
                        p, tax = thumb_pts(R1, s2, a2, a3)
                        pen = 0.0
                        for q in (p[1], 0.5 * (p[1] + p[2]), p[2], 0.5 * (p[2] + p[3]), p[3]):
                            v = q - C; rr = np.linalg.norm(v - A * (v @ A))
                            if rr < R + half['Thumb']:
                                pen += (R + half['Thumb'] - rr) ** 2
                            pen += capsule_pen(q)
                        pad = 0.5 * (p[2] + p[3])
                        di = min(seg_dist(pad, ic[q], ic[q + 1]) for q in range(3))
                        vv = pad - C; far = (vv - A * (vv @ A)) @ n   # the pad on the far side of the handle
                        c = (di - half['Index'] - half['Thumb']) ** 2 + 50 * pen + 0.002 * max(0.0, -far) \
                            + 1e-4 * (d1 + 0.5 * (a2 + a3))
                        if c < best[0]:
                            best = (c, (d, d1, tax, a2, a3))
    d, d1, tax, a2, a3 = best[1]
    Rs = rotm(d, d1)
    nrm = lambda k: W0[ix[S + 'Thumb' + str(k)]][:3, :3] / np.linalg.norm(W0[ix[S + 'Thumb' + str(k)]][:3, :3], axis=0)
    world_rot[S + 'Thumb1'] = Rs @ nrm(1)
    world_rot[S + 'Thumb2'] = rotm(tax, a2) @ Rs @ nrm(2)
    world_rot[S + 'Thumb3'] = rotm(tax, a2 + a3) @ Rs @ nrm(3)
    sw = d1
    print('THUMB cost', round(float(best[0]), 6))
    report['Thumb'] = [int(round(np.degrees(x))) for x in (sw, a2, a3)]
    # local quaternions
    quats = {}
    for k, Rw in world_rot.items():
        p = m.parent[ix[k]]; pn = names[p]
        Rp = world_rot.get(pn, W0[p][:3, :3] / np.linalg.norm(W0[p][:3, :3], axis=0))
        quats[k] = matrix_quaternion(Rp.T @ Rw).tolist()
    # the socket frame: origin C, +Y = A, +Z = h made perpendicular to A
    Z = unit(h - A * (h @ A)); Xa = np.cross(A, Z)
    Gn = np.eye(4); Gn[:3, 0] = Xa; Gn[:3, 1] = A; Gn[:3, 2] = Z; Gn[:3, 3] = C
    Hw = W0[ix[S + 'Hand']]
    Lg = np.linalg.inv(Hw) @ Gn
    sc = float(np.cbrt(np.linalg.det(Lg[:3, :3])))
    local = {ix[k]: [m.rest[ix[k]][0], np.array(q), m.rest[ix[k]][2]] for k, q in quats.items()}
    W1 = m.world(local); X1 = m.skinned_positions(W1)[0][0]
    clear = {}
    for f in FING + ('Thumb',):
        sel = np.char.startswith(dom.astype(str), S + f)
        r, al = radial(X1[sel], C, A); k = np.abs(al) < 0.06
        clear[f] = round(float(r[k].min() - R) * 100, 2) if k.any() else None
    r, al = radial(X1[palm], C, A); k = np.abs(al) < 0.045
    clear['palm'] = round(float(r[k].min() - R) * 100, 2)
    res = {'quats': quats, 'socket_local_translation': Lg[:3, 3].tolist(),
           'socket_local_rotation': matrix_quaternion(Lg[:3, :3] / sc).tolist(), 'socket_local_scale': sc,
           'socket_world': Gn.tolist(), 'handle_radius': R,
           'palm_h': h.tolist(), 'palm_a': a.tolist(), 'palm_n': n.tolist(), 'wrist': wrist.tolist(),
           'grip_centre': C.tolist(), 'grip_axis': A.tolist(), 'curl_deg': report, 'clearance_cm': clear}
    json.dump(res, open(out, 'w'), indent=1)
    print('GRIPSOLVE radius cm', round(R * 100, 2), 'curl deg', report, '| skin clearance to the handle cm', clear)


if __name__ == '__main__':
    solve(sys.argv[1], sys.argv[2], sys.argv[3])
