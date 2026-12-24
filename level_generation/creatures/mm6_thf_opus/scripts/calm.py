"""A steadier head in the gaits (user, 2026-12-23; limits in opus_wave/HEAD_BOB.md). Runs after the feet are planted (plant.py) and leaves them there: ankles, soles and toes of every frame are kept and the
legs are solved again under the calmer pelvis. Everything is done on harmonics of the cycle, so the loop closes and nothing can jerk. Arms, hands and cutlass keep their directions in space; only the shoulders move with the chest.
CALM: up / side / fwd = share of each harmonic (1st, 2nd, ...) of the pelvis' travel that stays, later ones go; trunk, neck, head = share that stays of (nod, tilt, turn) about the cycle's mean; swing = share that stays of the spine's sideways swing; follow = share of the chest's own (nod, tilt, turn) that the head takes on, where the donor's head does not turn at all; drop = metres the pelvis sits lower."""
import numpy as np
from scipy.spatial.transform import Rotation as Ro
CALM = {'Walk2': dict(up=(.42, .44, .4), side=(.6, .5, .3), fwd=(1, 1, 1), trunk=(1, 1, 1), neck=(1, .8, 1), head=(1, .45, 1), follow=(.4, 0, .19), drop=.020),
        'Jog': dict(up=(.25, .8, .3), side=(.5, .5, .3), fwd=(.7, .7, .5), trunk=(.8, 1, 1), swing=.38, neck=(.7, 1, .6), head=(.55, .2, .3), drop=.010),
        'Running': dict(up=(.25, .8, .3), side=(.5, .5, .3), fwd=(.7, .7, .5), trunk=(.8, 1, 1), swing=.38, neck=(.7, 1, .6), head=(.55, .2, .3), drop=.010)}
CH = [f'Bip01 {x}' for x in ('Spine', 'Spine1', 'Spine2', 'Spine3', 'Neck', 'Head')]
def keep(x, share):
    """x (n, ...) over one loop, last frame = first: the mean plus the given share of each harmonic."""
    f = np.fft.rfft(x[:-1], axis=0); k = np.zeros(len(f)); k[0] = 1; k[1:1 + len(share)] = share; y = np.fft.irfft(f * k.reshape(-1, *[1] * (x.ndim - 1)), len(x) - 1, axis=0); return np.concatenate([y, y[:1]])
def steady(R, share, n_harm=4):
    """World rotations of one joint: the turn away from the cycle's mean, scaled per world axis (nod x, tilt y, turn z)."""
    M = Ro.from_matrix(R[:-1]).mean(); v = (Ro.from_matrix(R) * M.inv()).as_rotvec(); return (Ro.from_rotvec(keep(v, (1,) * n_harm) * share) * M).as_matrix()
def upright(R, axis, share, n_harm=4):
    """Turns a joint by the least angle so that its bone (axis, in the joint's frame) keeps only `share` of its sideways swing. A trunk that leans forward and turns carries the head from side to side without any side lean."""
    d = np.einsum('nij,j->ni', R, axis / np.linalg.norm(axis)); x = keep(d[:, 0], (share,) * n_harm); e = d.copy(); e[:, 1:] *= np.sqrt((1 - x ** 2) / (1 - d[:, 0] ** 2))[:, None]; e[:, 0] = x
    a = np.cross(d, e); l = np.linalg.norm(a, axis=1, keepdims=True); return Ro.from_rotvec(a / np.maximum(l, 1e-12) * np.arcsin(np.clip(l, 0, 1))).as_matrix() @ R
def calm(name, R, root, feet, fk):
    """feet: the Planter (names, leg IK). Returns R, root and prints what the legs had to give."""
    c = CALM[name]; ix, BR = feet.ix, feet.BR; p = fk(R, root); R = R.copy(); root = root.copy(); want = {k: (p[:, ix[f'Bip01 {k} Foot']].copy(), R[:, ix[f'Bip01 {k} Foot']] @ BR[ix[f'Bip01 {k} Foot']].T, R[:, ix[f'Bip01 {k} Toe0']] @ BR[ix[f'Bip01 {k} Toe0']].T) for k in 'LR'}
    ch = ix['Bip01 Spine3']; old = R[:, ch].copy()
    for j, s in zip(CH, ('trunk',) * 4 + ('neck', 'head')):
        if c[s] != (1, 1, 1): R[:, ix[j]] = steady(R[:, ix[j]], c[s])
        if 'swing' in c and j != CH[-1]: up = CH[CH.index(j) + 1]; R[:, ix[j]] = upright(R[:, ix[j]], BR[ix[j]].T @ (feet.Bp[ix[up]] - feet.Bp[ix[j]]), c['swing'])
    if 'follow' in c: C = R[:, ch]; v = (Ro.from_matrix(C) * Ro.from_matrix(C[:-1]).mean().inv()).as_rotvec(); R[:, ix['Bip01 Head']] = Ro.from_rotvec(keep(v, (1, 1, 1)) * c['follow']).as_matrix() @ R[:, ix['Bip01 Head']]
    for k in 'LR': i = ix[f'Bip01 {k} Clavicle']; R[:, i] = R[:, ch] @ old.transpose(0, 2, 1) @ R[:, i]      # shoulders go with the chest, the arms below keep their direction
    for a, s in ((0, 'side'), (1, 'fwd'), (2, 'up')): root[:, a] = keep(root[:, a], c[s])
    root[:, 2] -= c['drop']; short = {}
    for k, (A, QF, QT) in want.items():
        R, over = feet.ik(R, root, k, A, QF, QT); short[k] = round(1000 * float(np.maximum(over, 0).max()), 1)
    R[-1], root[-1] = R[0], root[0]; q = fk(R, root); miss = {k: round(1000 * float(np.linalg.norm(q[:, ix[f'Bip01 {k} Foot']] - want[k][0], axis=1).max()), 2) for k in want}
    print('calm', name, 'leg too short mm', short, 'ankles moved mm', miss); return R, root
