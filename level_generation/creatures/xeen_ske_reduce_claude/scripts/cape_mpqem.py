#!/usr/bin/env python3
"""Pose-aware half-edge collapse of the cloth cape's outer sheet (the MM9 reductions' mpqem.py, Highwayman copy,
cut down to one cloth sheet; xeen_dwa1_reduce_claude / xeen_ske_reduce_claude, 2026-12-01).

    cape_mpqem.py <glb> <out.npz> <ratio,...> [--hz 10] [--death-hz 20] [--bw 1.0]

Why: the cape is a regular 41 x 34 grid on 13 x 7 cloth bones; it is flat or gently pleated at rest and curls, folds
and lies on the floor in the clips. A rest-pose quadric (MeshLab) cannot tell which grid lines carry those bends.
Each collapse is scored over every clip (10 Hz, Death 20 Hz): one plane quadric per pose plus the rest 5-D
position + UV quadric, cost = mean + MAXW x max over poses, so a vertex goes only where the sheet stays flat in
every pose and the texture does not slide.

Half-edge collapse only removes vertices: every output corner is a source vertex (position, normal, UV, joints and
weights exact). Only the outer sheet is cut; the inner sheet is re-emitted as the reversed twins of the surviving
outer faces (the inner vertex = outer + 1394, exact by construction: cape_lib.structure checks it) and the four edge
strips are rebuilt between the surviving boundary points (cape_lib.assemble), so the shell stays closed and 6 mm thick.
Changes against the Highwayman's Prim:
- open-boundary vertices may slide along their boundary onto a boundary neighbour (the four grid corners stay); the
  boundary curve is held by boundary planes (through the edge, across the face) in every pose, weight BW;
- no texture guard (one procedural chart, the cloth texture is a function of the grid's (u, v));
- several targets in one run: the snapshots are nested (LOD1 is a further cut of LOD0).
Checks per collapse as the Highwayman's: link condition, no rest flip (dot >= 0.5) or pose flip (dot >= 0.2), no UV
flip, triangle quality not below min(0.2, old)."""
import argparse
import heapq
import json
from pathlib import Path

import numpy as np

import cape_lib as cl

MAXW = float(__import__("os").environ.get("MP_MAXW", "0.1"))
W5 = 1.0


def cross2(a, b):
    return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


def quality(p):
    a = np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) / 2
    s = ((p[1] - p[0]) ** 2).sum() + ((p[2] - p[1]) ** 2).sum() + ((p[0] - p[2]) ** 2).sum()
    return 4 * np.sqrt(3) * a / max(s, 1e-20)


