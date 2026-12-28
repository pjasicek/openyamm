"""A steadier head in the gaits (user, 2026-12-23; limits in opus_wave/HEAD_BOB.md). Runs after the feet are planted (plant.py) and leaves them there: ankles, soles and toes of every frame are kept and the
legs are solved again under the calmer pelvis. Everything is done on harmonics of the cycle, so the loop closes and nothing can jerk. Arms, hands and sword keep their directions in space; only the shoulders move with the chest.
CALM: up / side / fwd = share of each harmonic (1st, 2nd, ...) of the pelvis' travel that stays, later ones go; trunk, neck, head = share that stays of (nod, tilt, turn) about the cycle's mean; swing = share that stays of the spine's sideways swing; follow = share of the chest's own (nod, tilt, turn) that the head takes on, where the donor's head does not turn at all; drop = metres the pelvis sits lower."""
import numpy as np
from scipy.spatial.transform import Rotation as Ro
CALM = {'Walking': dict(up=(.3, .38, .3), side=(.50, .5, .4), fwd=(1, 1, 1), trunk=(1, .6, 1), swing=.35, neck=(.8, .5, .8), head=(.55, .3, .5), drop=.034),
        'Running': dict(up=(.25, .62, .3), side=(.5, .5, .3), fwd=(.7, .7, .5), trunk=(.8, 1, 1), swing=.38, neck=(.7, 1, .6), head=(.55, .2, .3), drop=.012),
        'Sprint': dict(up=(.25, .52, .3), side=(.5, .5, .3), fwd=(.7, .7, .5), trunk=(.8, 1, 1), swing=.38, neck=(.7, 1, .6), head=(.55, .2, .3), drop=.024)}
CALM['Walk2'] = CALM['Walking'] | dict(drop=.024)
HOP = None                                                  # a runner's own up and down (clips_moves.bounce)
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
    c = CALM[name]; ix, BR = feet.ix, feet.BR; p = fk(R, root); R = R.copy(); root = root.copy(); want = {k: (p[:, ix[f'B_{k}_Foot']].copy(), R[:, ix[f'B_{k}_Foot']] @ BR[ix[f'B_{k}_Foot']].T, R[:, ix[f'B_{k}_Toe0']] @ BR[ix[f'B_{k}_Toe0']].T) for k in 'LR'}
    ch = ix['B_Spine2']; old = R[:, ch].copy()
    for j, s in (('B_Spine', 'trunk'), ('B_Spine1', 'trunk'), ('B_Spine2', 'trunk'), ('B_Neck', 'neck'), ('B_Head', 'head')):
        if c[s] != (1, 1, 1): R[:, ix[j]] = steady(R[:, ix[j]], c[s])
        if 'swing' in c and j != 'B_Head': up = {'B_Spine': 'B_Spine1', 'B_Spine1': 'B_Spine2', 'B_Spine2': 'B_Neck', 'B_Neck': 'B_Head'}[j]; R[:, ix[j]] = upright(R[:, ix[j]], BR[ix[j]].T @ (feet.Bp[ix[up]] - feet.Bp[ix[j]]), c['swing'])
    if 'follow' in c: C = R[:, ch]; v = (Ro.from_matrix(C) * Ro.from_matrix(C[:-1]).mean().inv()).as_rotvec(); R[:, ix['B_Head']] = Ro.from_rotvec(keep(v, (1, 1, 1)) * c['follow']).as_matrix() @ R[:, ix['B_Head']]
    for k in 'LR': i = ix[f'B_{k}_Clavicle']; R[:, i] = R[:, ch] @ old.transpose(0, 2, 1) @ R[:, i]      # shoulders go with the chest, the arms below keep their direction
    for a, s in ((0, 'side'), (1, 'fwd'), (2, 'up')): root[:, a] = keep(root[:, a], c[s])
    if HOP is not None: root[:, 2] = root[:-1, 2].mean() + HOP
    root[:, 2] -= c['drop']; short = {}
    for _ in range(4) if HOP is not None else ():          # a runner's pelvis sinks as far as his standing leg needs, the same in every frame
        o_ = max(float(feet.ik(R, root, k, *w)[1].max()) for k, w in want.items())
        if o_ < .0003: break
        root[:, 2] -= o_ * 1.25; print('runner lower by mm', round(o_ * 1250))
    for k, (A, QF, QT) in want.items():
        R, over = feet.ik(R, root, k, A, QF, QT); short[k] = round(1000 * float(np.maximum(over, 0).max()), 1)
    R[-1], root[-1] = R[0], root[0]; q = fk(R, root); miss = {k: round(1000 * float(np.linalg.norm(q[:, ix[f'B_{k}_Foot']] - want[k][0], axis=1).max()), 2) for k in want}
    print('calm', name, 'leg too short mm', short, 'ankles moved mm', miss); return R, root
