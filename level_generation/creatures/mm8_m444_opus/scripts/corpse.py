"""The dead man lies on the floor (2026-12-23): rest() takes one frame of the fall, lays the trunk down and then turns head, legs, hook arm and sword arm at their own joints until each one touches; the
sword hand is put palm up beside him, tipped back at the wrist by the 30 degrees the grip is turned in the fist, so that the cutlass lies flat on its side, hilt and tip on the ground. clips.py blends into this
pose after the impact. Everything is measured on the real vertices."""
import json, math, struct
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from scipy.spatial.transform import Rotation as Ro
P = Path(__file__).resolve().parents[1]; GAP = .0015
unit = lambda x: x / np.linalg.norm(x)
def cutlass():
    b = (P.parents[2] / 'assets_source/worlds/mm8/models/mm8_m444_sword.glb').read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); a = d['accessors'][d['meshes'][0]['primitives'][0]['attributes']['POSITION']]; v = d['bufferViews'][a['bufferView']]
    return np.frombuffer(b, 'f4', a['count'] * 3, 28 + n + v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, 3).astype(float)
def rest(g, fk, R, root, roll=0., verbose=False):
    """R (J,3,3), root (3): the pose to lay down -> the same pose at rest. roll: turn of the whole sword arm about its own length (radians), so that the shoulder takes the roll and not the wrist."""
    N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}; Bp, BR, par, V, W = g['pos'], g['R'], g['parent'], g['v'], g['w']; PT = np.array([str(x) for x in g['parts']])[g['part']]; own = np.array(N)[W.argmax(1)]; cv = cutlass(); R, root = R.copy(), root.copy()
    is_ = lambda *k: np.isin(own, k) & ~np.char.startswith(PT, 'Beard') & ~np.char.startswith(PT, 'Lock')
    def pos(): return fk(R[None], root[None])[0]
    def low(m): p = pos(); A = R @ BR.transpose(0, 2, 1); t = p - np.einsum('jab,jb->ja', A, Bp); return float((np.einsum('vj,jc,vc->v', W[m], A[:, 2], V[m]) + W[m] @ t[:, 2]).min())
    def below(j):
        o = {j}
        for i in range(len(N)):
            if par[i] in o: o.add(i)
        return o
    def turn(j, axis, a): q = Ro.from_rotvec(np.asarray(axis) * a).as_matrix(); i = sorted(below(ix[j])); R[i] = q @ R[i]
    def touch(j, tip, m, lim=.9, at=GAP):
        """Turns joint j (with all below it) up or down until the vertices m just touch."""
        p = pos(); d = unit(p[ix[tip]] - p[ix[j]]); ax = unit(np.cross(d, [0, 0, 1.])); keep = R.copy()
        def f(a): R[:] = keep; turn(j, ax, a); return low(m) - at
        a = np.linspace(-lim, lim, 61); y = np.array([f(x) for x in a]); k = np.flatnonzero(np.sign(y[:-1]) != np.sign(y[1:]))
        if not len(k): R[:] = keep; print('corpse: no contact for', j); return 0.
        k = k[np.abs(a[k]).argmin()]; r = brentq(f, a[k], a[k + 1], xtol=1e-5); f(r); return math.degrees(r)
    trunk = is_('B_Pelvis', 'B_Spine', 'B_Spine1', 'B_L_Clavicle', 'B_R_Clavicle'); out = {}
    root[2] -= min(low(trunk), low(is_('B_L_Thigh', 'B_R_Thigh'))) - GAP; head = is_('B_Head'); k = R.copy(); full = touch('B_Neck', 'B_Head', head); a = Ro.from_matrix(R[ix['B_Neck']] @ k[ix['B_Neck']].T).as_rotvec(); R[:] = k; turn('B_Neck', a, .5); k = R.copy(); d = unit(a)      # half of the turn in the neck, the rest in the head
    def nod(x): R[:] = k; turn('B_Head', d, x); return low(head) - GAP
    q = np.linspace(-.2, 1.2, 57); y = [nod(x) for x in q]; z = next((i for i in range(56) if y[i] * y[i + 1] <= 0), None); x = brentq(nod, q[z], q[z + 1]) if z is not None else 0.; nod(x); out['neck, head deg'] = (round(full / 2, 1), round(math.degrees(x), 1))
    for s in 'LR':
        out[s + ' leg deg'] = round(touch(f'B_{s}_Thigh', f'B_{s}_Foot', is_(f'B_{s}_Calf', f'B_{s}_Foot', f'B_{s}_Toe0')), 1)
        if low(is_(f'B_{s}_Thigh')) < 0: out[s + ' thigh under mm'] = round(low(is_(f'B_{s}_Thigh')) * 1000, 1)
    out['L arm deg'] = round(touch('B_L_UpperArm', 'B_L_Forearm', is_('B_L_UpperArm', 'B_L_Forearm')), 1), round(touch('B_L_Forearm', 'B_L_Hand', is_('B_L_ForearmTwist') | (PT == 'Cuff.L')), 1)      # elbow, then the hook's cuff
    # sword arm: the cuff holds the wrist up, so the elbow may stay a little higher (raise) for the hand to come down; blade on its side, leaned at most a little
    U, F, H, S = ix['B_R_UpperArm'], ix['B_R_Forearm'], ix['B_R_Hand'], ix['Sword']; spin = lambda M, x: M @ Ro.from_rotvec([x, 0, 0]).as_matrix(); K = BR[H].T @ BR[S]; hand = PT == 'Hand.R'; upper = is_('B_R_Forearm', 'B_R_UpperArm'); cuff = is_('B_R_ForearmTwist') | (PT == 'Cuff.R'); start = R.copy(); best = None; table = {}
    def lay(tip, side):
        """Blade level on its side, tip down by `tip`, leaned by `side` about its own length."""
        e = unit((pos()[H] - pos()[F]) * [1, 1, 0]); y = np.cross(e, [0, 0, -1.]); y = y if y[1] > 0 else -y; y = unit(y * math.cos(tip) - np.array([0, 0, math.sin(tip)])); z = unit(np.array([0, 0, -1.]) - y * -y[2]); M = np.stack([np.cross(y, z), y, z], -1) @ Ro.from_rotvec([0, side, 0]).as_matrix(); R[S] = M; R[H] = M @ K.T
    for up in np.arange(0, .031, .005):
        R[:] = start; ua = touch('B_R_UpperArm', 'B_R_Forearm', upper, at=GAP + up); fa = touch('B_R_Forearm', 'B_R_Hand', cuff); arm = R.copy()
        for side in np.arange(-60, 31, 2.5):
            for tip in np.arange(-1, 6, .25):
                R[:] = arm; lay(math.radians(tip), math.radians(side)); p = pos(); C = cv @ R[S].T + p[S]; hl = low(hand); bend = math.degrees(math.acos(np.clip(R[H][:, 0] @ R[F][:, 0], -1, 1))); blade = C[cv[:, 1] > .5, 2].min(); grip = C[cv[:, 1] < .15, 2].min(); m = min(C[:, 2].min(), hl); hilt = min(grip, hl)
                c = 3 * abs(blade - GAP) + 2 * abs(hilt - GAP) + 40 * max(0, -m) + .003 * max(0, bend - 32) + .0002 * abs(side) + 1 * up; r = (c, up, side, tip, dict(elbow_up_mm=round(up * 1000), lean=side, tip_down=tip, hand_low_mm=round(hl * 1000, 1), hilt_low_mm=round(float(grip) * 1000, 1), blade_low_mm=round(float(blade) * 1000, 1), wrist_deg=round(bend, 1), upper_deg=round(ua, 1), fore_deg=round(fa, 1)), R.copy())
                if best is None or c < best[0]: best = r
                if up not in table or c < table[up][0]: table[up] = r
    if verbose: [print('  ', round(v[0], 4), v[4]) for v in table.values()]
    R[:] = best[5]; R[U], R[F] = spin(R[U], roll), spin(R[F], roll); out['sword'] = best[4]
    print('corpse', out); return R, root
