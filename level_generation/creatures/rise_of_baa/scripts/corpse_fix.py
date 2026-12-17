#!/usr/bin/env python3
"""Corpse fixes on a creature GLB's Death and Dead clips (audit fix lane F2, 2026-12-12), in two steps so a project's
build can re-apply them byte for byte:

    corpse_fix.py solve <in.glb> <spec.json> <keys.json>     solve the spec's operations on in.glb, write the keys
    corpse_fix.py apply <in.glb> <out.glb> <keys.json>       write the keys into a copy (idempotent: an input that
                                                             already carries them gives the same bytes)

Only animation channels change (new accessors appended), plus optional new socket nodes (unskinned, identity rest,
appended to the node list as a child of a body joint) for props that must settle on the corpse. The corpse pose is
Dead's first frame; every Dead key gets the solved pose (Dead is static). Death converges to it over a blend window
before its last key (smoothstep), so Death's last frame and Dead agree:
  - body joints: delta mode, Death keeps its own motion and adds the Dead correction by the window's weight;
  - props and sockets, and joints named in match_dead: absolute mode, the local transform eases to the Dead one.
Props are measured with their attachment geometry (bound model on the node, as the engine attaches it).

spec.json:
{
  "death": "Death", "dead": "Dead", "blend": 0.5,              # window length (s) before Death's last key
  "add_nodes": [{"name": "Socket_Shield", "parent": "B_Spine2", "joint": true}],
  "props": [{"node": "Staff", "model": "worlds/mm7/models/mm7_m274_staff.glb"}],   # assets_dev-relative or absolute
  "ops": [
    {"op": "rotate", "joint": "B_R_UpperArm", "axis": [0, 0, 1], "deg": 30},   # world axis through the joint
    {"op": "lower_chain", "joint": "B_L_Thigh", "max_deg": 40},  # turn the joint so its subtree's lowest point
                                                                 # meets the floor (smallest angle, about the
                                                                 # horizontal axis that lowers that point)
    {"op": "lift_chain", "joint": "B_L_Thigh", "max_deg": 40},   # the reverse: its subtree's lowest point onto the floor
                                                                 # ("reach": "B_L_Calf": that subtree's lowest point)
    {"op": "ground"},                       # root joints moved vertically: the body's lowest point on the floor
                                            # ("parts": ["torso", "pelvis"]: those groups' lowest point)
    {"op": "turn_body", "axis": [1, 0, 0], "deg": -10, "pivot": "lowest"},   # root joints turned about a world axis
    {"op": "match_dead", "joints": ["Tail*"]},                   # Death eases into Dead's own pose (pop fix;
                                                                  # "start"/"end": s, the easing window)
    {"op": "prop_rest", "node": "Staff", "blend": 0.7},         # lay the prop flat on the floor about the grip
    {"op": "worn_rest", "node": "Socket_Shield"},                # settle a worn prop onto the body under it
    {"op": "drape", "joints": ["Robe_*_0"], "above": "B_Pelvis"},   # skirt strips over the legs and onto the floor
    {"op": "release", "hand": "B_L_Hand", "amount": 0.8},         # the fingers open as the prop leaves the path
    {"op": "death_lift"}                                          # last: lift the roots where Death dips under
  ]
}
Every op solves on the result of the previous ones.
"""
import argparse
import copy
import fnmatch
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared' / 'floor'))
import corpse_check as cc  # noqa: E402
from glb_pose import Glb, Model, matrix_quaternion, quaternion_matrix, slerp  # noqa: E402

REPO = cc.REPO
UP = np.array([0.0, 1.0, 0.0])


def qmul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return np.array([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz])


def qinv(q):
    return np.array([-q[0], -q[1], -q[2], q[3]]) / float(np.dot(q, q))


def rot(axis, deg):
    axis = np.asarray(axis, float)
    axis = axis / np.linalg.norm(axis)
    a = math.radians(deg)
    K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K


