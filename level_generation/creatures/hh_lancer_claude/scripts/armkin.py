"""Arm metrics exactly as claude_shared/gates/run_gates.py rig_gates computes them (numpy, no mathutils), and the
forearm-twist rebake used after a hand's world rotation is changed.

metrics(body, W, side) -> dict of arrays over frames: wrist_flexion, wrist_roll, forearm_roll (twist bone),
forearm_roll_raw, elbow_flex, elbow_plane, upper_arm_roll. W: (T, N, 4, 4) world matrices.
"""
import numpy as np

from fistkit import mat_to_quat


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-15)


def axes(m):
    return m[..., :3, :3] / np.maximum(np.linalg.norm(m[..., :3, :3], axis=-2, keepdims=True), 1e-15)


def angle(a, b):
    return np.degrees(np.arccos(np.clip(np.sum(unit(a) * unit(b), axis=-1), -1, 1)))


def swing_twist(matrix, axis):
    q = mat_to_quat(matrix)                            # xyzw
    tw = 2 * np.arctan2(np.sum(q[..., :3] * unit(axis), axis=-1), q[..., 3])
    tw = (tw + np.pi) % (2 * np.pi) - np.pi
    swing = angle(np.einsum('...ij,j->...i', matrix, unit(axis)), axis)
    return swing, np.degrees(tw)


class Arm:
    def __init__(self, body, side):
        self.b = body; n = body.names; R = body.glb.rest
        self.side = side
        self.u, self.f, self.h = (n[f'B_{side}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand'))
        self.tw = n.get(f'B_{side}_ForearmTwist')
        self.ru = unit(R[self.f][:3, 3] - R[self.u][:3, 3]); self.rf = unit(R[self.h][:3, 3] - R[self.f][:3, 3])
        self.ur, self.fr, self.hr = axes(R[self.u]), axes(R[self.f]), axes(R[self.h])
        self.tr = axes(R[self.tw]) if self.tw is not None else None
        fing = [n[f'B_{side}_Finger{i}'] for i in range(5)]
        self.axis_h = unit(R[fing, :3, 3].mean(0) - R[self.h][:3, 3])
        self.parent_u = body.parents[self.u]

    def metrics(self, W):
        R = self.b.glb.rest
        up, fp, hp = axes(W[:, self.u]), axes(W[:, self.f]), axes(W[:, self.h])
        u = unit(W[:, self.f, :3, 3] - W[:, self.u, :3, 3]); f = unit(W[:, self.h, :3, 3] - W[:, self.f, :3, 3])
        hinge = unit(np.einsum('tij,j->ti', up, np.array([0., 0, -1])))
        flex = np.degrees(np.arctan2(np.sum(hinge * np.cross(u, f), axis=1), np.sum(u * f, axis=1)))
        out = {'elbow_flex': flex,
               'elbow_plane': np.abs(np.degrees(np.arcsin(np.clip(np.sum(f * hinge, axis=1), -1, 1))))}
        _, out['forearm_roll_raw'] = swing_twist(np.swapaxes(up @ self.ur.T @ self.fr, -1, -2) @ fp, self.fr.T @ self.rf)
        if self.tw is not None:
            tp = axes(W[:, self.tw])
            _, out['forearm_roll'] = swing_twist(np.swapaxes(up @ self.ur.T @ self.tr, -1, -2) @ tp,
                                                 self.tr.T @ self.rf)
            neutral_h = tp @ self.tr.T @ self.hr
        else:
            neutral_h = fp @ self.fr.T @ self.hr
        out['wrist_flexion'], out['wrist_roll'] = swing_twist(np.swapaxes(neutral_h, -1, -2) @ hp,
                                                              self.hr.T @ self.axis_h)
        pa = axes(W[:, self.parent_u]); par = axes(R[self.parent_u])
        _, out['upper_arm_roll'] = swing_twist(np.swapaxes(pa @ par.T @ self.ur, -1, -2) @ up, self.ur.T @ self.ru)
        return out

    def hand_roll(self, Wt):
        """Total roll of the hand about its finger axis relative to the forearm (degrees), one frame."""
        fp, hp = axes(Wt[self.f]), axes(Wt[self.h])
        return swing_twist(np.swapaxes(fp @ self.fr.T @ self.hr, -1, -2) @ hp, self.hr.T @ self.axis_h)[1]

    def twist_world(self, Wt, share):
        """World rotation of the forearm-twist bone carrying `share` of the hand roll about the forearm axis."""
        from fistkit import axis_angle
        fp = axes(Wt[self.f])
        tau = np.radians(self.hand_roll(Wt))
        axis_w = fp @ self.fr.T @ self.rf          # forearm direction (world) in the rest relation
        return axis_angle(axis_w, share * tau) @ fp @ self.fr.T @ self.tr


def rebake_twist(P, ti, arm, share=0.6):
    if arm.tw is None:
        return
    P.set_world_rot(ti, arm.tw, arm.twist_world(P.W[ti], share))