class Sheet:
    def __init__(self, X, UV, T, XS, corners, bw):
        self.X, self.UV, self.XS = X, UV, XS                  # rest (n,3), uv (n,2), posed (S,n,3)
        self.T = T.copy()
        self.n = len(X)
        self.alive = np.ones(len(T), bool)
        self.vfaces = [set() for _ in range(self.n)]
        for f, t in enumerate(self.T):
            for v in t:
                self.vfaces[v].add(f)
        edges = {}
        for f, t in enumerate(self.T):
            for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                edges.setdefault((min(a, b), max(a, b)), []).append(f)
        self.bedges = {e: fs[0] for e, fs in edges.items() if len(fs) == 1}
        assert all(len(fs) <= 2 for fs in edges.values())
        self.bnd = np.zeros(self.n, bool)
        for a, b in self.bedges:
            self.bnd[a] = self.bnd[b] = True
        self.locked = np.zeros(self.n, bool)
        self.locked[list(corners)] = True
        self.free0 = len(T)
        self._quadrics(bw)

    def _quadrics(self, bw):
        T, XS = self.T, self.XS
        S = XS.shape[0]
        n = np.cross(XS[:, T[:, 1]] - XS[:, T[:, 0]], XS[:, T[:, 2]] - XS[:, T[:, 0]])
        A = np.linalg.norm(n, axis=-1, keepdims=True) / 2
        nu = n / np.maximum(2 * A, 1e-20)
        d = -(nu * XS[:, T[:, 0]]).sum(-1, keepdims=True)
        p = np.concatenate([nu, d], -1)
        K = A[..., None] * p[..., :, None] * p[..., None, :]
        Q = np.zeros((S, self.n, 4, 4))
        for k in range(3):
            np.add.at(Q, (slice(None), T[:, k]), K)
        # boundary planes: through the boundary edge, containing the face normal (holds the hem and side curves)
        for (a, b), f in self.bedges.items():
            e = XS[:, b] - XS[:, a]
            L2 = (e ** 2).sum(-1, keepdims=True)
            m = np.cross(e, nu[:, f])
            m /= np.maximum(np.linalg.norm(m, axis=-1, keepdims=True), 1e-20)
            dd = -(m * XS[:, a]).sum(-1, keepdims=True)
            pp = np.concatenate([m, dd], -1)
            Kb = bw * L2[..., None] * pp[..., :, None] * pp[..., None, :]
            Q[:, a] += Kb
            Q[:, b] += Kb
        self.Q = Q
        X, U = self.X, self.UV
        a3 = np.linalg.norm(np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]), axis=1).sum()
        auv = np.abs(cross2(U[T[:, 1]] - U[T[:, 0]], U[T[:, 2]] - U[T[:, 0]])).sum()
        self.s = np.sqrt(a3 / max(auv, 1e-20))
        Q5 = np.zeros((self.n, 6, 6))
        for f in range(len(T)):
            pts = [np.concatenate([X[T[f, k]], self.s * U[T[f, k]]]) for k in range(3)]
            Q5[T[f]] += self._q5(pts)
        self.Q5 = Q5

    @staticmethod
    def _q5(pts):
        p0, p1, p2 = pts
        e1 = p1 - p0; l1 = np.linalg.norm(e1)
        area = np.linalg.norm(np.cross(pts[1][:3] - p0[:3], pts[2][:3] - p0[:3])) / 2
        if l1 < 1e-12:
            return np.zeros((6, 6))
        e1 /= l1
        e2 = p2 - p0 - np.dot(e1, p2 - p0) * e1; l2 = np.linalg.norm(e2)
        if l2 < 1e-12:
            return np.zeros((6, 6))
        e2 /= l2
        A = np.eye(5) - np.outer(e1, e1) - np.outer(e2, e2)
        b = np.dot(p0, e1) * e1 + np.dot(p0, e2) * e2 - p0
        c = np.dot(p0, p0) - np.dot(p0, e1) ** 2 - np.dot(p0, e2) ** 2
        M = np.zeros((6, 6)); M[:5, :5] = A; M[:5, 5] = b; M[5, :5] = b; M[5, 5] = c
        return area * M

    def neighbours(self, u):
        return {int(v) for f in self.vfaces[u] for v in self.T[f] if v != u}

    def is_bedge(self, f, a, b):
        """edge (a, b) of live face f is on the open boundary (no other live face shares it)"""
        return len(self.vfaces[a] & self.vfaces[b]) == 1

    def candidate(self, u, v):
        fu = self.vfaces[u]; fv = self.vfaces[v]
        edge = fu & fv
        if self.bnd[u]:
            if len(edge) != 1 or not self.bnd[v]:
                return None
        elif len(edge) != 2:
            return None
        opp = {int(w) for f in edge for w in self.T[f] if w != u and w != v}
        if self.neighbours(u) & self.neighbours(v) != opp:
            return None
        moved = [f for f in fu if f not in edge]
        if not moved:
            return None
        Tm = self.T[moved].copy(); Tm[Tm == u] = v
        X, U = self.X, self.UV
        for f, t in zip(moved, Tm):
            old = self.T[f]
            n0 = np.cross(X[old[1]] - X[old[0]], X[old[2]] - X[old[0]])
            n1 = np.cross(X[t[1]] - X[t[0]], X[t[2]] - X[t[0]])
            l0, l1 = np.linalg.norm(n0), np.linalg.norm(n1)
            if l1 < 1e-12 or np.dot(n0, n1) < 0.5 * l0 * l1:
                return None
            if quality(X[t]) < min(0.2, quality(X[old])):
                return None
            a0 = cross2(U[old[1]] - U[old[0]], U[old[2]] - U[old[0]]); a1 = cross2(U[t[1]] - U[t[0]], U[t[2]] - U[t[0]])
            if a0 * a1 <= 0 or abs(a1) < 1e-12:
                return None
        XS = self.XS
        old = self.T[moved]
        n0 = np.cross(XS[:, old[:, 1]] - XS[:, old[:, 0]], XS[:, old[:, 2]] - XS[:, old[:, 0]])
        n1 = np.cross(XS[:, Tm[:, 1]] - XS[:, Tm[:, 0]], XS[:, Tm[:, 2]] - XS[:, Tm[:, 0]])
        l0 = np.linalg.norm(n0, axis=-1); l1 = np.linalg.norm(n1, axis=-1)
        ok = (n0 * n1).sum(-1) >= 0.2 * l0 * l1
        if not np.all(ok | (l0 < 1e-10)):
            return None
        h = np.concatenate([XS[:, v], np.ones((XS.shape[0], 1))], 1)
        e = np.einsum('si,sij,sj->s', h, self.Q[:, u], h)
        cost = float(e.mean() + MAXW * e.max())
        h5 = np.concatenate([X[v], self.s * U[v], [1.0]])
        cost += W5 * float(h5 @ self.Q5[u] @ h5)
        return max(cost, 0.0)

    def run(self, targets, log):
        """targets: face counts, descending; returns {target: live faces}"""
        heap = []; ver = np.zeros(self.n, np.int64)

        def push(u):
            if self.locked[u] or not self.vfaces[u]:
                return
            best = None
            for v in self.neighbours(u):
                c = self.candidate(u, v)
                if c is not None and (best is None or c < best[0]):
                    best = (c, v)
            if best:
                heapq.heappush(heap, (best[0], int(u), best[1], int(ver[u])))
        for u in range(self.n):
            push(u)
        alive = self.free0; worst = 0.0
        snaps = {}
        todo = sorted(targets, reverse=True)
        while todo:
            while todo and alive <= todo[0]:
                snaps[todo[0]] = (self.T[self.alive].copy(), worst)
                todo.pop(0)
            if not todo or not heap:
                break
            cost, u, v, vv = heapq.heappop(heap)
            if vv != ver[u] or not self.vfaces[u]:
                continue
            c = self.candidate(u, v)
            if c is None or abs(c - cost) > 1e-12 + 1e-6 * cost:
                ver[u] += 1; push(u); continue
            ring = self.neighbours(u)
            fu = set(self.vfaces[u]); edge = fu & self.vfaces[v]
            for f in edge:
                self.alive[f] = False
                for w in self.T[f]:
                    self.vfaces[w].discard(f)
                alive -= 1
            for f in fu - edge:
                k = int(np.flatnonzero(self.T[f] == u)[0])
                self.T[f, k] = v
                self.vfaces[v].add(f)
            self.vfaces[u] = set()
            self.Q[:, v] += self.Q[:, u]; self.Q5[v] += self.Q5[u]
            worst = max(worst, cost)
            for w in ring | {v}:
                ver[w] += 1; push(w)
        for t in todo:                                     # the heap ran dry before this target
            snaps[t] = (self.T[self.alive].copy(), worst)
            log.append(f'target {t}: stopped at {alive} (no allowed collapse left)')
        return snaps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('glb')
    ap.add_argument('out')
    ap.add_argument('ratios')
    ap.add_argument('--hz', type=float, default=10.0)
    ap.add_argument('--death-hz', type=float, default=20.0)
    ap.add_argument('--bw', type=float, default=1.0)
    ap.add_argument('--keep-rows', default='', help='grid rows kept exactly, e.g. 0 (the collar edge on the shoulders)')
    a = ap.parse_args()
    model = cl.load(a.glb)
    _, mi = cl.body_mesh(model)
    ci = cl.cape_index(model, mi)
    P, N, UV, J, W, I = cl.prim_arrays(model, model.doc['meshes'][mi]['primitives'][ci])
    st = cl.structure(P, UV, J, W, I)
    ng, nf, nu, nv = st['ng'], st['nf'], st['nu'], st['nv']
    poses = cl.pose_times(model, a.hz, a.death_hz)
    XS = np.stack([cl.skin(P[:ng], J[:ng], W[:ng], cl.joint_mats(model, c, t)[0]) for c, t in poses])
    print('POSES', len(poses), flush=True)
    corners = [0, nu - 1, (nv - 1) * nu, nv * nu - 1]
    sheet = Sheet(P[:ng], UV[:ng], I[:nf], XS, corners, a.bw)
    for r in [int(x) for x in a.keep_rows.split(',') if x]:
        sheet.locked[r * nu:(r + 1) * nu] = True
        print('row %d kept exactly' % r)
    ratios = [float(r) for r in a.ratios.split(',')]
    targets = [int(round(nf * r)) for r in ratios]
    log = []
    snaps = sheet.run(targets, log)
    out = {}
    info = {'glb': a.glb, 'poses': len(poses), 'hz': a.hz, 'death_hz': a.death_hz, 'bw': a.bw, 'steps': {}}
    for r, t in zip(ratios, targets):
        Tout, worst = snaps[t]
        full = cl.assemble(I, st, Tout)
        tag = 'r%02d' % int(round(r * 100))
        out[tag] = full
        info['steps'][tag] = {'ratio': r, 'outer': int(len(Tout)), 'cape': int(len(full)),
                              'vertices_outer': int(len(np.unique(Tout))), 'worst_cost': worst}
        print(tag, 'outer', len(Tout), 'cape', len(full), 'outer vertices', len(np.unique(Tout)), flush=True)
    for line in log:
        print('  ', line)
    np.savez(a.out, **out)
    Path(a.out).with_suffix('.json').write_text(json.dumps(info, indent=1))


if __name__ == '__main__':
    main()
