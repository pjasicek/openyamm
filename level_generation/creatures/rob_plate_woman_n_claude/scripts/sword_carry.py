"""How she carries the sword outside the swing (Maestro's stand frames: the blade rises forward from the hip at about 45
deg, toward her front; EBORA's stand hangs the arm, which held the seated sword level out to her side): one constant
turn that brings the blade (the Sword socket's +Y) at Standing 0 s onto the target (forward, raised --elev deg, turned
--inward deg toward her midline), shared between a forearm roll and the wrist: the forearm (Bip01 L Forearm) rolls
about its own axis by THETA and the hand (Bip01 L Hand, her right) takes the rest. Of the turns that put the blade on
the target (any roll PHI of the blade about itself) the pair with the least wrist bend is chosen on a grid (|THETA| up
to --max-roll, |PHI| up to --max-phi, small penalties on both), as the playbook's wrist limit (60 deg) asks: v2's
hand-only turn bent the wrist 86 deg. Every key of the two rotations in the listed clips becomes key * offset (the
joint's own frame); in the swings (--swing clips) the offsets fade out as the hand leaves the stand (weight 1 -
angle(hand key, stand key) / --fade deg, clamped), so the retargeted swing itself is kept and its eased start and end
meet the carried stand.
Two passes (build_runtime_pw.sh): --mode carry before the fist (the clips above plus Death and Dead in full), then
--mode lay after it (the fist's --place moves the sword in the hand, v6: 7 cm lower in Dead, so the lay is measured on
the seated sword): a second turn of the same kind, solved on Dead 0 s, lays the blade on the floor: level heading
kept (or away from the pelvis when the blade stands near vertical), the guard flat (edge axis level, weighted
--flat), dipped until the turned sword's lowest vertex is --lay-gap above the corpse's lowest body point (searched on
the turned socket, not a nominal tip: the sabre's curve and guard reach lower); Dead takes it on every key, Death
goes to it over --fall-span (shares of the clip). v3 carried Dead: the lowered blade went into the floor and the floor
fix lifted the corpse 4-7 cm off it; EBORA's own arm (v4) stood the blade upright out of the corpse.
Body frame from the rest: forward = toe - foot (horizontal), up = +Y.
Args: <in glb> <out glb> --mode carry|lay [--elev 40] [--inward 20] [--fade 40] [--max-roll 50] [--max-phi 45]
      [--clips Standing,Walking,Running,Fidget,Hit] [--swing AttackMelee,AttackRanged] [--fall Death] [--dead Dead]
      [--fall-span 0.05,0.7] [--lay-gap 0.008] [--flat 1.0] [--hand 'Bip01 L Hand'] [--forearm 'Bip01 L Forearm']"""
import argparse, sys
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
import numpy as np
from glb_pose import Glb, Model, matrix_quaternion, quaternion_matrix, slerp

ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst')
ap.add_argument('--elev', type=float, default=40.0); ap.add_argument('--inward', type=float, default=20.0)
ap.add_argument('--fade', type=float, default=40.0)
ap.add_argument('--max-roll', type=float, default=50.0); ap.add_argument('--max-phi', type=float, default=45.0)
ap.add_argument('--forearm', default='Bip01 L Forearm')
ap.add_argument('--clips', default='Standing,Walking,Running,Fidget,Hit')
ap.add_argument('--fall', default='Death'); ap.add_argument('--dead', default='Dead')
ap.add_argument('--fall-span', default='0.05,0.7')
ap.add_argument('--lay-gap', type=float, default=0.008); ap.add_argument('--flat', type=float, default=1.0)
ap.add_argument('--swing', default='AttackMelee,AttackRanged'); ap.add_argument('--hand', default='Bip01 L Hand')
ap.add_argument('--mode', choices=('carry', 'lay'), required=True)
a = ap.parse_args()
unit = lambda v: v / np.linalg.norm(v)  # noqa: E731
g = Glb(a.src); m = Model(g); doc = g.json
names = [n.get('name') for n in doc['nodes']]; ni = {n: i for i, n in enumerate(names)}
kh, ks, kf = ni[a.hand], ni['Sword'], ni[a.forearm]
W0 = m.world({})
fwd = W0[ni['Bip01 R Toe0']][:3, 3] - W0[ni['Bip01 R Foot']][:3, 3]; fwd[1] = 0; fwd = unit(fwd)
up = np.array([0, 1.0, 0]); side = np.cross(up, fwd)  # +side = the figure's left (glTF: up x forward)