def smoothstep(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def add_nodes(glb, specs):
    """Sockets (identity rest under a body joint). With "joint": true the socket also joins every skin that holds its
    parent, with the parent's inverse bind matrix (same bind pose; no vertex weighs on it), so the review viewers'
    attach_prop can merge a prop onto it."""
    names = [n.get('name', '') for n in glb.json['nodes']]
    for s in specs or []:
        if s['name'] in names:
            continue
        parent = names.index(s['parent'])
        glb.json['nodes'].append({'name': s['name']})
        new = len(glb.json['nodes']) - 1
        glb.json['nodes'][parent].setdefault('children', []).append(new)
        names.append(s['name'])
        if s.get('joint'):
            for skin in glb.json.get('skins', []):
                if parent not in skin['joints']:
                    continue
                ibm = glb.accessor(skin['inverseBindMatrices']).reshape(-1, 16)
                row = ibm[skin['joints'].index(parent)][None, :]
                skin['joints'].append(new)
                skin['inverseBindMatrices'] = glb.append_accessor(np.vstack([ibm, row]), 'MAT4')


class Solver:
    def __init__(self, glb, spec):
        self.spec = spec
        self.glb = glb
        add_nodes(glb, spec.get('add_nodes'))
        atts = [{'model': p['model'], 'node': p['node']} for p in spec.get('props', [])]
        ov = {p['model']: Path(p['model']) for p in spec.get('props', []) if Path(p['model']).is_absolute()}
        self.body = cc.Body(glb, atts, ov, spec.get('skin'))   # 'skin': the tier whose hidden parts stay out
        # Variants sharing a socket need one pose. Keep the primary shape for orientation,
        # but check the full set of vertices against the floor throughout the fall.
        sockets = {}
        for prop in self.body.props:
            primary = sockets.setdefault(prop['node'], prop)
            if prop is primary:
                prop['starts'] = [0]
            else:
                primary['starts'].append(len(primary['V']))
                primary['T'] = np.vstack((primary['T'], prop['T'] + len(primary['V'])))
                primary['V'] = np.vstack((primary['V'], prop['V']))
        self.body.props = list(sockets.values())
        self.m = self.body.m
        self.names = self.body.names
        self.death, self.dead = spec.get('death', 'Death'), spec.get('dead', 'Dead')
        self.t_end = self.m.clip_times(self.death)[-1]
        self.blend = float(spec.get('blend', 0.5))
        self.targets = {}   # node -> {'trs': [T, R, S], 'mode': 'delta'|'abs', 't0': float, 'w': {t: w} or None}
        self.orig_dead = self.m.sample(self.dead, 0.0)
        self.tol = float(spec.get('floor_tolerance', 0.003))
        self.prop_start = 1e9

    # --- posing -------------------------------------------------------------------------------------------------
    def rest(self, k):
        return [x.copy() for x in self.m.rest[k]]

    def base_dead(self, k):
        return [x.copy() for x in self.orig_dead.get(k, self.m.rest[k])]

    def weight(self, k, t):
        tg = self.targets[k]
        t0 = tg['t0']
        w = float(smoothstep((t - t0) / max(tg.get('t1', self.t_end) - t0, 1e-6)))
        if tg.get('w'):
            ts = sorted(tg['w'])
            w = max(w, float(np.interp(t, ts, [tg['w'][x] for x in ts])))
        return w

    def hook(self, local, clip, t):
        for k, tg in self.targets.items():
            base = local.get(k, self.rest(k))
            if clip == self.dead:
                local[k] = [x.copy() for x in tg['trs']]
            elif clip == self.death:
                w = self.weight(k, t)
                T, R, S = tg['trs']
                if tg['mode'] == 'abs':
                    local[k] = [base[0] + w * (T - base[0]), slerp(base[1], R, w), base[2] + w * (S - base[2])]
                    if tg.get('rpivot') is not None:
                        # turn about a body point (in the node's own frame): it travels straight, so a large turn
                        # (a corpse rolled over) does not swing the body round the node's origin
                        pv = np.asarray(tg['rpivot'], float)
                        a_ = base[0] + quaternion_matrix(base[1]) @ (base[2] * pv)
                        b_ = T + quaternion_matrix(R) @ (S * pv)
                        local[k][0] = a_ + w * (b_ - a_) - quaternion_matrix(local[k][1]) @ (local[k][2] * pv)
                else:
                    od = self.base_dead(k)
                    dR = qmul(qinv(od[1]), R)
                    dR = dR / np.linalg.norm(dR)
                    ident = np.array([0.0, 0.0, 0.0, 1.0])
                    if np.dot(dR, ident) < 0:
                        dR = -dR
                    local[k] = [base[0] + w * (T - od[0]), qmul(base[1], slerp(ident, dR, w)), base[2]]
                post = tg.get('post', {}).get(round(float(t), 5))
                if post is not None:
                    local[k] = self.post_turn(local[k], *post)
                if tg.get('lift'):
                    lt = sorted(tg['lift'])
                    dy = np.array([np.interp(t, lt, [tg['lift'][x][c] for x in lt]) for c in range(3)])
                    local[k] = [local[k][0] + dy, local[k][1], local[k][2]]

    @staticmethod
    def post_turn(trs, axis_l, deg, pl):
        """trs turned by deg about axis_l through pl, both in the node's own frame (post-multiplied)."""
        T, R, S = trs
        L = np.eye(4)
        L[:3, :3] = quaternion_matrix(R) * S[None, :]
        L[:3, 3] = T
        D = np.eye(4)
        Rl = rot(axis_l, deg)
        D[:3, :3] = Rl
        D[:3, 3] = pl - Rl @ pl
        L2 = L @ D
        q = matrix_quaternion(L2[:3, :3] / S[None, :])
        if np.dot(q, R) < 0:
            q = -q
        return [L2[:3, 3].copy(), q, S.copy()]

    def pose(self, clip, t):
        return self.body.pose(clip, t, self.hook)

    def dead_local(self, k):
        if k in self.targets:
            return [x.copy() for x in self.targets[k]['trs']]
        return self.base_dead(k)

    def set_world(self, k, Wd, M_new, mode='delta', t0=None):
        """Target Dead local TRS of node k from its new world matrix (scale kept)."""
        par = self.m.parent[k]
        P = Wd[par] if par >= 0 else np.eye(4)
        L = np.linalg.inv(P) @ M_new
        S = self.dead_local(k)[2]
        R3 = L[:3, :3] / np.where(np.abs(S) > 1e-12, S, 1.0)[None, :]
        q = matrix_quaternion(R3)
        old = self.dead_local(k)[1]
        if np.dot(q, old) < 0:
            q = -q
        self.targets[k] = {'trs': [L[:3, 3].copy(), q, S], 'mode': mode,
                           't0': self.t_end - self.blend if t0 is None else t0, 'w': None}

    def subtree(self, k):
        out, st = set(), [k]
        while st:
            x = st.pop()
            out.add(x)
            st.extend(self.glb.json['nodes'][x].get('children', []))
        return out

    # --- ops ----------------------------------------------------------------------------------------------------
    def body_mask(self):
        # A separate cloth simulation can refit the panels to the grounded body afterwards.
        return ~np.isin(self.body.vlabel, ['prop', *self.spec.get('resimulate', [])])

    def op_drape(self, op):
        """Cloth strips (a skirt's joint chains: roots matching 'joints', fnmatch; with 'above': <joint> only those whose
        root lies above that joint, the skirt's front) lie on the body parts under them ('under' groups, default the
        legs) and the floor, instead of standing open over them or cutting through them. Down each chain every joint
        is aimed (smallest turn) at the point straight above or below its child's current place: the top of the parts
        there (their height map, widened by 'radius' cells of 'cell' model units for the strip's width) plus 'clear',
        or the floor plus 'clear'. Bone lengths stay; the strip follows the surface."""
        from scipy.ndimage import maximum_filter
        roots = [k for k in self.m.joints if any(fnmatch.fnmatch(self.names[k], g) for g in op['joints'])]
        q0 = self.pose(self.dead, 0.0)
        if op.get('above'):
            ya = q0['W'][self.names.index(op['above'])][1, 3]
            roots = [k for k in roots if q0['W'][k][1, 3] > ya]
        under = op.get('under', ['leg'])
        clear = float(op.get('clear', 0.01))
        cell = float(op.get('cell', 0.01))
        radius = int(op.get('radius', 3))
        vlab = np.array([lab.rsplit('_', 1)[0] if lab.endswith(('_L', '_R')) else lab for lab in self.body.vlabel])
        P = q0['X'][q0['vis'] & np.isin(vlab, under)]
        lo = P[:, [0, 2]].min(0) - 1.0
        ij = np.floor((P[:, [0, 2]] - lo) / cell).astype(np.int64)
        H = np.full(tuple(ij.max(0) + int(2.0 / cell) + 2), -np.inf)
        np.maximum.at(H, (ij[:, 0], ij[:, 1]), P[:, 1])
        H = maximum_filter(H, size=2 * radius + 1, mode='constant', cval=-np.inf)

        def surface(x):
            g = np.clip(np.floor((np.array([x[0], x[2]]) - lo) / cell).astype(np.int64), 0, np.array(H.shape) - 1)
            return max(float(H[g[0], g[1]]), 0.0) + clear
        for r in roots:
            chain = [r]
            while True:
                ch = [c for c in self.glb.json['nodes'][chain[-1]].get('children', []) if c in self.m.joints]
                if len(ch) != 1:
                    break
                chain.append(ch[0])
            out = []
            for i in range(len(chain) - 1):
                k, c = chain[i], chain[i + 1]
                W = self.pose(self.dead, 0.0)['W']
                J, C = W[k][:3, 3], W[c][:3, 3]
                L = float(np.linalg.norm(C - J))
                tgt = np.array([C[0], surface(C), C[2]])
                d0 = (C - J) / max(L, 1e-9)
                d1 = tgt - J
                if np.linalg.norm(d1) < 1e-9:
                    continue
                d1 = d1 / np.linalg.norm(d1)
                ax = np.cross(d0, d1)
                ang = math.degrees(math.atan2(np.linalg.norm(ax), float(d0 @ d1)))
                if np.linalg.norm(ax) < 1e-9 or ang < 0.2:
                    out.append(0.0)
                    continue
                Rw = np.eye(4)
                Rw[:3, :3] = rot(ax / np.linalg.norm(ax), ang)
                M = np.eye(4)
                M[:3, 3] = J
                Mi = np.eye(4)
                Mi[:3, 3] = -J
                self.set_world(k, W, M @ Rw @ Mi @ W[k], t0=self.t0(op))
                out.append(ang if tgt[1] > C[1] else -ang)
            print(f"drape {self.names[r]}: " + ' '.join(f'{a_:+.0f}' for a_ in out) + ' deg')

    def op_gather(self, op):
        """A robe's hem gathered: single skirt joints (fnmatch 'joints', e.g. ["B_Skirt*"]) each turned (smallest turn
        about its own origin) so the far part of its panel (the 'far' share of its vertices farthest from the joint,
        default 0.3) moves 'amount' (default 0.6) of the way toward the body's long axis, from 'axis_from' (a joint,
        default B_Pelvis) through the middle of 'axis_to' (joints, default the feet), kept 'clear' above the floor:
        the hem closes over the legs instead of standing open with the hollow inside in view."""
        import fnmatch as fm
        q = self.pose(self.dead, 0.0)
        W, X, vis = q['W'], q['X'], q['vis']
        a0 = W[self.names.index(op.get('axis_from', 'B_Pelvis'))][:3, 3]
        a1 = np.mean([W[self.names.index(n)][:3, 3] for n in op.get('axis_to', ['B_L_Foot', 'B_R_Foot'])], axis=0)
        ax = (a1 - a0) / np.linalg.norm(a1 - a0)
        amount = float(op.get('amount', 0.6))
        far = float(op.get('far', 0.3))
        clear = float(op.get('clear', 0.01))
        for k in [j for j in self.m.joints if any(fm.fnmatch(self.names[j], g) for g in op['joints'])]:
            sel = vis & (self.body.vdom == k)
            if sel.sum() < 3:
                continue
            q = self.pose(self.dead, 0.0)
            W, X = q['W'], q['X']
            J = W[k][:3, 3]
            P = X[sel]
            d = np.linalg.norm(P - J, axis=1)
            H = P[d >= np.quantile(d, 1 - far)].mean(0)
            C = a0 + ax * float((H - a0) @ ax)
            T = H + amount * (C - H)
            T[1] = max(T[1], clear)
            u, v = (H - J), (T - J)
            u /= np.linalg.norm(u)
            v /= np.linalg.norm(v)
            axis = np.cross(u, v)
            if np.linalg.norm(axis) < 1e-9:
                continue
            ang = math.degrees(math.atan2(np.linalg.norm(axis), float(u @ v)))
            Rw = np.eye(4)
            Rw[:3, :3] = rot(axis / np.linalg.norm(axis), ang)
            M = np.eye(4)
            M[:3, 3] = J
            Mi = np.eye(4)
            Mi[:3, 3] = -J
            self.set_world(k, W, M @ Rw @ Mi @ W[k], t0=self.t0(op))
            print(f"gather {self.names[k]}: turned {ang:.1f} deg toward the axis")

    def op_rotate(self, op):
        k = self.names.index(op['joint'])
        q = self.pose(self.dead, 0.0)
        W = q['W']
        J = W[k][:3, 3]
        Rw = np.eye(4)
        Rw[:3, :3] = rot(op['axis'], op['deg'])
        M = np.eye(4)
        M[:3, 3] = J
        Mi = np.eye(4)
        Mi[:3, 3] = -J
        self.set_world(k, W, M @ Rw @ Mi @ W[k], t0=self.t0(op))
        print(f"rotate {op['joint']} {op['deg']} deg about {op['axis']}")

    def t0(self, op):
        return self.t_end - float(op.get('blend', self.blend))

    def _chain(self, op, direction):
        k = self.names.index(op['joint'])
        # 'reach': <joint>: the point brought to the floor is the lowest of that joint's subtree (the calf of a thigh
        # turn: a thigh's own lowest point lies under its joint, so turning about it would not lower the foot)
        sub = self.subtree(self.names.index(op['reach'])) if op.get('reach') else self.subtree(k)
        sel = np.isin(self.body.vdom, list(sub)) & self.body_mask()
        q = self.pose(self.dead, 0.0)
        W = q['W']
        X = q['X']
        idx = np.where(sel & q['vis'])[0]
        if not len(idx):
            print(f"{direction}_chain {op['joint']}: no skin on its subtree, nothing to turn")
            return
        lowp = X[idx[np.argmin(X[idx, 1])]]
        J = W[k][:3, 3]
        target = float(op.get('target', 0.002))
        if direction == 'lower' and lowp[1] <= target + self.tol:
            print(f"lower_chain {op['joint']}: already on the floor ({lowp[1]:.4f})")
            return
        if direction == 'lift' and lowp[1] >= -self.tol:
            print(f"lift_chain {op['joint']}: not under the floor ({lowp[1]:.4f})")
            return
        arm = lowp - J
        axis = np.cross(arm, -UP if direction == 'lower' else UP)
        if 'axis' in op:
            axis = np.asarray(op['axis'], float)
            if np.dot(np.cross(axis, arm), -UP if direction == 'lower' else UP) < 0:
                axis = -axis
        if np.linalg.norm(axis) < 1e-9:
            print(f"{direction}_chain {op['joint']}: lowest point straight below the joint, nothing to turn")
            return
        W0 = W[k].copy()
        M = np.eye(4)
        M[:3, 3] = J
        Mi = np.eye(4)
        Mi[:3, 3] = -J

        def low_at(deg):
            Rw = np.eye(4)
            Rw[:3, :3] = rot(axis, deg)
            self.set_world(k, W, M @ Rw @ Mi @ W0, t0=self.t0(op))
            qq = self.pose(self.dead, 0.0)
            return float(qq['X'][sel & qq['vis'], 1].min())
        lo, hi = 0.0, float(op.get('max_deg', 45.0))
        if direction == 'lower':
            if low_at(hi) > target:
                deg = hi
            else:
                for _ in range(30):
                    mid = (lo + hi) / 2
                    if low_at(mid) > target:
                        lo = mid
                    else:
                        hi = mid
                deg = hi
        else:
            if low_at(hi) < target:
                deg = hi
            else:
                for _ in range(30):
                    mid = (lo + hi) / 2
                    if low_at(mid) < target:
                        lo = mid
                    else:
                        hi = mid
                deg = hi
        final = low_at(deg)
        if 'end' in op:
            end = float(op['end'])
            if not self.targets[k]['t0'] < end <= self.t_end:
                raise ValueError(f"Invalid end of chain correction for {op['joint']}")
            self.targets[k]['t1'] = end
        print(f"{direction}_chain {op['joint']}: turned {deg:.1f} deg, subtree lowest {lowp[1]:.4f} -> {final:.4f}")

    def op_lower_chain(self, op):
        self._chain(op, 'lower')

    def op_lift_chain(self, op):
        self._chain(op, 'lift')

    def op_ground(self, op):
        """Root joints moved vertically: the body's lowest point (or that of the 'parts' groups, e.g. ["torso",
        "pelvis"]) at 'target'."""
        q = self.pose(self.dead, 0.0)
        sel = q['vis'] & self.body_mask()
        if op.get('parts'):
            sel &= np.isin(self.body.vlabel, op['parts'])
        low = float(q['X'][sel, 1].min())
        target = float(op.get('target', 0.0))
        for r in self.m.root_joints:
            M = q['W'][r].copy()
            M[1, 3] += target - low
            self.set_world(r, q['W'], M, t0=self.t0(op))
        print(f"ground: body lowest {low:.4f} -> {target:.4f}")

    def op_death_lift(self, op):
        """Death never goes under the floor: at every Death key (and every 1/fps between) the body's lowest point
        (props left out) is measured after the ops before this one, and the root joints are lifted by the deficit
        ('clear' above the floor), spread over +-'spread' seconds so the lift eases in and out. Run it last."""
        fps = float(op.get('fps', 30))
        clear = float(op.get('clear', 0.0))
        spread = float(op.get('spread', 0.15))
        ts = sorted(set(np.round(self.m.clip_times(self.death), 5).tolist())
                    | set(np.round(np.arange(0.0, self.t_end + 1e-9, 1.0 / fps), 5).tolist()))
        ts = np.array(ts)
        need = np.zeros(len(ts))
        for i, t in enumerate(ts):
            q = self.pose(self.death, float(t))
            need[i] = max(0.0, clear - float(q['X'][q['vis'] & self.body_mask(), 1].min()))
        if need.max() <= 1e-5:
            print('death_lift: Death stays above the floor')
            return
        lift = np.array([max(need[j] * (1.0 - smoothstep(abs(ts[j] - t) / spread)) if spread > 0 else
                             (need[j] if ts[j] == t else 0.0) for j in range(len(ts))) for t in ts])
        lift = np.maximum(lift, need)
        lift[-1] = 0.0 if need[-1] <= 1e-5 else lift[-1]
        q0 = self.pose(self.dead, 0.0)
        for r in self.m.root_joints:
            par = self.m.parent[r]
            P = q0['W'][par] if par >= 0 else np.eye(4)
            up_l = np.linalg.solve(P[:3, :3], UP)
            if r not in self.targets:
                self.targets[r] = {'trs': self.base_dead(r), 'mode': 'abs', 't0': self.t_end, 'w': None}
            self.targets[r]['lift'] = {round(float(t), 5): (up_l * l).tolist() for t, l in zip(ts, lift)}
        k = int(np.argmax(need))
        print(f"death_lift: up to {need.max():.4f} at {ts[k]:.3f} s, {int((need > 1e-5).sum())} of {len(ts)} samples")

    def op_turn_body(self, op):
        q = self.pose(self.dead, 0.0)
        X = q['X'][q['vis'] & self.body_mask()]
        piv = op.get('pivot', 'lowest')
        if piv == 'lowest':
            P = X[np.argmin(X[:, 1])]
        elif isinstance(piv, str):
            P = q['W'][self.names.index(piv)][:3, 3]
        else:
            P = np.asarray(piv, float)
        Rw = np.eye(4)
        Rw[:3, :3] = rot(op['axis'], op['deg'])
        M = np.eye(4)
        M[:3, 3] = P
        Mi = np.eye(4)
        Mi[:3, 3] = -P
        for r in self.m.root_joints:
            self.set_world(r, q['W'], M @ Rw @ Mi @ q['W'][r], t0=self.t0(op))
        print(f"turn_body {op['deg']} deg about {op['axis']} through {np.round(P, 3)}")

    def op_match_dead(self, op):
        """Joints matching 'joints' (fnmatch) ease from Death's own pose into the (solved) Dead pose: absolute mode,
        over the blend window, or from 'start' to 'end' seconds when given (Death holds the Dead pose after 'end').
        With 'pivot': <joint>, the root joints turn about that joint's point (a corpse rolled over by turn_body).
        'exclude': fnmatch patterns left out (helpers keyed later by the project, e.g. the devil's *_h)."""
        ks = [k for k in self.m.joints if any(fnmatch.fnmatch(self.names[k], g) for g in op['joints'])
              and not any(fnmatch.fnmatch(self.names[k], g) for g in op.get('exclude', []))]
        t0 = float(op['start']) if 'start' in op else self.t0(op)
        qd = self.pose(self.dead, 0.0)
        for k in ks:
            if k not in self.targets:
                self.targets[k] = {'trs': self.base_dead(k), 'mode': 'abs', 't0': t0, 'w': None}
            else:
                self.targets[k]['mode'] = 'abs'
                self.targets[k]['t0'] = t0
            if 'end' in op:
                self.targets[k]['t1'] = float(op['end'])
            if op.get('pivot') and k in self.m.root_joints:
                # roots turn about this joint's Dead position (in the root's own frame): see hook
                pj = qd['W'][self.names.index(op['pivot'])][:3, 3]
                self.targets[k]['rpivot'] = (np.linalg.inv(qd['W'][k]) @ np.r_[pj, 1.0])[:3].tolist()
        print(f"match_dead: {len(ks)} joints ease into Dead from {t0:.3f} s to "
              f"{float(op.get('end', self.t_end)):.3f} s")

    def prop_index(self, node):
        for i, p in enumerate(self.body.props):
            if p.get('node') == node and 'V' in p:
                return i
        raise SystemExit(f'no prop on {node}')

    def body_tree(self, q):
        return cKDTree(q['X'][q['vis'] & self.body_mask()])

    def op_prop_rest(self, op):
        k = self.names.index(op['node'])
        pi = self.prop_index(op['node'])
        pr = self.body.props[pi]
        starts = pr['starts']
        primary_count = starts[1] if len(starts) > 1 else len(pr['V'])
        q = self.pose(self.dead, 0.0)
        W = q['W']
        Vl = pr['V']
        Y = (np.c_[Vl, np.ones(len(Vl))] @ W[k].T)[:, :3]
        c = Y[:primary_count].mean(0)
        ev, evec = np.linalg.eigh(np.cov((Y[:primary_count] - c).T))
        e1, e3 = evec[:, 2], evec[:, 0]
        hand = W[self.m.parent[k]][:3, 3]
        if op.get('pivot') == 'wrist':
            pivot = W[self.names.index(op['carry'])][:3, 3]
        elif 'pivot_local' in op:   # a point in the prop node's own frame (the grip's centre), turned about
            pivot = (W[k] @ np.r_[np.asarray(op['pivot_local'], float), 1.0])[:3]
        else:
            pivot = c + e1 * float((hand - c) @ e1) if op.get('pivot', 'grip') == 'grip' else c
        tree = self.body_tree(q)
        h0 = e1 - UP * (e1 @ UP)
        if np.linalg.norm(h0) < 1e-6:
            h0 = np.cross(UP, e3)
        h0 /= np.linalg.norm(h0)
        best = None
        wmin = 1e9
        R3w = W[k][:3, :3]
        lift = float(op.get('lift', 0.002))
        # 'max_wrist' (deg, with 'carry'): the carried hand's bend against its forearm (the swing of its axis toward the
        # fingers, from the joint's rest rotation, as the shared gate's wrist_flexion_deg; it fails over 70) stays
        # under it, and the hand's roll about that axis under 'max_roll' (default 40; wrist_roll_deg fails over 45)
        jc = self.names.index(op['carry']) if op.get('carry') else None
        max_wrist = float(op['max_wrist']) if op.get('max_wrist') and jc is not None else None
        if max_wrist is not None:
            node = self.glb.json['nodes'][jc]
            R_rest = quaternion_matrix(np.asarray(node.get('rotation', [0, 0, 0, 1.0]), float))[:3, :3]
            Fw = W[self.m.parent[jc]][:3, :3]
            Fw = Fw / np.linalg.norm(Fw, axis=0)
            Hw = W[jc][:3, :3] / np.linalg.norm(W[jc][:3, :3], axis=0)

            kids = [c for c in node.get('children', []) if c in self.m.joints]
            fa = np.mean([np.asarray(self.glb.json['nodes'][c].get('translation', [0, 1.0, 0]), float) for c in kids],
                         axis=0) if kids else np.array([0, 1.0, 0])
            fa /= np.linalg.norm(fa)
            max_roll = float(op.get('max_roll', 40))

            def wrist(Rt_):
                """(swing, roll) deg of the hand's local rotation against its rest one, about the finger axis"""
                D = R_rest.T @ (Fw.T @ Rt_ @ Hw)
                sw = math.degrees(math.acos(np.clip(float((D @ fa) @ fa), -1, 1)))
                qd = matrix_quaternion(D)
                tw = float(qd[:3] @ fa)
                roll = math.degrees(2 * math.atan2(tw, qd[3]))
                roll = (roll + 180) % 360 - 180
                return sw, roll
        # 'twist': <forearm joint> or a list (the forearm, its twist joint; parent first), with 'max_wrist': part of
        # the turn goes to a roll about the forearm's own axis (elbow to wrist), shared equally by those joints, each
        # up to 'max_twist' deg (default 60; forearm_roll_deg fails over 90), so the wrist bends less; the hand's
        # origin stays
        tws = op.get('twist') if max_wrist is not None else None
        tw_ks = [self.names.index(n) for n in ([tws] if isinstance(tws, str) else tws or [])]
        tw_k = tw_ks[0] if tw_ks else None
        if tw_k is not None:
            tw_axis = W[jc][:3, 3] - W[tw_k][:3, 3]
            tw_axis /= np.linalg.norm(tw_axis)
            lim = float(op.get('max_twist', 60)) * len(tw_ks)
            tw_grid = np.arange(-lim, lim + 1e-6, 5.0)

        def wrist_twist(Rt_):
            """(wrist excess, forearm roll deg) of the best split of the turn Rt_ (roll 0 without 'twist'); the excess is
            the larger of the swing and the hand's roll each measured as a share of its limit (<= 1 passes)"""
            best_ = None
            for th in (tw_grid if tw_k is not None else [0.0]):
                sw, rl = wrist(rot(tw_axis, th).T @ Rt_ if tw_k is not None else Rt_)
                ex = max(sw / max_wrist, abs(rl) / max_roll)
                if best_ is None or ex < best_[0]:
                    best_ = (ex, float(th))
            return best_
        for az in op.get('azimuths', [0, 20, -20, 40, -40, 60, -60, 90, -90, 135, -135, 180]):
            h = rot(UP, az) @ h0
            for flip in (1, -1):
                for e3s in (1, -1):
                    x1 = h * flip
                    x3 = UP * e3s
                    x2 = np.cross(x3, x1)
                    src = np.stack([e1, np.cross(e3, e1), e3], 1)
                    dst = np.stack([x1, x2, x3], 1)
                    Rd = dst @ src.T
                    if np.linalg.det(Rd) < 0:
                        continue
                    for tilt in np.linspace(0, float(op.get('max_tilt', 30)), 16):
                        for tsign in (1, -1):
                            Rt = rot(np.cross(UP, h), tsign * tilt) @ Rd
                            Z = (Y - pivot) @ Rt.T + pivot
                            drop = float(Z[:, 1].min()) - lift   # > 0: lowered off the hand; < 0: raised
                            if op.get('pivot') == 'wrist':
                                # Keep the wrist joint attached. Let the arm set the height.
                                if drop < 0 or drop > 0.015:
                                    continue
                                drop = 0.0
                            Z2 = Z - UP * drop
                            dist = tree.query(Z2)[0]
                            contact = float((dist < float(op.get('clear', 0.015))).mean())
                            ang = math.degrees(math.acos(np.clip((np.trace(Rt) - 1) / 2, -1, 1)))
                            if max_wrist is not None:
                                wv_ = wrist_twist(Rt)[0]
                                wmin = min(wmin, wv_)
                                if wv_ > 1.0:
                                    continue
                            score = ang + 400 * contact + 2000 * max(drop, 0) + 300 * max(-drop, 0) + 0.5 * tilt
                            if len(starts) > 1:
                                score += 1000 * np.minimum.reduceat(Z2[:, 1], starts).max()
                            if best is None or score < best[0]:
                                best = (score, Rt, drop, ang, contact, az, tilt * tsign)
        if best is None:
            raise SystemExit(f"prop_rest {op['node']}: no turn keeps the wrist under {max_wrist} deg (now "
                             f"{wrist(np.eye(3))}, the least a resting turn needs {wmin:.2f} of the limits)")
        score, Rt, drop, ang, contact, az, tilt = best
        M = np.eye(4)
        M[:3, :3] = Rt
        M[:3, 3] = pivot - Rt @ pivot - UP * drop
        # 'carry': <joint> (the hand): the turn goes to that joint and the prop follows in its fist (the grip kept,
        # the wrist bends); else the prop node turns in the hand (pair it with a release of the hand)
        jk = self.names.index(op['carry']) if op.get('carry') else k
        roll = 0.0
        if tw_k is not None:
            roll = wrist_twist(Rt)[1]
            o = W[tw_k][:3, 3]
            acc = np.eye(4)
            W = W.copy()
            W0 = W.copy()
            for kk in tw_ks:
                T = np.eye(4)
                T[:3, :3] = rot(tw_axis, roll / len(tw_ks))
                T[:3, 3] = o - T[:3, :3] @ o
                acc = T @ acc
                self.set_world(kk, W, acc @ W0[kk], mode='abs', t0=self.t0(op))
                W[kk] = acc @ W0[kk]
        self.set_world(jk, W, M @ W[jk], mode='abs', t0=self.t0(op))
        self.targets[jk]['pivot_l'] = (np.linalg.inv(M @ W[jk]) @ np.r_[pivot, 1.0])[:3]
        print(f"prop_rest {op['node']}{' carried by ' + op['carry'] if op.get('carry') else ''}: turned {ang:.1f} deg "
              f"(azimuth {az}, tilt {tilt:.1f}), dropped {drop:.4f}, body contact {contact * 100:.1f} % of its samples"
              + (", wrist swing %.1f roll %.1f deg, forearm roll %.0f deg" % (
                  *wrist(rot(tw_axis, roll).T @ Rt if tw_k is not None else Rt), roll) if max_wrist is not None else ''))
        self.clamp_prop(jk, pi)

    def clamp_prop(self, k, pi):
        """Death keys where the prop dips under the floor take a larger blend weight (running max over time)."""
        times = self.m.clip_times(self.death)
        need = {}
        tg = self.targets[k]
        for t in times:
            tg['w'] = None
            w0 = self.weight(k, t)

            def low(w):
                tg['w'] = {t: w}
                saved_t0 = tg['t0']
                tg['t0'] = 1e9
                qq = self.pose(self.death, t)
                tg['t0'] = saved_t0
                Y, T = qq['props'][pi]
                return float(Y[np.unique(T), 1].min()) if len(T) else 1.0
            tg['w'] = None
            if low(w0) >= -self.tol:
                need[t] = w0
                continue
            lo, hi = w0, 1.0
            if low(hi) < -self.tol:
                need[t] = 1.0
                continue
            for _ in range(20):
                mid = (lo + hi) / 2
                if low(mid) < -self.tol:
                    lo = mid
                else:
                    hi = mid
            need[t] = hi
        run, out = 0.0, {}
        for t in times:
            run = max(run, need[t])
            out[t] = run
        tg['w'] = out
        raised = [t for t in times if out[t] > float(smoothstep((t - tg['t0']) / max(self.t_end - tg['t0'], 1e-6))) + 1e-6]
        print(f"  clamp: {len(raised)} Death keys blend earlier (first {min(raised) if raised else '-'})")
        self.prop_start = min([self.prop_start] + raised) if raised else self.prop_start
        # keys still under the floor (the hand high, the prop hanging down through it): turn the prop about the grip
        # by the smallest angle that clears the floor, the angle spread to the neighbouring keys (0.2 s ramps)
        pivot_l = self.targets[k].get('pivot_l')
        tg['post'] = {}
        prev_q, need, axes = None, {}, {}
        for t in times:
            key = round(float(t), 5)
            qq = self.pose(self.death, t)
            Y, T = qq['props'][pi]
            low = float(Y[np.unique(T), 1].min()) if len(T) else 1.0
            if low >= -self.tol:
                prev_q = None
                continue
            Wn = qq['W'][k]
            Rn = Wn[:3, :3] / np.linalg.norm(Wn[:3, :3], axis=0)[None, :]
            c = Y.mean(0)
            e1 = np.linalg.eigh(np.cov((Y - c).T))[1][:, 2]
            ax_w = np.cross(e1, UP)
            if np.linalg.norm(ax_w) < 1e-6:
                ax_w = np.cross(Rn[:, 0], UP)
            ax_l = Rn.T @ (ax_w / np.linalg.norm(ax_w))
            cands = []
            for sgn in (1, -1):
                def low_at(deg):
                    tg['post'][key] = (sgn * ax_l, deg, pivot_l)
                    q2 = self.pose(self.death, t)
                    Y2, T2 = q2['props'][pi]
                    return float(Y2[np.unique(T2), 1].min()), q2['W'][k]
                first = next((deg for deg in range(10, 131, 10) if low_at(float(deg))[0] >= -self.tol), None)
                if first is None:
                    continue
                lo, hi = float(first - 10), float(first)
                for _ in range(25):
                    mid = (lo + hi) / 2
                    if low_at(mid)[0] < -self.tol * 0.5:
                        lo = mid
                    else:
                        hi = mid
                Wq = low_at(hi)[1]
                qn = matrix_quaternion(Wq[:3, :3] / np.linalg.norm(Wq[:3, :3], axis=0)[None, :])
                cont = 0.0 if prev_q is None else 1.0 - abs(float(np.dot(qn, prev_q)))
                cands.append((cont * 400 + hi, sgn * ax_l, hi, qn))
            del tg['post'][key]
            if cands:
                _, ax, deg, qn = min(cands, key=lambda x: x[0])
                need[t], axes[t] = deg, ax
                prev_q = qn
        if need:
            ts = sorted(need)
            for t in ts:
                tg['post'][round(float(t), 5)] = (axes[t], need[t], pivot_l)
            for t in times:   # ease in and out over 0.15 s where the eased turn keeps the prop above the floor
                if t in need:
                    continue
                a = max(need[u] * max(0.0, 1.0 - abs(t - u) / 0.15) for u in ts)
                near = min(ts, key=lambda u: abs(u - t))
                key = round(float(t), 5)
                while a > 0.5:
                    tg['post'][key] = (axes[near], a, pivot_l)
                    q2 = self.pose(self.death, t)
                    Y2, T2 = q2['props'][pi]
                    if float(Y2[np.unique(T2), 1].min()) >= -self.tol:
                        break
                    a *= 0.5
                else:
                    tg['post'].pop(key, None)
            print(f"  post turn: {len(need)} Death keys under the floor, up to {max(need.values()):.1f} deg "
                  f"({min(ts):.3f}-{max(ts):.3f} s)")
            self.prop_start = min(self.prop_start, min(ts))

    def bind_local(self, k):
        """Local TRS of joint k in the bind pose (from the inverse bind matrices; the open hand of a fist rig)."""
        ji = self.m.joints.index(k)
        Wb = np.linalg.inv(self.m.inverse_binds[ji])
        par = self.m.parent[k]
        Pb = np.linalg.inv(self.m.inverse_binds[self.m.joints.index(par)]) if par in self.m.joints else np.eye(4)
        L = np.linalg.inv(Pb) @ Wb
        S = np.linalg.norm(L[:3, :3], axis=0)
        return [L[:3, 3].copy(), matrix_quaternion(L[:3, :3] / S[None, :]), S]

    def op_release(self, op):
        """The hand lets go: its finger joints ease toward the bind pose (open hand) by 'amount', over 'ease' seconds
        from 'start' (default: when the last prop op first had to move its prop off its authored path, else the blend
        window). Props and sockets under the hand keep their keys."""
        hand = self.names.index(op['hand'])
        start = op.get('start', 'auto')
        t0 = (self.prop_start if self.prop_start < 1e8 else self.t0(op)) if start == 'auto' else float(start)
        t1 = min(t0 + float(op.get('ease', 0.3)), self.t_end)
        amount = float(op.get('amount', 1.0))
        fingers = [k for k in self.subtree(hand) if k != hand and k in self.m.joints
                   and self.body.group.get(k, ('',))[0] == 'arm' and not cc.HAND.search(self.names[k])
                   and 'sleeve' not in self.names[k].lower()]
        for k in fingers:
            od = self.base_dead(k)
            b = self.bind_local(k)
            q = slerp(od[1], b[1], amount)
            self.targets[k] = {'trs': [od[0], q, od[2]], 'mode': 'abs', 't0': t0, 't1': t1, 'w': None}
        print(f"release {op['hand']}: {len(fingers)} finger joints open by {amount} over {t0:.3f}-{t1:.3f} s")

    def op_worn_rest(self, op):
        """A worn prop (a shield on the back) settles onto the body under it in Dead: turned about its centre by
        pitch and roll (world x, z; up to 'max_deg', step 3) and slid along the floor (up to 'max_shift' model units
        each way, step 'shift_step'; with 'slide_toward': <joint> only toward that joint, 'max_side' sideways), then dropped until its 'sink_pct' lowest percentile of samples touches the body's
        top or the floor ('clear' above). The best minimises the median gap of its samples that lie over the body
        (corpse_check.py's support gap), with at least 'min_over' of them over the body; small turns and slides are
        preferred."""
        from scipy.ndimage import maximum_filter
        k = self.names.index(op['node'])
        pi = self.prop_index(op['node'])
        pr = self.body.props[pi]
        q = self.pose(self.dead, 0.0)
        W = q['W']
        Y = (np.c_[pr['V'], np.ones(len(pr['V']))] @ W[k].T)[:, :3]
        T = pr['T']
        Ys = np.vstack([Y, (Y[T[:, 0]] + Y[T[:, 1]] + Y[T[:, 2]]) / 3])
        Bp = q['X'][q['vis'] & self.body_mask()]
        cell = float(op.get('cell', 0.01))
        pad = 0.6
        lo = np.minimum(Bp[:, [0, 2]].min(0), Ys[:, [0, 2]].min(0)) - pad
        ij = np.floor((Bp[:, [0, 2]] - lo) / cell).astype(np.int64)
        shape = tuple(ij.max(0) + int(2 * pad / cell) + 2)
        H = np.full(shape, -np.inf)
        np.maximum.at(H, (ij[:, 0], ij[:, 1]), Bp[:, 1])
        Hf = maximum_filter(H, size=3, mode='constant', cval=-np.inf)

        def tops(Z):
            g = np.floor((Z[:, [0, 2]] - lo) / cell).astype(np.int64)
            g = np.clip(g, 0, np.array(shape) - 1)
            return Hf[g[:, 0], g[:, 1]]
        c = Ys.mean(0)
        lim = float(op.get('max_deg', 30))
        smax = float(op.get('max_shift', 0.0))
        sstep = float(op.get('shift_step', 0.03))
        if op.get('slide_toward'):
            # along the floor toward a joint (a shield slides down the back toward the pelvis), a little sideways
            d = W[self.names.index(op['slide_toward'])][:3, 3] - c
            d = np.array([d[0], 0.0, d[2]]) / max(math.hypot(d[0], d[2]), 1e-9)
            e = np.array([-d[2], 0.0, d[0]])
            lat = float(op.get('max_side', 0.03))
            moves = [a_ * d + b_ * e for a_ in np.arange(0.0, smax + 1e-9, sstep)
                     for b_ in np.arange(-lat, lat + 1e-9, sstep)]
        else:
            g_ = np.arange(-smax, smax + 1e-9, sstep) if smax > 0 else np.array([0.0])
            moves = [np.array([dx, 0.0, dz]) for dx in g_ for dz in g_]
        pct = float(op.get('sink_pct', 3.0))
        min_over = float(op.get('min_over', 0.4))
        clear = float(op.get('clear', 0.004))
        best = None
        for pitch in np.arange(-lim, lim + 0.1, 3.0):
            for roll in np.arange(-lim, lim + 0.1, 3.0):
                R = rot([1, 0, 0], pitch) @ rot([0, 0, 1], roll)
                Z0 = (Ys - c) @ R.T + c
                for mv in moves:
                    Z = Z0 + mv
                    top = tops(Z)
                    over = np.isfinite(top)
                    if over.mean() < min_over:
                        continue
                    gap = Z[:, 1] - np.where(over, top, 0.0)
                    drop = float(np.percentile(gap, pct)) - clear
                    med = float(np.median(gap[over] - drop))
                    score = med + 0.0004 * (abs(pitch) + abs(roll)) + 0.05 * float(np.linalg.norm(mv))
                    if best is None or score < best[0]:
                        best = (score, R, drop, pitch, roll, mv[0], mv[2], med, float(over.mean()))
        if best is None:
            raise SystemExit(f"worn_rest {op['node']}: no placement keeps {min_over} of it over the body")
        score, R, drop, pitch, roll, dx, dz, med, frac = best
        M = np.eye(4)
        M[:3, :3] = R
        M[:3, 3] = c - R @ c - UP * drop + np.array([dx, 0.0, dz])
        self.set_world(k, W, M @ W[k], mode='abs', t0=self.t0(op))
        print(f"worn_rest {op['node']}: pitch {pitch:.0f} roll {roll:.0f} slide {dx:+.3f},{dz:+.3f}, dropped "
              f"{drop:.4f}, median gap over the body {med:.4f} ({frac * 100:.0f} % of it over the body)")

    # --- keys ---------------------------------------------------------------------------------------------------
    def keys(self):
        out = []
        dtimes = self.m.clip_times(self.dead) or [0.0]
        # sample() and hook() evaluate every joint. Reuse each completed pose across channels.
        poses = {}
        for k, tg in sorted(self.targets.items()):
            ts = sorted(set(np.round(self.m.clip_times(self.death), 6).tolist()) | {round(max(tg['t0'], 0.0), 6)}
                        | ({round(min(tg['t1'], self.t_end), 6)} if 't1' in tg else set())
                        | set(round(float(x), 6) for x in tg.get('lift', {})))
            for clip, times in ((self.death, ts), (self.dead, dtimes)):
                Ts, Rs, Ss = [], [], []
                for t in times:
                    if (clip, t) not in poses:
                        local = self.m.sample(clip, t)
                        self.hook(local, clip, t)
                        poses[clip, t] = local
                    trs = poses[clip, t][k]
                    Ts.append(trs[0].tolist())
                    r = trs[1] / np.linalg.norm(trs[1])
                    if Rs and np.dot(r, Rs[-1]) < 0:
                        r = -r
                    Rs.append(r.tolist())
                    Ss.append(trs[2].tolist())
                for path, vals in (('translation', Ts), ('rotation', Rs), ('scale', Ss)):
                    out.append({'clip': clip, 'node': self.names[k], 'path': path, 'times': list(map(float, times)),
                                'values': vals})
        return out


def solve(a):
    spec = json.loads(Path(a.spec).read_text())
    src = Path(a.inp).read_bytes()
    glb = Glb(a.inp)
    s = Solver(glb, spec)
    for op in spec['ops']:
        getattr(s, 'op_' + op['op'])(op)
    keys = {'source_sha256': hashlib.sha256(src).hexdigest(), 'spec': spec, 'add_nodes': spec.get('add_nodes', []),
            'channels': s.keys()}
    Path(a.out).write_text(json.dumps(keys) + '\n')
    print(f"KEYS {a.out}: {len(keys['channels'])} channels on {len(s.targets)} nodes")


def channel(glb, anim, node, path):
    for ch in anim['channels']:
        if ch['target']['node'] == node and ch['target']['path'] == path:
            return anim['samplers'][ch['sampler']]
    return None


def apply(a):
    keys = json.loads(Path(a.keys).read_text())
    glb = Glb(a.inp)
    n0 = len(glb.json['nodes'])
    add_nodes(glb, keys.get('add_nodes'))
    changed = len(glb.json['nodes']) != n0
    names = [n.get('name', '') for n in glb.json['nodes']]
    anims = {an.get('name'): an for an in glb.json['animations']}
    width = {'translation': 'VEC3', 'rotation': 'VEC4', 'scale': 'VEC3'}
    for ch in keys['channels']:
        anim = anims[ch['clip']]
        node = names.index(ch['node'])
        times = np.array(ch['times'], float)[:, None]
        vals = np.array(ch['values'], float)
        smp = channel(glb, anim, node, ch['path'])
        if smp is not None and smp.get('interpolation', 'LINEAR') == 'LINEAR':
            ti = glb.accessor(smp['input'])
            vo = glb.accessor(smp['output'])
            if ti.shape == times.shape and vo.shape == vals.shape and np.allclose(ti, times, atol=1e-6) \
                    and np.allclose(vo, vals, atol=1e-6):
                continue
        changed = True
        inp = glb.append_accessor(times, 'SCALAR')
        out = glb.append_accessor(vals, width[ch['path']])
        if smp is None:
            anim['samplers'].append({'input': inp, 'output': out, 'interpolation': 'LINEAR'})
            anim['channels'].append({'sampler': len(anim['samplers']) - 1,
                                     'target': {'node': node, 'path': ch['path']}})
        else:
            smp['input'], smp['output'], smp['interpolation'] = inp, out, 'LINEAR'
    if changed:
        glb.write(a.out)
    elif Path(a.out).resolve() != Path(a.inp).resolve():
        Path(a.out).write_bytes(Path(a.inp).read_bytes())
    print(f"APPLY {Path(a.out).name}: {'written' if changed else 'already carries the keys'}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('solve')
    s.add_argument('inp')
    s.add_argument('spec')
    s.add_argument('out')
    p = sub.add_parser('apply')
    p.add_argument('inp')
    p.add_argument('out')
    p.add_argument('keys')
    a = ap.parse_args()
    solve(a) if a.cmd == 'solve' else apply(a)


if __name__ == '__main__':
    main()
