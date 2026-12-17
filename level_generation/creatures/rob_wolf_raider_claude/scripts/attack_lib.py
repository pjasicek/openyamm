"""A captured one-handed slash of the RPG humanoid set retargeted onto the rider's right arm (fix lane rob_fix_anim,
2026-12-12: the r6 AttackMelee turned the scimitar in the fist instead of swinging the arm).

Retarget: chest-relative, rest-referenced world-rotation copy. Our rest is q_b @ R_src[b] (dump 'rig_offsets'), so the
source bone's world rotation carried to our bone is T_b = Rw_src[b] @ O_b with O_b = R_src[b]^T @ rest[b]; the right
arm (clavicle, upper arm, forearm, hand) takes T_chest^T @ T_b relative to our B_Spine2, so the arm moves against the
chest as the source's does whatever the seated trunk does. Exact at rest.

Module use (rider_clips_solve.py, ATT_MODE=lib): Src(npz, clip).rel(s, bone) -> chest-relative 3x3 at source time s.
CLI (candidate analysis on the AttackMelee wolf poses, carry trunk, source time scaled onto 0.8 s):
  python3 attack_lib.py <src npz> [clip ...]   -> per clip: hand travel, tip arc, blow time, blade-forearm angle at
                                                  the blow, tip lowest/highest against the shoulder, rolls"""
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rider_fk as F  # noqa: E402

N = HERE.parent
ARM = ['B_R_Clavicle', 'B_R_UpperArm', 'B_R_Forearm', 'B_R_Hand']
CHEST = 'B_Spine2'


class Src:
    def __init__(self, npz, clip, rig):
        S = np.load(npz)
        self.names = [str(x) for x in S['names']]
        self.si = {n: i for i, n in enumerate(self.names)}
        self.Rw = S['R_' + clip]
        self.Hw = S['H_' + clip]
        self.nf = len(self.Rw)
        self.dur = (self.nf - 1) / 30.0
        offs = rig.D['rig_offsets']
        offs = offs.item() if offs.shape == () else offs
        offs = json.loads(offs) if isinstance(offs, str) else offs
        # direct world-rotation copy: our rest frames are the source frames swung onto our segments (same bone axis
        # and roll convention), so the source world rotation is used as is (O = identity); offs kept for reference
        self.offs = offs
        self.O = {b: np.eye(3) for b in ARM + [CHEST]}

    def _rel_f(self, f, b):
        Tc = self.Rw[f, self.si[CHEST]] @ self.O[CHEST]
        Tb = self.Rw[f, self.si[b]] @ self.O[b]
        return Tc.T @ Tb

    def rel(self, s, b):
        x = float(np.clip(s * 30.0, 0, self.nf - 1))
        i = min(int(np.floor(x)), self.nf - 2)
        return F.slerp_R(self._rel_f(i, b), self._rel_f(i + 1, b), x - i)

    def spine_twist(self, s):
        """Source chest yaw against the pelvis about the pelvis up axis (deg), for a share on our trunk."""
        x = float(np.clip(s * 30.0, 0, self.nf - 1))
        f = int(round(x))
        Rp, Rc = self.Rw[f, self.si['B_Pelvis']], self.Rw[f, self.si[CHEST]]
        Rp0, Rc0 = self.Rw[0, self.si['B_Pelvis']], self.Rw[0, self.si[CHEST]]
        D = (Rp.T @ Rc) @ (Rp0.T @ Rc0).T
        q = F.quat(D)
        return float(np.degrees(2 * np.arctan2(q[3], q[0])))


def apply_arm(R, wolf, P, basis, rels):
    """Set the right arm's world rotations from chest-relative rotations rels[b]."""
    for b in ARM:
        i = R.i(b)
        basis[i] = R.set_world_rot(P, basis, i, P[R.i(CHEST)][:3, :3] @ rels[b])
        P = R.fk(wolf, basis)
    return P


def blade_dir(R, P):
    return P[R.i('Sword')][:3, :3][:, 1]


def analyse(npz, clips):
    R = F.Rig()
    nf = R.nframes('AttackMelee')
    sw, ha, fa = R.i('Sword'), R.i('B_R_Hand'), R.i('B_R_Forearm')
    for c in clips:
        src = Src(npz, c, R)
        tips, hands, fdirs, bdirs = [], [], [], []
        for f in range(nf):
            t = f / R.fps
            s = t / ((nf - 1) / R.fps) * src.dur
            wolf = R.wolf_pose('AttackMelee', f)
            basis = R.carry.copy()
            P = R.fk(wolf, basis)
            Rf = P[R.i('B_Rider')][:3, :3] @ R.rest[R.i('B_Rider')][:3, :3].T
            P = apply_arm(R, wolf, P, basis, {b: src.rel(s, b) for b in ARM})
            sh = P[R.i('B_R_UpperArm')][:3, 3]
            M = P[sw]
            tips.append(Rf.T @ (M[:3, :3] @ [0, 2.3, 0] + M[:3, 3] - sh))
            hands.append(Rf.T @ (P[ha][:3, 3] - sh))
            fdirs.append(Rf.T @ (P[ha][:3, 3] - P[fa][:3, 3]))
            bdirs.append(Rf.T @ blade_dir(R, P))
        tips, hands = np.array(tips), np.array(hands)
        sp = np.linalg.norm(np.diff(tips, axis=0), axis=1)
        blow = int(sp.argmax())
        fd = fdirs[blow] / np.linalg.norm(fdirs[blow])
        ang = float(np.degrees(np.arccos(np.clip(fd @ bdirs[blow], -1, 1))))
        print(f'{c:22s} hand path {np.linalg.norm(np.diff(hands, axis=0), axis=1).sum():.2f} '
              f'tip path {sp.sum():.2f} blow f{blow} ({blow / R.fps:.2f}s) blade-forearm {ang:.0f} deg '
              f'tip z max {tips[:, 2].max():.2f} min {tips[:, 2].min():.2f} '
              f'tip at blow (x left,y back,z up) {np.round(tips[blow], 2).tolist()}')


if __name__ == '__main__':
    analyse(sys.argv[1], sys.argv[2:] or [k[2:] for k in np.load(sys.argv[1]).files if k.startswith('R_')])
