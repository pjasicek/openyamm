"""V-C2b-forge: SupportArm (support_arm.py) with a body-clearance term.

Every (s, rho, phi) state of the support solve also gets the depth of the arm's skin in the rest of the body, measured
as the shared gate's arm_body_penetration does it (hand + finger samples with weight > 0.3, forearm samples with weight
> 0.5, against the skin of every face outside the limb: Clavicle/UpperArm/Forearm/Hand/Finger weight <= 0.2, exact
signed rule of gatesdf.ExactSigned, nearest triangle through surface samples: CandSigned). The arm's samples are skinned per state from the state's upper-arm, forearm,
twist and hand world matrices (fingers at the polished fist's rotations, other children carried by their parent), so
the Viterbi path avoids the head, the apron plates and the other hand instead of finding them in the gate afterwards.

cfg keys (all optional): body_w (cost per mm^2 above body_ok_mm, default 0 = off), body_ok_mm (1.0), body_lin
(cost per mm, 2.0), body_hand_n / body_fore_n (sample counts, 160 / 70), body_pad_mm (0.0: extra skin thickness).
"""
import numpy as np

from support_arm import SupportArm
from fistkit import rg
from gatesdf import ExactSigned, _pt_tri_dist
from scipy.spatial import cKDTree

DEG = np.pi / 180



class CandSigned(ExactSigned):
    """gatesdf.ExactSigned whose nearest triangle is found through surface samples (every triangle sampled about
    every `spacing` m over its area and along its edges) instead of the 32 nearest centroids: the centroid search
    misses big triangles (apron plates, the maul's 1.46 m haft strip), so depths and signs near them were wrong
    (probe 1.3 mm where the gate measures 14.0 mm). With it the probe reproduces the gate's arm_body rows exactly."""

    def __init__(self, rest, faces, all_faces=None, spacing=0.015):
        super().__init__(rest, faces, all_faces)
        T = self.tris
        e = [np.linalg.norm(T[:, (i + 1) % 3] - T[:, i], axis=1) for i in range(3)]
        area = 0.5 * np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1)
        rng = np.random.default_rng(3)
        bary, tri = [np.tile(np.eye(3), (len(T), 1))], [np.repeat(np.arange(len(T)), 3)]
        na = np.ceil(area / spacing ** 2).astype(int)
        for k in np.unique(na[na > 0]):
            sel = np.flatnonzero(na == k)
            u = rng.random((len(sel), k, 2)); fl = u.sum(2) > 1; u[fl] = 1 - u[fl]
            bary.append(np.stack([1 - u[..., 0] - u[..., 1], u[..., 0], u[..., 1]], -1).reshape(-1, 3))
            tri.append(np.repeat(sel, k))
        for i in range(3):                            # points along every edge (slivers have little area)
            ne = np.floor(e[i] / spacing).astype(int)
            for k in np.unique(ne[ne > 0]):
                sel = np.flatnonzero(ne == k)
                w = (np.arange(1, k + 1) / (k + 1))
                B = np.zeros((len(sel), k, 3)); B[..., i] = 1 - w; B[..., (i + 1) % 3] = w
                bary.append(B.reshape(-1, 3)); tri.append(np.repeat(sel, k))
        bary = np.concatenate(bary); self.stri = np.concatenate(tri)
        self.stree = cKDTree(np.einsum('sk,skj->sj', bary, T[self.stri]))

    def closest(self, pts, k=8):
        pts = np.atleast_2d(pts)
        _, idx = self.stree.query(pts, k=k, workers=-1)
        cand = self.stri[idx.reshape(len(pts), k)]
        d = np.empty(len(pts)); fi = np.empty(len(pts), int)
        for s in range(0, len(pts), 4096):
            I = cand[s:s + 4096]
            dd = _pt_tri_dist(pts[s:s + 4096], self.tris[I])
            m = np.argmin(dd, axis=1)
            d[s:s + 4096] = dd[np.arange(len(I)), m]; fi[s:s + 4096] = I[np.arange(len(I)), m]
        return d, fi

