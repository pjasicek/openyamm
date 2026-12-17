#!/usr/bin/env python3
"""Lane L6 grip fixes: L7's grip_sheet.py measure (rob_crusader_claude/scripts/grip_sheet.py, the coordinator's grip
gate) as an importable class, for solvers that try many candidate poses: same vertex sets (a review-viewer GLB, the
prop merged rigid on its joint), same palm normal (Standing 0 s), same handle sampling, back excess, channel and
wraps. A pose may override nodes' local TRS after the clip is sampled ({node name: {'rotation': q, 'translation': t}}),
so a finger curl or a socket offset is tried without writing a GLB. The final gate is always grip_sheet.py itself on
the written GLB.

    from l6_grip_measure import GripMeasure
    gm = GripMeasure(viewer_glb, hand='B_R_Hand', prop='Bow', finger='B_R_Finger', overrides={...})
    row = gm.row('Hit', 0.3958)            # back_excess_mm, back_vertices, channel_mm, wrap_deg, thumb_gap_mm
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

REACH, WRAP_R = 0.075, 0.035
_n = 8
BARY = np.array([(i / _n, j / _n, 1 - (i + j) / _n) for i in range(_n + 1) for j in range(_n + 1 - i)])


class GripMeasure:
    def __init__(self, glb, hand='B_R_Hand', prop='Sword', finger='B_R_Finger', overrides=None):
        self.g = Glb(Path(glb))
        self.m = m = Model(self.g)
        names = [n.get('name') for n in self.g.json['nodes']]
        self.ni = {n: i for i, n in enumerate(names)}
        jn = [names[j] for j in m.joints]
        self.hand_j = jn.index(hand)
        self.prop_j = jn.index(prop)
        self.finger = finger
        tri, dom_all, prim_of = [], [], []
        off = 0
        for k, p in enumerate(m.primitives):
            if not p['skinned']:
                continue
            d = p['joints'][np.arange(len(p['joints'])), p['weights'].argmax(1)]
            tri.append(p['triangles'] + off)
            dom_all.append(d)
            prim_of.append(k)
            off += len(p['positions'])
        self.prim_of = prim_of
        TRI = np.concatenate(tri)
        DOM = np.concatenate(dom_all)
        self.dname = dname = np.array([jn[j] for j in DOM])
        self.is_prop = DOM == self.prop_j
        self.is_hand = DOM == self.hand_j
        self.fing = {f: np.flatnonzero(np.char.startswith(dname.astype(str), f'{finger}{f}')) for f in range(5)}
        self.is_finger = np.zeros(len(DOM), bool)
        for ids in self.fing.values():
            self.is_finger[ids] = True
        thumb = np.zeros(len(DOM), bool)
        thumb[self.fing[0]] = True
        self.PROP_TRI = TRI[self.is_prop[TRI[:, 0]]]
        self.FIST_TRI = TRI[(self.is_hand[TRI[:, 0]] | self.is_finger[TRI[:, 0]]) & ~thumb[TRI[:, 0]]]
        self.set_overrides(overrides or {})

    def set_overrides(self, overrides):
        self.over = {self.ni[n]: v for n, v in overrides.items()}
        P0, W0 = self.posed('Standing', 0.0)
        H0 = W0[self.m.joints[self.hand_j]]
        roots = np.concatenate([P0[ids] for ids in self.fing.values()]).mean(0)
        axis_h = roots - H0[:3, 3]
        axis_h /= np.linalg.norm(axis_h)
        pv = np.zeros(3)
        for f in range(1, 5):
            prox = P0[self.dname == f'{self.finger}{f}']
            dist = P0[self.dname == f'{self.finger}{f}2']
            if len(prox) and len(dist):
                pv += dist.mean(0) - prox.mean(0)
        pv -= axis_h * pv.dot(axis_h)
        pv /= np.linalg.norm(pv)
        self.p_local = np.linalg.inv(H0)[:3, :3] @ pv

    def posed(self, clip, t):
        loc = self.m.sample(clip, t)
        for j, v in self.over.items():
            trs = loc.setdefault(j, [x.copy() for x in self.m.rest[j]])
            if 'translation' in v:
                trs[0] = np.asarray(v['translation'], float)
            if 'rotation' in v:
                trs[1] = np.asarray(v['rotation'], float)
        w = self.m.world(loc)
        sp = self.m.skinned_positions(w)
        return np.concatenate([sp[k][0] for k in self.prim_of]), w

    def row(self, clip, t):
        P, W = self.posed(clip, t)
        return self.measure(P, W)

    def measure(self, P, W):
        H = W[self.m.joints[self.hand_j]]
        hc = P[self.is_hand].mean(0)
        q_all = P[self.is_prop]
        fist = P[self.is_hand | self.is_finger].mean(0)
        qs = (P[self.PROP_TRI][:, None, :, :] * BARY[None, :, :, None]).sum(2).reshape(-1, 3)
        qs = qs[np.linalg.norm(qs - fist, axis=1) < REACH]
        q = qs
        row = {'handle_points': int(len(q))}
        if len(q) < 8:
            row['error'] = 'no handle within reach'
            return row
        qc = q.mean(0)
        u = np.linalg.svd(q_all - q_all.mean(0))[2][0]
        p = H[:3, :3] @ self.p_local
        p -= u * p.dot(u)
        p /= np.linalg.norm(p)
        fv = (P[self.FIST_TRI][:, None, :, :] * BARY[None, :, :, None]).sum(2).reshape(-1, 3)
        e0 = np.cross(u, p)
        cell = lambda X: np.floor(np.c_[(X - hc) @ e0, (X - hc) @ u] / 0.005).astype(int)   # noqa: E731
        own = {}
        for c, h in zip(map(tuple, cell(fv)), (fv - hc) @ -p):
            own[c] = max(own.get(c, -1e9), h)
        top = {}
        for (cx, cy) in own:
            ring = [own.get((cx + dx, cy + dy)) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
            if all(r is not None for r in ring):
                top[(cx, cy)] = max(ring)
        hq = (qs - hc) @ -p
        exc = np.array([hq[i] - top[c] if c in top else -1.0 for i, c in enumerate(map(tuple, cell(qs)))])
        row['back_excess_mm'] = round(float(max(exc.max(), 0) * 1000), 1)
        row['back_vertices'] = int((exc > 0.001).sum())
        closest = qc + u * (hc - qc).dot(u)
        row['channel_mm'] = round(float((closest - hc).dot(p) * 1000), 1)
        rad = np.percentile(np.linalg.norm((q - qc) - np.outer((q - qc) @ u, u), axis=1), 75)
        e1 = np.cross(u, p)
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(u, e1)
        wraps = {}
        for f, ids in self.fing.items():
            X = P[ids] - closest
            r = np.linalg.norm(X - np.outer(X @ u, u), axis=1)
            X = X[r < WRAP_R]
            if len(X) == 0:
                wraps[f] = 0
                continue
            ang = np.sort(np.degrees(np.arctan2(X @ e2, X @ e1)) % 360)
            gaps = np.diff(np.r_[ang, ang[0] + 360])
            wraps[f] = int(round(360 - gaps.max()))
        row['wrap_deg'] = wraps
        T = P[self.fing[0]] - closest
        if len(T):
            tr = np.linalg.norm(T - np.outer(T @ u, u), axis=1)
            row['thumb_gap_mm'] = round(float(max(tr.min() - rad, 0) * 1000), 1)
        return row