def axis_rot(axis, ang):
    axis = unit(axis); Kx = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(ang) * Kx + (1 - np.cos(ang)) * Kx @ Kx


def mat_angle(R):
    return np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1)))


def mquat(R):
    q = matrix_quaternion(np.vstack([np.hstack([R, [[0], [0], [0]]]), [0, 0, 0, 1]])); return q / np.linalg.norm(q)


def solve(Ws, target, max_phi, flat=0.0):
    """(hand offset quaternion, forearm offset quaternion, report) turning the blade of pose Ws onto target"""
    blade = unit(Ws[ks][:3, :3] @ np.array([0, 1.0, 0]))
    edge = unit(Ws[ks][:3, :3] @ np.array([1.0, 0, 0]))
    v = np.cross(blade, target); s = np.linalg.norm(v); c = blade @ target
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    Rmin = np.eye(3) + K + K @ K * ((1 - c) / max(s * s, 1e-12))
    Hw = Ws[kh][:3, :3] / np.linalg.norm(Ws[kh][:3, :3], axis=0)
    Fw = Ws[kf][:3, :3] / np.linalg.norm(Ws[kf][:3, :3], axis=0)
    fax = unit(Ws[kh][:3, 3] - Ws[kf][:3, 3])  # the forearm's own axis (elbow to wrist)
    best = None
    for phi in np.radians(np.arange(-max_phi, max_phi + 0.1, 5)):
        Rw = Rmin @ axis_rot(blade, phi)
        tilt = np.degrees(np.arcsin(min(abs((Rw @ edge) @ up), 1.0)))
        for th in np.radians(np.arange(-a.max_roll, a.max_roll + 0.1, 5)):
            Rt = axis_rot(fax, th)
            Rh = Hw.T @ Rt.T @ Rw @ Hw            # the hand's own turn left after the forearm's roll
            cost = mat_angle(Rh) + abs(np.degrees(th)) * 0.15 + abs(np.degrees(phi)) * 0.1 + flat * tilt
            if best is None or cost < best[0]:
                best = (cost, phi, th, Rh, Rt, Rw, tilt)
    _, phi, th, Rh, Rt, Rw, tilt = best
    rep = (f'turned {mat_angle(Rw):.0f} deg (blade roll {np.degrees(phi):+.0f}, guard tilt {tilt:.0f}): forearm roll '
           f'{np.degrees(th):+.0f} deg, wrist turn {mat_angle(Rh):.0f} deg (hand-only {mat_angle(Hw.T @ Rmin @ Hw):.0f})')
    return mquat(Rh), mquat(Fw.T @ Rt @ Fw), rep, blade


# the carry, on Standing 0 s
Ws = m.world(m.sample('Standing', 0.0))
hand_pos = Ws[kh][:3, 3]; mid = Ws[ni['Bip01 Pelvis']][:3, 3]
inward = unit(side * np.sign((mid - hand_pos) @ side))  # toward her midline from the sword hand
el, yw = np.radians(a.elev), np.radians(a.inward)
target = unit(np.cos(el) * (np.cos(yw) * fwd + np.sin(yw) * inward) + np.sin(el) * up)
q_off, q_off_f, rep, blade = solve(Ws, target, a.max_phi)
if a.mode == 'carry':
    print(f'CARRY blade at Standing 0 s: elevation {np.degrees(np.arcsin(blade @ up)):+.0f} deg, forward {blade @ fwd:+.2f}; '
          f'to elevation {a.elev:.0f}, inward {a.inward:.0f}: {rep}')

# the lay, on Dead 0 s (mode lay): the floor = the corpse's lowest body point
Wd = m.world(m.sample(a.dead, 0.0))
sj = m.joints.index(ks)
body_low, S = np.inf, []
for prim, (pts, _) in zip(m.primitives, m.skinned_positions(Wd)):
    if not prim['skinned']: continue
    on_sword = (prim['weights'] * (prim['joints'] == sj)).sum(1) > 0.5
    if (~on_sword).any(): body_low = min(body_low, pts[~on_sword, 1].min())
    if on_sword.any(): S.append(pts[on_sword])
S = np.concatenate(S); S_loc = (np.linalg.inv(Wd[ks]) @ np.c_[S, np.ones(len(S))].T).T  # sword in its socket frame
bd = unit(Wd[ks][:3, :3] @ np.array([0, 1.0, 0])); head = bd - (bd @ up) * up
if np.linalg.norm(head) < 0.3:
    head = Wd[kh][:3, 3] - Wd[ni['Bip01 Pelvis']][:3, 3]; head = head - (head @ up) * up
