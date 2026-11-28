"""Two-hand support grip with a whole-clip arm solve (playbook: armik.py global choice).

The support fist (grip_polish.py: hand-in-prop X at the reference station + finger rotations) may slide along the
rail axis by s and roll about the rail by rho; the elbow swivels by phi about the shoulder-wrist line. Per frame
every (s, rho, phi) state is scored with the shared gate's own arm metrics (armkin.py; wrist swing, wrist roll after a
0.6 forearm-twist share, twist, upper-arm roll, true hinge so no elbow plane error or hyperextension), plus distance
from the library's own support point (the authored hand projected on the rail) and from the authored elbow; a Viterbi
pass over the whole clip adds continuity, so the hand neither flips nor slides back and forth. Then the arm is set by
construction (upper arm, forearm, hand world rotations, twist bone rebaked).
"""
import numpy as np

from fistkit import axis_angle, mat_to_quat, rg
from armkin import Arm, swing_twist, unit, axes

DEG = np.pi / 180


def _frame(x, h):
    """Orthonormal frame with columns x, h' (h made perpendicular to x), x cross h'."""
    x = unit(x)
    h = unit(h - np.sum(h * x, axis=-1, keepdims=True) * x)
    return np.stack([x, h, np.cross(x, h)], axis=-1)


class SupportArm:
    def __init__(self, body, side, X, rail_axis, rail_point, cfg):
        self.b = body; self.side = side; self.arm = Arm(body, side)
        self.X = np.asarray(X); self.a = unit(np.asarray(rail_axis, float)); self.c0 = np.asarray(rail_point, float)
        self.cfg = cfg
        R = body.glb.rest; a = self.arm
        self.Lu = np.linalg.norm(R[a.f][:3, 3] - R[a.u][:3, 3]); self.Lf = np.linalg.norm(R[a.h][:3, 3] - R[a.f][:3, 3])
        h_rest = a.ur @ np.array([0., 0, -1])
        self.Brest = _frame(a.ru, h_rest)            # upper arm: direction + hinge
        self.Arest = _frame(a.rf, h_rest)            # forearm: direction + hinge (pure hinge joint)
        self.s_vals = np.arange(cfg.get('s_lo', -0.06), cfg.get('s_hi', 0.06) + 1e-9, cfg.get('s_step', 0.015))
        self.r_vals = np.arange(-cfg.get('rho', 30), cfg.get('rho', 30) + 0.1, cfg.get('rho_step', 10)) * DEG
        self.p_vals = np.arange(-cfg.get('phi', 70), cfg.get('phi', 70) + 0.1, cfg.get('phi_step', 7)) * DEG

    def hand_target(self, M, s, rho):
        T = np.eye(4); T[:3, :3] = axis_angle(self.a, rho); T[:3, 3] = self.c0 - T[:3, :3] @ self.c0 + self.a * s
        return M @ T @ self.X

    def states(self, P, ti, M, s_auth, avoid=None):
        """Unary costs and arm matrices for every (s, rho, phi) at frame ti."""
        a = self.arm; W = P.W[ti]
        S = W[a.u, :3, 3]; E0 = W[a.f, :3, 3]
        Pa = axes(W[a.parent_u]); Par = axes(self.b.glb.rest[a.parent_u])
        cfg = self.cfg
        out = []
        for s in self.s_vals:
            bad_s = 0.0
            if avoid is not None:                       # (other hand's station along the axis, minimum gap)
                here = (self.X[:3, 3] + self.a * s) @ self.a
                gap = abs(here - avoid[0])
                bad_s = 1e4 * max(0.0, avoid[1] - gap) * 100
            for rho in self.r_vals:
                H = self.hand_target(M, s, rho)
                w = H[:3, 3]; Hr = axes(H)
                d = np.linalg.norm(w - S)
                n = (w - S) / d
                reach = d <= self.Lu + self.Lf - 0.002 and d > abs(self.Lu - self.Lf) + 0.002
                dd = min(d, self.Lu + self.Lf - 0.002)
                x = (self.Lu ** 2 - self.Lf ** 2 + dd ** 2) / (2 * dd)
                r = np.sqrt(max(self.Lu ** 2 - x ** 2, 1e-12))
                c = S + n * x
                ref = E0 - c; ref -= (ref @ n) * n
                ref = unit(ref) if np.linalg.norm(ref) > 1e-9 else unit(np.cross(n, [0, 0, 1]))
                for phi in self.p_vals:
                    e = c + r * (axis_angle(n, phi) @ ref)
                    u = unit(e - S); f = unit(w - e)
                    h = unit(np.cross(u, f))
                    if a.side == 'L' and False:
                        h = -h
                    # B_* hinge is local -Z: flex = atan2(h . (u x f), u . f) > 0 with h = u x f
                    Up = _frame(u, h) @ self.Brest.T @ a.ur
                    Fp = _frame(f, h) @ self.Arest.T @ a.fr
                    _, tau = swing_twist((Fp @ a.fr.T @ a.hr).T @ Hr, a.hr.T @ a.axis_h)
                    share = cfg.get('share', 0.6)
                    Tw = axis_angle(Fp @ a.fr.T @ a.rf, share * tau * DEG) @ Fp @ a.fr.T @ a.tr
                    wf, wr = swing_twist((Tw @ a.tr.T @ a.hr).T @ Hr, a.hr.T @ a.axis_h)
                    _, uar = swing_twist((Pa @ Par.T @ a.ur).T @ Up, a.ur.T @ a.ru)
                    flex = np.degrees(np.arccos(np.clip(u @ f, -1, 1)))
                    cost = (cfg.get('w_wf', 0.04) * wf + 50 * max(0, wf - cfg.get('wf_max', 55)) ** 2
                            + 50 * max(0, abs(wr) - cfg.get('wr_max', 40)) ** 2
                            + 50 * max(0, abs(share * tau) - 85) ** 2
                            + cfg.get('w_uar', 0.02) * abs(uar) + 50 * max(0, abs(uar) - cfg.get('uar_max', 55)) ** 2
                            + 50 * max(0, flex - 145) ** 2
                            + cfg.get('w_phi', 0.03) * abs(phi / DEG)
                            + cfg.get('w_s', 60) * abs(s - s_auth) + cfg.get('w_rho', 0.04) * abs(rho / DEG)
                            + bad_s + (0 if reach else 1e5))
                    out.append((cost, s, rho, phi, Up, Fp, Hr, Tw, wf, wr, uar))
        return out

    def solve(self, P, frames, Ms, s_auth, log, avoid=None):
        cfg = self.cfg
        all_states = [self.states(P, ti, Ms[k], s_auth[k], None if avoid is None else avoid[k])
                      for k, ti in enumerate(frames)]
        n = len(all_states[0])
        key = np.array([[st[1], st[2], st[3]] for st in all_states[0]])
        trans = (cfg.get('t_s', 400) * np.abs(key[:, None, 0] - key[None, :, 0])
                 + cfg.get('t_rho', 0.3) * np.abs(key[:, None, 1] - key[None, :, 1]) / DEG
                 + cfg.get('t_phi', 0.15) * np.abs(key[:, None, 2] - key[None, :, 2]) / DEG
                 # forge2: optional quadratic terms (per mm^2 / deg^2): a linear cost prices one big jump the same
                 # as a smooth move of the same size; these prefer the smooth move
                 + cfg.get('t_s2', 0.0) * ((key[:, None, 0] - key[None, :, 0]) * 1000) ** 2
                 + cfg.get('t_rho2', 0.0) * ((key[:, None, 1] - key[None, :, 1]) / DEG) ** 2
                 + cfg.get('t_phi2', 0.0) * ((key[:, None, 2] - key[None, :, 2]) / DEG) ** 2)
        acc = np.array([st[0] for st in all_states[0]]); back = []
        t_wr2 = cfg.get('t_wr2', 0.0)    # forge2: quadratic cost of the wrist-roll change between frames (per deg^2):
        wr_prev = np.array([st[9] for st in all_states[0]])   # an arm that flips between two configurations (the
        for k in range(1, len(frames)):                      # twist jumping 160 deg in one frame) unwinds instead
            tot = acc[:, None] + trans
            if t_wr2:
                wr = np.array([st[9] for st in all_states[k]])
                tot = tot + t_wr2 * ((wr_prev[:, None] - wr[None, :] + 180) % 360 - 180) ** 2
                wr_prev = wr
            j = np.argmin(tot, axis=0); back.append(j)
            acc = tot[j, np.arange(n)] + np.array([st[0] for st in all_states[k]])
        path = [int(np.argmin(acc))]
        for j in reversed(back):
            path.append(int(j[path[-1]]))
        path = path[::-1]
        chosen = [all_states[k][i] for k, i in enumerate(path)]
        log.update({'s_mm': [round(c[1] * 1000, 1) for c in chosen][::4],
                    'rho_deg': [round(c[2] / DEG, 1) for c in chosen][::4],
                    'phi_deg': [round(c[3] / DEG, 1) for c in chosen][::4],
                    'wrist_flex_max': round(max(c[8] for c in chosen), 1),
                    'wrist_roll_max': round(max(abs(c[9]) for c in chosen), 1),
                    'upper_arm_roll_max': round(max(abs(c[10]) for c in chosen), 1),
                    'unary_max': round(max(c[0] for c in chosen), 2)})
        return chosen

    def apply(self, P, ti, st, wfade=1.0):
        a = self.arm
        _, s, rho, phi, Up, Fp, Hr, Tw, *_ = st
        targets = [(a.u, Up), (a.f, Fp), (a.h, Hr)]
        if a.tw is not None:
            targets.append((a.tw, Tw))
        for i, Rw in targets:
            if wfade >= 1:
                P.set_world_rot(ti, i, Rw)
            else:
                q0 = mat_to_quat(P.rotw(ti, i)); q1 = mat_to_quat(Rw)
                if q0 @ q1 < 0:
                    q1 = -q1
                q = (1 - wfade) * q0 + wfade * q1
                P.set_world_rot(ti, i, rg.rotation(q / np.linalg.norm(q)))
