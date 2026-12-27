"""The dead thief lies on the floor: rest() takes one frame of the fall, lays the trunk down and turns head, legs and both arms at their own joints until each one touches. clips.py blends into
this pose after the impact. Everything is measured on the real vertices; dagger, sheath, sack and shoulder caps are left out (they are placed afterwards)."""
import json, math, struct
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from scipy.spatial.transform import Rotation as Ro
P = Path(__file__).resolve().parents[1]; GAP = .0015
unit = lambda x: x / np.linalg.norm(x)
def rest(g, fk, R, root, roll=0., verbose=False):
    """R (J,3,3), root (3): the pose to lay down -> the same pose at rest. roll: turn of the whole sword arm about its own length (radians), so that the shoulder takes the roll and not the wrist."""
    N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}; Bp, BR, par, V, W = g['pos'], g['R'], g['parent'], g['v'], g['w']; PT = np.array([str(x) for x in g['parts']])[g['part']]; own = np.array(N)[W.argmax(1)]; R, root = R.copy(), root.copy()
    is_ = lambda *k: np.isin(own, k) & ~np.isin(PT, ('Dagger', 'Dagger_Sheathed', 'Sheath', 'Sheath_loop', 'Sack', 'Sack_cord', 'Sack_loop')) & ~np.char.startswith(PT, 'Knot') & ~np.char.startswith(PT, 'Cap.')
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
    root[2] -= low(trunk) - GAP; head = is_('B_Head'); k = R.copy(); full = touch('B_Neck', 'B_Head', head); a = Ro.from_matrix(R[ix['B_Neck']] @ k[ix['B_Neck']].T).as_rotvec(); R[:] = k; turn('B_Neck', a, .5); k = R.copy(); d = unit(a)      # half of the turn in the neck, the rest in the head
    def nod(x): R[:] = k; turn('B_Head', d, x); return low(head) - GAP
    q = np.linspace(-.2, 1.2, 57); y = [nod(x) for x in q]; z = next((i for i in range(56) if y[i] * y[i + 1] <= 0), None); x = brentq(nod, q[z], q[z + 1]) if z is not None else 0.; nod(x); out['neck, head deg'] = (round(full / 2, 1), round(math.degrees(x), 1))
    for s in 'LR':
        out[s + ' leg deg'] = round(touch(f'B_{s}_Thigh', f'B_{s}_Foot', is_(f'B_{s}_Calf', f'B_{s}_Foot', f'B_{s}_Toe0')), 1)
        if low(is_(f'B_{s}_Thigh')) < 0: out[s + ' thigh under mm'] = round(low(is_(f'B_{s}_Thigh')) * 1000, 1)
    for s in 'LR':                                         # elbow, then wrist ornaments, then the hand turned at the wrist until fingers and back lie down
        tw = is_(f'B_{s}_ForearmTwist') | (np.char.startswith(PT, 'Cuff') if s == 'L' else np.char.startswith(PT, 'Bangle')); hand = np.char.startswith(own, f'B_{s}_Hand') | np.char.startswith(own, f'B_{s}_Finger')
        out[s + ' arm deg'] = round(touch(f'B_{s}_UpperArm', f'B_{s}_Forearm', is_(f'B_{s}_UpperArm', f'B_{s}_Forearm', f'B_{s}_UpperArmTwist')), 1), round(touch(f'B_{s}_Forearm', f'B_{s}_Hand', tw), 1), round(touch(f'B_{s}_Hand', f'B_{s}_Finger2', hand, lim=.8), 1)
    if verbose: print('corpse', out)
    return R, root