head = unit(head)
Lh = np.linalg.inv(Wd[kf]) @ Wd[kh]; Ls = np.linalg.inv(Wd[kh]) @ Wd[ks]


def r4(q):
    R = np.eye(4); R[:3, :3] = quaternion_matrix(q)[:3, :3]; return R


def sword_low(qh, qf):
    """lowest sword vertex once the forearm and hand offsets are applied (local post-multiplied rotations)"""
    Wh = Wd[kf] @ r4(qf) @ Lh @ r4(qh)
    return float(((Wh @ Ls) @ S_loc.T)[1].min())


best = None
for dip in np.radians(np.arange(-30, 10.1, 0.5)):
    lay = unit(np.cos(dip) * head + np.sin(dip) * up)
    qh, qf, rep, _ = solve(Wd, lay, 90.0, a.flat)
    low = sword_low(qh, qf) - body_low
    score = abs(low - a.lay_gap) + (10 if low < 0 else 0)
    if best is None or score < best[0]:
        best = (score, dip, qh, qf, rep, low)
_, dip, q_lay, q_lay_f, rep, low = best
if a.mode == 'lay':
    print(f'LAY blade at {a.dead} 0 s: elevation {np.degrees(np.arcsin(bd @ up)):+.0f} deg, socket '
          f'{Wd[ks][1, 3] - body_low:.3f} above the corpse; dip {np.degrees(dip):+.1f} deg puts the sword\'s lowest '
          f'point {low * 100:+.1f} cm off the corpse\'s: {rep}')
q_id = np.array([0, 0, 0, 1.0])


def qmul(p, q):
    x1, y1, z1, w1 = p; x2, y2, z2, w2 = q
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])


stand_q = m.sample('Standing', 0.0)[kh][1]
carry, swing = set(a.clips.split(',')) | {a.fall, a.dead}, set(a.swing.split(','))
f0, f1 = (float(x) for x in a.fall_span.split(','))
for an in doc['animations']:
    nm = an['name']
    if a.mode == 'carry' and nm not in carry | swing: continue
    if a.mode == 'lay' and nm not in (a.fall, a.dead): continue
    dur = max(float(g.accessor(an['samplers'][c['sampler']]['input']).max()) for c in an['channels'])
    for ch in an['channels']:
        if ch['target']['node'] not in (kh, kf) or ch['target']['path'] != 'rotation': continue
        smp = an['samplers'][ch['sampler']]; Qk = g.accessor(smp['output']).astype(float)
        is_hand = ch['target']['node'] == kh
        off = (q_off if is_hand else q_off_f) if a.mode == 'carry' else (q_lay if is_hand else q_lay_f)
        hand_ch = next(c for c in an['channels'] if c['target']['node'] == kh and c['target']['path'] == 'rotation')
        hsmp = an['samplers'][hand_ch['sampler']]
        Hk = g.accessor(hsmp['output']).astype(float); Ht = g.accessor(hsmp['input']).ravel()
        Kt = g.accessor(smp['input']).ravel()
        out, ws = [], []
        for t_, q in zip(Kt, Qk):
            q = q / np.linalg.norm(q)
            w = 1.0
            if nm in swing:  # the fade follows the hand's own key nearest in time
                hq = Hk[int(np.argmin(np.abs(Ht - t_)))]; hq = hq / np.linalg.norm(hq)
                ang = np.degrees(2 * np.arccos(np.clip(abs(hq @ stand_q), -1, 1)))
                w = float(np.clip(1 - ang / a.fade, 0, 1))
            elif a.mode == 'lay' and nm == a.fall:  # carried -> laid by time
                u = float(np.clip((t_ / dur - f0) / (f1 - f0), 0, 1)); w = u * u * (3 - 2 * u)
            out.append(qmul(q, slerp(q_id, off, w))); ws.append(w)
        out = np.array(out)
        for i in range(1, len(out)):
            if out[i] @ out[i - 1] < 0: out[i] = -out[i]
        smp['output'] = g.append_accessor(out.astype(np.float32), 'VEC4')
        print(f"  {nm:13s} {names[ch['target']['node']]:16s} {len(out)} keys, {a.mode} weight min {min(ws):.2f} "
              f"max {max(ws):.2f}")
g.write(a.dst); print('WROTE', a.dst)
