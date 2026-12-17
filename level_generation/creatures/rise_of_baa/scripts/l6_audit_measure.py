#!/usr/bin/env python3
"""Lane L6: grip_audit_gate.py's per-frame measure as an importable class, for solvers that must satisfy that gate
(the coordinator's gate for every held prop since 2026-12-11). The setup (finger roots and chains, hand-region skin
samples, prop surface samples, bind-pose palm surface) and AuditMeasure.frame() follow the gate line by line; frame()
takes world matrices, so a solver can pose joints without writing a GLB. Extra outputs beside the gate's row:
per-finger sink ('sink_by' : finger -> cm inside the handle cylinder) and the channel point C and handle axis.

Usage as a check: l6_audit_measure.py <body glb> <side> <prop glb> <node> <clip> <t>"""
import re
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

FINGERS = ('thumb', 'index', 'middle', 'ring', 'little')
LONG = ('index', 'middle', 'ring', 'little')
BARY = np.array([[1 / 3, 1 / 3, 1 / 3], [2 / 3, 1 / 6, 1 / 6], [1 / 6, 2 / 3, 1 / 6], [1 / 6, 1 / 6, 2 / 3],
                 [0.5, 0.5, 0.0], [0.0, 0.5, 0.5], [0.5, 0.0, 0.5]])
LIMITS = {'max_offset': 2.0, 'max_angle': 40.0, 'max_depth': 0.0, 'max_gap': 0.6, 'max_gap_little': 1.0,
          'min_cover': 100.0, 'max_thumb_gap': 0.8, 'max_sink': 0.8}


def side_of(name):
    if re.search(r'(^|[\s_.])R([\s_.]|$)', name) or re.match(r'right', name, re.I):
        return 'R'
    if re.search(r'(^|[\s_.])L([\s_.]|$)', name) or re.match(r'left', name, re.I):
        return 'L'
    return None


def finger_of(name):
    low = name.lower()
    if 'thumb' in low:
        return 'thumb'
    if 'index' in low:
        return 'index'
    if 'middle' in low:
        return 'middle'
    if re.search(r'(^|[\s_.]|hand)ring', low):
        return 'ring'
    if re.search(r'pinky|little', low):
        return 'little'
    found = re.search(r'finger(\d)', low)
    if found:
        return {0: 'thumb', 1: 'index', 2: 'middle', 3: 'ring', 4: 'little'}.get(int(found.group(1)))
    return None


def unit(v):
    return v / np.linalg.norm(v)