class SupportArmBody(SupportArm):
    def __init__(self, body, side, X, rail_axis, rail_point, cfg, finger_rot=None):
        super().__init__(body, side, X, rail_axis, rail_point, cfg)
        self.finger_rot = finger_rot or {}
        self.body_w = cfg.get('body_w', 0.0)
        if self.body_w <= 0:
            return
        m = body.mesh; s = side
        # forge3: cfg 'limb_extra' (patterns, '{s}' = side) adds bones to the limb (B_ForgeGauntlet_{s}: the lead's
        # ruling that the forearm gauntlets are part of their own arm, as gates_forge.json's limb_L/limb_R)
        limb = m.weight([f'B_{s}_{x}*' for x in ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Finger')]
                        + [x.format(s=s) for x in cfg.get('limb_extra', [])]) > .2
        self.bmask = (~limb)[m.faces].all(1)
        self.bfaces = m.faces[self.bmask]
        hand = np.flatnonzero(m.weight([f'B_{s}_Hand*', f'B_{s}_Finger*']) > .3)
        fore = np.flatnonzero((m.weight([f'B_{s}_Forearm*']) > .5) & ~(m.weight([f'B_{s}_Hand*', f'B_{s}_Finger*']) > .3))
        rng = np.random.default_rng(0)

        def fps(ids, n):                                # farthest-point subsample on the rest mesh
            if len(ids) <= n:
                return ids
            P = m.vertices[ids]; pick = [int(rng.integers(len(ids)))]
            d = np.linalg.norm(P - P[pick[0]], axis=1)
            for _ in range(n - 1):
                k = int(np.argmax(d)); pick.append(k)
                d = np.minimum(d, np.linalg.norm(P - P[k], axis=1))
            return ids[pick]
        self.hid = fps(hand, cfg.get('body_hand_n', 160))
        self.fid = fps(fore, cfg.get('body_fore_n', 70))
        a = self.arm
        # anchors: 0 upper arm, 1 forearm, 2 twist, 3 hand
        self.anchor_nodes = [a.u, a.f, a.tw if a.tw is not None else a.f, a.h]
        self.cache = {}

    # -- per-frame preparation -------------------------------------------------------------------------------
    def _anchor_of(self, j):
        """Nearest anchor (0-3) among j and its ancestors, or None."""
        a = self.arm
        order = [(a.h, 3)] + ([(a.tw, 2)] if a.tw is not None else []) + [(a.f, 1), (a.u, 0)]
        n = j
        while n is not None:
            for node, c in order:
                if n == node:
                    return c
            n = self.b.parents.get(n)
        return None

    def _rel(self, P, ti, j, anc_node):
        """Matrix of node j relative to its anchor node, with the polished finger rotations."""
        chain = []
        n = j
        while n != anc_node:
            chain.append(n)
            n = self.b.parents[n]
        M = np.eye(4)
        for i in reversed(chain):
            L = P.lmat(ti, i)
            if i in self.finger_rot:
                sc = P.loc['s'][ti, i]
                L[:3, :3] = rg.rotation(self.finger_rot[i]) * sc[None, :]
            M = M @ L
        return M

    def prepare(self, P, ti):
        m = self.b.mesh
        pts = self.b.skin(P.W[ti])
        ex = CandSigned(pts, self.bfaces, m.faces, self.cfg.get('body_spacing', 0.015))
        ids = np.concatenate([self.hid, self.fid])
        mats = P.W[ti][m.skin_nodes] @ m.bind                # (J,4,4) current
        vh = np.concatenate([m.vertices[ids], np.ones((len(ids), 1))], 1)
        Q = np.zeros((4, len(ids), 4)); const = np.zeros((len(ids), 3))
        anc_cache = {}
        for k in range(m.weights.shape[1]):
            for row, v in enumerate(ids):
                w = m.weights[v, k]
                if w <= 0:
                    continue
                node = m.skin_nodes[m.joints[v, k]]
                if node not in anc_cache:
                    c = self._anchor_of(node)
                    anc_cache[node] = (c, None if c is None else self._rel(P, ti, node, self.anchor_nodes[c]))
                c, rel = anc_cache[node]
                if c is None:
                    const[row] += w * (mats[m.joints[v, k]] @ vh[row])[:3]
                else:
                    Q[c, row] += w * (rel @ m.bind[m.joints[v, k]] @ vh[row])
        a = self.arm
        sc = [np.linalg.norm(P.W[ti, nd, :3, :3], axis=0) for nd in self.anchor_nodes]
        t_tw = P.loc['t'][ti, a.tw] if a.tw is not None else np.zeros(3)
        self.cache[ti] = dict(ex=ex, Q=Q, const=const, nh=len(self.hid), sc=sc, t_tw=t_tw, tree=ex.stree)

    def depth_mm(self, ti, S, e, w, Up, Fp, Tw, Hr, rows=None):
        """Arm skin depth in the body (mm, >= 0) for arrays of states: S (3,), e/w (K,3), rotations (K,3,3)."""
        c = self.cache[ti]
        K = len(e)
        M = np.zeros((4, K, 4, 4)); M[..., 3, 3] = 1
        M[0, :, :3, :3] = Up * c['sc'][0][None, None, :]; M[0, :, :3, 3] = S
        M[1, :, :3, :3] = Fp * c['sc'][1][None, None, :]; M[1, :, :3, 3] = e
        M[2, :, :3, :3] = Tw * c['sc'][2][None, None, :]
        M[2, :, :3, 3] = e + np.einsum('kij,j->ki', M[1, :, :3, :3], c['t_tw'])
        M[3, :, :3, :3] = Hr * c['sc'][3][None, None, :]; M[3, :, :3, 3] = w
        sel = slice(None) if rows is None else rows
        pos = np.einsum('ckij,cnj->kni', M[:, :, :3, :], c['Q'][:, sel]) + c['const'][sel][None]
        flat = pos.reshape(-1, 3)
        pad = self.cfg.get('body_pad_mm', 0.0) / 1000
        # pre-filter: only points within 3 cm of the body skin (vertices + surface samples) can be inside it
        near, _ = c['tree'].query(flat, distance_upper_bound=0.03 + pad, workers=-1)
        sd = np.full(len(flat), np.inf)
        cand = np.flatnonzero(np.isfinite(near))
        if len(cand):
            sd[cand] = c['ex'].signed(flat[cand])
        sd = sd.reshape(K, -1)
        return np.maximum(0.0, -(sd.min(1) - pad)) * 1000

    # -- states with the body term -----------------------------------------------------------------------------
    def states(self, P, ti, M, s_auth, avoid=None):
        out = super().states(P, ti, M, s_auth, avoid)
        if self.body_w <= 0:
            return out
        if ti not in self.cache:
            self.prepare(P, ti)
        a = self.arm
        S = P.W[ti, a.u, :3, 3]
        Up = np.array([st[4] for st in out]); Fp = np.array([st[5] for st in out])
        Hr = np.array([st[6] for st in out]); Tw = np.array([st[7] for st in out])
        # positions: e from the upper arm, w from the forearm (bone lengths fixed)
        Lu_loc = P.loc['t'][ti, a.f] * np.linalg.norm(P.W[ti, a.u, :3, :3], axis=0)
        Lf_loc = P.loc['t'][ti, a.h] * np.linalg.norm(P.W[ti, a.f, :3, :3], axis=0)
        e = S + np.einsum('kij,j->ki', Up, Lu_loc)
        w = e + np.einsum('kij,j->ki', Fp, Lf_loc)
        nh = self.cache[ti]['nh']; npv = len(self.p_vals)
        # hand samples depend (almost only) on (s, rho): one representative per block of phi states
        rep = np.arange(0, len(out), npv)
        dh = self.depth_mm(ti, S, e[rep], w[rep], Up[rep], Fp[rep], Tw[rep], Hr[rep], rows=slice(0, nh))
        d = np.repeat(dh, npv)
        for s0 in range(0, len(out), 600):
            sl = slice(s0, s0 + 600)
            d[sl] = np.maximum(d[sl], self.depth_mm(ti, S, e[sl], w[sl], Up[sl], Fp[sl], Tw[sl], Hr[sl],
                                                    rows=slice(nh, None)))
        ok = self.cfg.get('body_ok_mm', 1.0)
        extra = self.body_w * np.maximum(0, d - ok) ** 2 + self.cfg.get('body_lin', 2.0) * d
        self.cache[ti]['depth'] = d
        return [(st[0] + x,) + tuple(st[1:]) + (dd,) for st, x, dd in zip(out, extra, d)]

    def solve(self, P, frames, Ms, s_auth, log, avoid=None):
        chosen = super().solve(P, frames, Ms, s_auth, log, avoid)
        if self.body_w > 0:
            dd = [c[-1] for c in chosen]
            log['body_mm_max'] = round(float(max(dd)), 2)
            log['body_mm'] = [round(float(x), 1) for x in dd][::4]
            self.cache = {}
        return chosen
