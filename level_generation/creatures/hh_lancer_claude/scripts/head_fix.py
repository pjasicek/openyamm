"""Head clearance per frame (playbook: gob2 `clip_timing.py head_fix`), measured exactly as the shared gate's
head_penetration_mm (head vertices weighted > 0.7 to B_Head above the neck + 1.5 cm, against the spine, clavicle and
arm skin; gatesdf.ExactSigned with whole-mesh components).

Per frame where the head is deeper than the target, the cheapest correction that clears it is chosen from: chin up or
down (neck pitch), head pitch, and each clavicle lowered (rotation about the chest's forward axis); the chosen angles
are spread over +-2 frames, smoothed, applied, and the clip is re-measured (a second pass raises what is still deep).
"""
import numpy as np

from fistkit import axis_angle
from gatesdf import ExactSigned

DEG = np.pi / 180


class HeadGate:
    def __init__(self, body):
        m = body.mesh
        self.b = body
        head = m.weight(['B_Head']) > .7
        neckz = body.glb.rest[body.names['B_Neck'], 2, 3]
        self.head = np.flatnonzero(head & (m.rest[:, 2] > neckz + .015))
        obst = m.weight(['B_Spine*', 'B_*_Clavicle', 'B_*_UpperArm*', 'B_*_Forearm*', 'B_*_Hand', 'B_*_Finger*']) > .3
        self.faces = m.faces[obst[m.faces].all(1)]

    def depth(self, W):
        pts = self.b.skin(W)
        ex = ExactSigned(pts, self.faces, self.b.mesh.faces)
        return max(0.0, -float(ex.signed(pts[self.head]).min())) * 1000


def _candidates(P, ti, kind, ang):
    """World rotation (node, matrix) for one correction kind at angle ang (radians)."""
    n = P.b.names
    sp = P.rotw(ti, n['B_Spine2'])
    if kind == 'neck':
        return n['B_Neck'], axis_angle(sp[:, 0], ang)
    if kind == 'head':
        return n['B_Head'], axis_angle(sp[:, 0], ang)
    if kind in ('clav_L', 'clav_R'):
        return n[f'B_{kind[-1]}_Clavicle'], axis_angle(sp[:, 1], ang)
    if kind == 'neck_z':                   # neck turned about the chest's up/long axis
        return n['B_Neck'], axis_angle(sp[:, 2], ang)
    if kind == 'neck_y':
        return n['B_Neck'], axis_angle(sp[:, 1], ang)
    raise ValueError(kind)


def _apply(P, ti, kind, ang):
    if abs(ang) < 1e-9:
        return
    if kind == 'chin':                     # neck and head pitched together (half each)
        _apply(P, ti, 'neck', ang / 2); _apply(P, ti, 'head', ang / 2)
        return
    if kind == 'clav_both':                # both clavicles, mirrored
        _apply(P, ti, 'clav_L', ang); _apply(P, ti, 'clav_R', -ang)
        return
    i, R = _candidates(P, ti, kind, ang)
    P.set_world_rot(ti, i, R @ P.rotw(ti, i))


def head_fix(P, gate, cfg, log):
    """cfg: {'window': [t0, t1], 'target_mm': 8, 'kinds': {kind: max_deg}, 'cost': {kind: weight}}"""
    import copy
    times = P.times
    t0, t1 = cfg.get('window', [times[0], times[-1]])
    target = cfg.get('target_mm', 8.0)
    kinds = cfg.get('kinds', {'neck': 30, 'head': 20, 'chin': 50, 'clav_L': 20, 'clav_R': 20, 'clav_both': 20,
                              'neck_z': 30})
    cost = cfg.get('cost', {'neck': 1.0, 'head': 1.2, 'chin': 0.9, 'clav_L': 1.5, 'clav_R': 1.5, 'clav_both': 2.2,
                            'neck_z': 1.1})
    frames = [k for k, t in enumerate(times) if t0 - 1e-9 <= t <= t1 + 1e-9]
    corr = {kd: np.zeros(len(times)) for kd in set(kinds) | {'chin', 'neck_z'}}
    for rnd in range(cfg.get('rounds', 3)):
        need = []
        for k in frames:
            d = gate.depth(P.W[k])
            if d > target:
                need.append((k, d))
        log.append({'round': rnd, 'deep': [(round(float(times[k]), 3), round(d, 1)) for k, d in need]})
        if not need:
            break
        add = {kd: np.zeros(len(times)) for kd in corr}
        for k, d0 in need:
            best = None
            for kd, mx in kinds.items():
                for sgn in (1, -1):
                    for a in np.arange(4, mx + 0.1, 4):
                        trial = copy.deepcopy(P.loc['r'][k]), P.W[k].copy()
                        _apply(P, k, kd, sgn * a * DEG)
                        d = gate.depth(P.W[k])
                        P.loc['r'][k] = trial[0]; P.refresh(k)
                        if d <= target - 1.0:
                            c = cost[kd] * a
                            if best is None or c < best[0]:
                                best = (c, kd, sgn * a)
                            break
                        if d > d0 + 2:          # wrong direction
                            break
            if best is None:                       # two corrections together (2-D grid, cheapest that clears)
                for ka, kb in cfg.get('pairs', [['chin', 'neck_z']]):
                    for a in np.arange(-32, 33, 8):
                        for c in np.arange(-32, 33, 8):
                            if a == 0 and c == 0:
                                continue
                            saved = P.loc['r'][k].copy()
                            _apply(P, k, ka, a * DEG); _apply(P, k, kb, c * DEG)
                            d = gate.depth(P.W[k])
                            P.loc['r'][k] = saved; P.refresh(k)
                            if d <= target - 1.0:
                                cc = cost.get(ka, 1) * abs(a) + cost.get(kb, 1) * abs(c)
                                if best is None or cc < best[0]:
                                    best = (cc, (ka, kb), (a, c))
                if best is not None:
                    add[best[1][0]][k] = best[2][0]; add[best[1][1]][k] = best[2][1]
                    continue
                log.append({'frame': round(float(times[k]), 3), 'unsolved': round(d0, 1)})
                continue
            add[best[1]][k] = best[2]
        for kd in corr:
            a = add[kd]
            # spread +-2 frames (largest magnitude keeps its sign), then smooth
            spread = a.copy()
            for k in range(len(a)):
                lo, hi = max(0, k - 2), min(len(a), k + 3)
                j = lo + int(np.argmax(np.abs(a[lo:hi])))
                spread[k] = a[j]
            sm = np.convolve(np.pad(spread, 3, mode='edge'), np.array([1, 2, 3, 4, 3, 2, 1]) / 16, mode='valid')
            add[kd] = sm
        for k in range(len(times)):
            for kd in corr:
                if abs(add[kd][k]) > 1e-6:
                    _apply(P, k, kd, add[kd][k] * DEG)
                    corr[kd][k] += add[kd][k]
    log.append({'max_deg': {kd: round(float(np.abs(v).max()), 1) for kd, v in corr.items()}})
    return corr