class AuditMeasure:
    def __init__(self, body, side, prop, node):
        self.side = side
        g = Glb(body)
        self.g = g
        m = Model(g)
        self.m = m
        nodes = g.json['nodes']
        self.nodes = nodes
        names = [n.get('name', f'#{i}') for i, n in enumerate(nodes)]
        self.names = names
        ni = {n: i for i, n in enumerate(names)}
        self.ni = ni
        jn = [names[j] for j in m.joints]
        jidx = {j: k for k, j in enumerate(m.joints)}
        prims = [p for p in m.primitives if p['skinned']]
        dom_all = [p['joints'][np.arange(len(p['joints'])), p['weights'].argmax(1)] for p in prims]
        dom_count = np.bincount(np.concatenate(dom_all), minlength=len(jn))

        def subtree(nd):
            out, st = [], [nd]
            while st:
                x = st.pop()
                out.append(x)
                st.extend(nodes[x].get('children', []))
            return out

        fj = {k: finger_of(names[j]) for k, j in enumerate(m.joints) if side_of(names[j]) == side and finger_of(names[j])}
        roots = {}
        for k, f in fj.items():
            j = m.joints[k]
            par = m.parent[j]
            if par in jidx and fj.get(jidx[par]) == f:
                continue
            w = sum(dom_count[jidx[x]] for x in subtree(j) if x in jidx and fj.get(jidx[x]) == f)
            if f not in roots or w > roots[f][1]:
                roots[f] = (j, w)
        roots = {f: v[0] for f, v in roots.items() if v[1] > 0}
        self.roots = roots
        self.long_present = [f for f in LONG if f in roots]
        self.ulnar = self.long_present[-1]
        hand = m.parent[roots['middle' if 'middle' in roots else 'index']]
        self.hand = hand
        fclass = {jidx[x]: f for f, r in roots.items() for x in subtree(r) if x in jidx}
        hand_k = jidx[hand]
        proximal_k = {jidx[roots[f]] for f in self.long_present}
        chains = {}
        for f, r in roots.items():
            ch = [r]
            while True:
                kids = [x for x in nodes[ch[-1]].get('children', []) if x in jidx and fclass.get(jidx[x]) == f]
                if not kids:
                    break
                ch.append(max(kids, key=lambda x: sum(dom_count[jidx[y]] for y in subtree(x) if y in jidx)))
            chains[f] = ch
        self.chains = chains
        sel_pos, sel_j, sel_w, sel_grp, tris = [], [], [], [], []
        base = 0
        for p, dom in zip(prims, dom_all):
            grp = np.full(len(dom), '', dtype=object)
            for k in set(dom.tolist()):
                if k == hand_k:
                    grp[dom == k] = 'palm'
                elif k in fclass:
                    grp[dom == k] = fclass[k] + ('_prox' if k in proximal_k else '')
            keep = grp != ''
            if not keep.any():
                continue
            remap = np.full(len(dom), -1)
            remap[keep] = base + np.arange(keep.sum())
            t = remap[p['triangles']]
            tris.append(t[(t >= 0).all(1)])
            base += int(keep.sum())
            sel_pos.append(np.c_[p['positions'][keep], np.ones(keep.sum())])
            sel_j.append(p['joints'][keep])
            sel_w.append(p['weights'][keep])
            sel_grp.append(grp[keep])
        self.pos = np.concatenate(sel_pos)
        self.joi = np.concatenate(sel_j)
        self.wei = np.concatenate(sel_w)
        vgrp = np.concatenate(sel_grp).astype(str)
        self.vgrp = vgrp
        tris = np.concatenate(tris)
        tg = vgrp[tris]
        same = (tg[:, 0] == tg[:, 1]) & (tg[:, 1] == tg[:, 2])
        self.tris_s = tris[same]
        grp = np.concatenate([vgrp, np.repeat(tg[same, 0], len(BARY))])
        self.grp = grp
        self.fing = {f: np.char.startswith(grp, f) for f in FINGERS}
        self.dorsal = (grp == 'palm') | np.char.endswith(grp, '_prox')
        pm = Model(Glb(prop))
        Wp = pm.world({})
        pts, isv = [], []
        rng = np.random.default_rng(7)
        for pr in pm.primitives:
            V = np.c_[pr['positions'], np.ones(len(pr['positions']))] @ Wp[pr['node']].T
            V = V[:, :3]
            T = pr['triangles']
            A, B, Cc = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
            area = np.linalg.norm(np.cross(B - A, Cc - A), axis=1) / 2
            ok = area > 1e-12
            A, B, Cc, area = A[ok], B[ok], Cc[ok], area[ok]
            cnt = np.minimum(np.ceil(area / 1.6e-5).astype(int), 400)
            idx = np.repeat(np.arange(len(A)), cnt)
            r1, r2 = rng.random(len(idx)), rng.random(len(idx))
            flip = r1 + r2 > 1
            r1[flip], r2[flip] = 1 - r1[flip], 1 - r2[flip]
            pts.append(A[idx] + (B[idx] - A[idx]) * r1[:, None] + (Cc[idx] - A[idx]) * r2[:, None])
            isv.append(np.zeros(len(idx), bool))
            pts.append(V)
            isv.append(np.ones(len(V), bool))
        PS = np.vstack(pts)
        self.PV = np.concatenate(isv)
        self.cP = PS.mean(0)
        self.u0 = np.linalg.eigh(np.cov((PS - self.cP).T))[1][:, -1]
        self.PSh = np.c_[PS, np.ones(len(PS))]
        self.sock = ni[node]
        self.n_sign = 1.0 if side == 'R' else -1.0
        Wb = np.zeros((len(names), 4, 4))
        Wb[m.joints] = np.linalg.inv(m.inverse_binds)
        _, kn_b, h_b, a_b, n_b, span_b = self.hand_frame(Wb)
        w_hand = (self.wei * (self.joi == hand_k)).sum(1)
        rel_b = self.pos[:, :3] - kn_b
        plen_b = float(np.linalg.norm(kn_b - Wb[hand][:3, 3]))
        box_b = (w_hand >= 0.6) & (np.abs(rel_b @ a_b) < span_b / 2 + 0.005) & (rel_b @ h_b > -0.3 * plen_b) & \
            (rel_b @ h_b < -0.005)
        self.PALM_SURF = float(np.percentile(rel_b[box_b] @ n_b, 90)) if box_b.any() else 0.0

    def hand_frame(self, W):
        wrist = W[self.hand][:3, 3]
        kn = np.mean([W[self.roots[f]][:3, 3] for f in self.long_present], 0)
        h = unit(kn - wrist)
        a = W[self.roots['index']][:3, 3] - W[self.roots[self.ulnar]][:3, 3]
        span = float(np.linalg.norm(a))
        a = unit(a - h * (a @ h))
        n = self.n_sign * unit(np.cross(a, h))
        return wrist, kn, h, a, n, span

    def skin(self, W):
        pal = W[self.m.joints] @ self.m.inverse_binds
        return np.einsum('vij,vj->vi', np.einsum('vk,vkij->vij', self.wei, pal[self.joi]), self.pos)[:, :3]

    def samples(self, X):
        pts = np.einsum('kj,tjc->tkc', BARY, X[self.tris_s]).reshape(-1, 3)
        return np.vstack([X, pts])

    def world(self, clip, t):
        return self.m.world(self.m.sample(clip, t))

    def frame(self, W, wrap_only=None):
        """The gate's row for world matrices W (+ 'sink_by', 'C', 'u', 'c', 'R'). wrap_only: skip nothing (kept for
        callers); all measures are computed."""
        L = LIMITS
        X = self.skin(W)
        Xs = self.samples(X)
        wrist, kn, h, a, n, span = self.hand_frame(W)
        S = W[self.sock]
        Q_all = (self.PSh @ S.T)[:, :3]
        uw = unit(S[:3, :3] @ self.u0)
        cw = S[:3, :3] @ self.cP + S[:3, 3]
        C0 = kn - h * 0.012 + n * self.PALM_SURF
        s_all = (Q_all - cw) @ uw
        sC = (C0 - cw) @ uw
        slab = np.abs(s_all - sC) <= span / 2 + 0.02
        if slab.sum() < 6:
            return {'no_handle': True, 'fails': ['no_handle']}
        Q, QV = Q_all[slab], self.PV[slab]
        c = Q.mean(0)
        ev, evec = np.linalg.eigh(np.cov((Q - c).T))
        u = evec[:, -1] if ev[-1] > 3 * ev[-2] else uw
        if u @ uw < 0:
            u = -u
        v = Q - c
        rq = np.linalg.norm(v - np.outer(v @ u, u), axis=1)
        R = float(np.median(rq[QV])) if QV.sum() >= 8 else float(np.percentile(rq, 75))
        C = C0 + n * (R + 0.002)
        d = C - c
        off_vec = d - u * (d @ u)
        off = float(np.linalg.norm(off_vec))
        ang = float(np.degrees(np.arccos(min(1.0, abs(u @ a)))))
        out = {'offset_cm': round(off * 100, 2), 'handle_palmar_of_channel_cm': round(float(-(off_vec @ n)) * 100, 2),
               'handle_tipward_of_channel_cm': round(float(-(off_vec @ h)) * 100, 2), 'angle_deg': round(ang, 1),
               'radius_cm': round(R * 100, 2), 'C': C, 'u': u, 'c': c, 'R': R, 'n': n, 'h': h, 'a': a}
        sq = (Q - c) @ u
        sc = (C - c) @ u
        near = np.abs(sq - sc) <= span / 2 + 0.01
        D = Xs[self.dorsal]
        hd = -((D - kn) @ n)
        floor_back = float(np.percentile(hd[hd > np.percentile(hd, 50)], 10))
        Qn = Q[near]
        hq = -((Qn - kn) @ n)
        tree = cKDTree(np.c_[(D - kn) @ h, (D - kn) @ a])
        depth = -9.0
        for k, nb in enumerate(tree.query_ball_point(np.c_[(Qn - kn) @ h, (Qn - kn) @ a], 0.025)):
            depth = max(depth, float(hq[k] - (hd[nb].max() if nb else floor_back)))
        out['depth_cm'] = round(depth * 100, 2)
        qt = cKDTree(Q)
        dist = qt.query(Xs)[0]
        sx = (Xs - c) @ u
        rx = np.linalg.norm((Xs - c) - np.outer(sx, u), axis=1)
        on = np.abs(sx - sc) <= span / 2 + 0.02
        e0 = unit(-n - u * (-n @ u))
        e1 = np.cross(u, e0)
        fails = []
        if off * 100 > L['max_offset'] or ang > L['max_angle']:
            fails.append('channel')
        if depth * 100 > L['max_depth']:
            fails.append('back')
        for f in FINGERS:
            if f not in self.roots:
                continue
            k = self.fing[f] & on
            gap = float(dist[k].min()) * 100 if k.any() else 99.0
            rec = {'gap_cm': round(gap, 2)}
            if f == 'thumb':
                other = self.fing['index'] | self.fing['middle']
                to_f = float(cKDTree(Xs[other]).query(Xs[self.fing['thumb']])[0].min()) * 100 if other.any() else 99.0
                rec['to_fingers_cm'] = round(to_f, 2)
                if min(gap, to_f) > L['max_thumb_gap']:
                    fails.append('thumb')
            else:
                rec['wrap_deg'] = self.wrap(W, f, c, u, e0, e1)
                gmax = L['max_gap_little'] if f == 'little' else L['max_gap']
                if gap > gmax or (f != 'little' and rec['wrap_deg'] < L['min_cover']):
                    fails.append(f'wrap_{f}')
            out[f] = rec
        band = np.abs(sx - sc) <= span / 2
        sink_by = {}
        for f in FINGERS:
            k = self.fing[f] & band
            sink_by[f] = round(max(0.0, float((R - rx[k]).max()) * 100) if k.any() else 0.0, 2)
        out['sink_by'] = sink_by
        out['sink_cm'] = max(sink_by.values())
        if out['sink_cm'] > L['max_sink']:
            fails.append('sink')
        out['fails'] = fails
        out.update({'Q': Q, 'sc': sc, 'span': span, 'kn': kn})
        return out

    def wrap(self, W, f, c, u, e0, e1):
        jp = np.array([W[j][:3, 3] for j in self.chains[f]])
        if len(jp) < 2:
            return 0
        jp = np.vstack([jp, jp[-1] + (jp[-1] - jp[-2]) * 0.8])
        seg = np.array([jp[i] + (jp[i + 1] - jp[i]) * s_ for i in range(len(jp) - 1) for s_ in np.linspace(0, 1, 7)])
        rvs = (seg - c) - np.outer((seg - c) @ u, u)
        th = np.arctan2(rvs @ e1, rvs @ e0)
        dth = (np.diff(th) + np.pi) % (2 * np.pi) - np.pi
        return int(round(abs(float(np.degrees(dth.sum())))))


def brief(r):
    if r.get('no_handle'):
        return 'no handle'
    fw = ' '.join(f"{f[0]}{r[f]['wrap_deg']}/{r[f]['gap_cm']}" for f in LONG if f in r)
    return (f"off {r['offset_cm']} (palmar {r['handle_palmar_of_channel_cm']}, tipward {r['handle_tipward_of_channel_cm']})"
            f" ang {r['angle_deg']} depth {r['depth_cm']} R {r['radius_cm']} sink {r['sink_cm']} {r['sink_by']} | {fw}"
            f" | thumb {r.get('thumb')} | fails {r['fails']}")


if __name__ == '__main__':
    body, side, prop, node, clip, t = sys.argv[1:7]
    am = AuditMeasure(body, side, prop, node)
    print('PALM surface', round(am.PALM_SURF * 100, 2), 'cm')
    print(brief(am.frame(am.world(clip, float(t)))))
