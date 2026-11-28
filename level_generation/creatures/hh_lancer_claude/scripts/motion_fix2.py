"""V-C2b-forge copy of hh_nobles_claude/scripts/motion_fix_court.py: support hands use support_arm2.SupportArmBody
(cfg "body_w" > 0 adds the gate's arm-into-body depth to every support state; fingers at the polished fist). A hand
listed twice in a prop's "hands" is solved twice in that order (R, L, R: the first hand then sees the second's final
pose; its authored station is then the first solve's). "prop_offset": {clip: [{"prop", "world": [x, y, z] m,
"window", "ramp"}]} moves a held prop's world path (the hands follow); free_arm "offset" (+ "offset_window",
"offset_ramp") carries a free hand by a world offset. forge2: support cfg "s_add" ([[t, ds], ...], linear) moves
the authored slide target along the haft over a window (with a high w_s the hand follows it); free_arm clear_prop
"prop_rounds", "radial": "centroid"; "grid_only" may list clips; a hand entry's "only_clips" limits it; "keep_npz":
{clip: npz} copies a clip's channels from an earlier fix. Same npz format
(motion_fix.py apply).
Court docstring:
V-C2b-court copy of hh_lancer_claude/scripts/motion_fix.py (imports its toolkit from there). Added:
free_arm option "clear_body" (the free arm rebuilt on a wrist path pushed out of the body skin by the gate's own
arm_body measure, in rounds), "body_margin", "body_rounds"; "local_bump": {clip: [[bone, t0, t1, local axis, deg]]};
court8: "pose_from": {clip: [[source clip, time, [bones], t0, t1, ramp]]} (local rotations eased to a source pose).
Original docstring:
V-C2 demonfix: solved fists, hand stations, arm/head/feet clearances on the runtime GLB animation (no Blender).

    motion_fix.py solve <spec.json>            reads spec['body'] (the pre-fix export copy), writes spec['out'] (npz)
    motion_fix.py apply <in.glb> <out.glb> <npz>   replaces the solved channels (assemble.py's last step)

Only animation channels change (geometry, skins, materials stay byte-identical in meaning). Every prop keeps its
authored WORLD path (aim, slam, floor clearances); the hands move to the props instead:
- hand station: per held frame the hand is moved (two-bone arm IK, elbow plane kept, hand world rotation kept) so its
  palm rests on the grip surface (palm skin <= 0.6 mm inside, touching) and, for a "slide" hand, so it stays at one
  station along the grip axis (a support hand that slid 6-20 cm along the haft read as not holding);
- fists: each finger curls about its own joint axes (grid search, proximal..distal angles, then a refinement) until
  its skin touches the grip surface without entering the prop (the playbook's "solve the fist per finger around a
  fixed handle"); the thumb swings across first. A hand rigid on its prop gets one fist in all clips;
- arm-body: the elbow swivels about the shoulder-wrist line (hand fixed) where the forearm enters the body;
- head: the neck pitches back where the head sinks into the shoulders;
- feet: the pelvis lifts by the sole's depth below the floor, eased in and out.
The prop node's local transform is then recomputed so the prop's world transform equals the authored one.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'hh_lancer_claude' / 'scripts'))
from fistkit import Body, Prop, CI, rg, mat_to_quat, axis_angle, continuous, surface_samples  # noqa: E402

DEG = np.pi / 180
PEN_FREE = 0.0008          # finger skin allowed inside the prop before the solver penalises it (m)


def chain(side, f):
    if f == 0:
        return [f'B_{side}_Finger0', f'B_{side}_Finger0.001', f'B_{side}_Finger0.002'] if side == 'R' else \
            [f'B_{side}_Finger0', f'B_{side}_Finger01', f'B_{side}_Finger02']
    return [f'B_{side}_Finger{f}', f'B_{side}_Finger{f}1', f'B_{side}_Finger{f}2']


def rot_between(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b)
    v = np.cross(a, b); s = np.linalg.norm(v); c = a @ b
    if s < 1e-12:
        return np.eye(3)
    return axis_angle(v / s, np.arctan2(s, c))


class Pose:
    """Mutable local TRS of one clip at fixed times, with world matrices kept current per frame."""

    def __init__(self, body, clip, times):
        self.b = body; self.times = np.asarray(times)
        self.loc = body.local(clip, self.times)
        self.W = body.world(self.loc)
        self.touched = set()

    def lmat(self, ti, i):
        m = np.eye(4)
        m[:3, :3] = rg.rotation(self.loc['r'][ti, i]) * self.loc['s'][ti, i][None, :]
        m[:3, 3] = self.loc['t'][ti, i]
        return m

    def refresh(self, ti):
        b = self.b
        for i in b.order:
            L = self.lmat(ti, i)
            self.W[ti, i] = self.W[ti, b.parents[i]] @ L if i in b.parents else rg.C @ L

    def set_world_rot(self, ti, i, Rw):
        p = self.b.parents[i]
        Pw = self.W[ti, p, :3, :3]
        Pw = Pw / np.linalg.norm(Pw, axis=0)
        self.loc['r'][ti, i] = mat_to_quat(Pw.T @ Rw)
        self.touched.add((i, 'rotation'))
        self.refresh(ti)

    def set_world(self, ti, i, M):
        p = self.b.parents[i]
        L = np.linalg.inv(self.W[ti, p]) @ M
        s = np.linalg.norm(L[:3, :3], axis=0)
        self.loc['r'][ti, i] = mat_to_quat(L[:3, :3] / s)
        self.loc['t'][ti, i] = L[:3, 3]
        self.touched.add((i, 'rotation')); self.touched.add((i, 'translation'))
        self.refresh(ti)

    def rotw(self, ti, i):
        R = self.W[ti, i, :3, :3]
        return R / np.linalg.norm(R, axis=0)


def ik_move(P, ti, side, d):
    """Moves the wrist by world vector d with a true hinge: the elbow flexes about the upper arm's local Z (the
    shared gate's hinge), then the upper arm turns minimally about the shoulder; the hand keeps its world rotation."""
    n = P.b.names
    U, F, H = n[f'B_{side}_UpperArm'], n[f'B_{side}_Forearm'], n[f'B_{side}_Hand']
    if np.linalg.norm(d) < 1e-7:
        return
    S = P.W[ti, U, :3, 3].copy(); T = P.W[ti, H, :3, 3] + d
    RH = P.rotw(ti, H)
    c = np.linalg.norm(T - S)
    base = P.loc['r'][ti, F].copy()
    E = P.W[ti, F, :3, 3]; Wr = P.W[ti, H, :3, 3]
    hz = P.rotw(ti, U)[:, 2]
    dl = np.linspace(-1.5, 1.5, 601)
    Ws = np.stack([E + axis_angle(hz, x) @ (Wr - E) for x in dl])
    up = E - S
    fl = np.arctan2(np.cross(up, Ws - E) @ hz, (Ws - E) @ up)
    f0 = np.arctan2(np.cross(up, Wr - E) @ hz, (Wr - E) @ up)
    ok = (np.sign(fl) == np.sign(f0)) & (np.abs(fl) > 4 * DEG) if abs(f0) > 2 * DEG else np.ones(len(dl), bool)
    err = np.abs(np.linalg.norm(Ws - S, axis=1) - c) + np.where(ok, 0, 10)
    k = int(np.argmin(err)); delta = dl[k]
    lo, hi = dl[max(k - 1, 0)], dl[min(k + 1, len(dl) - 1)]
    for _ in range(30):                     # golden-section refinement inside the valid bracket
        m1, m2 = lo + 0.382 * (hi - lo), lo + 0.618 * (hi - lo)
        e1 = abs(np.linalg.norm(E + axis_angle(hz, m1) @ (Wr - E) - S) - c)
        e2 = abs(np.linalg.norm(E + axis_angle(hz, m2) @ (Wr - E) - S) - c)
        lo, hi = (lo, m2) if e1 < e2 else (m1, hi)
    if ok[k]:
        delta = 0.5 * (lo + hi)
    P.loc['r'][ti, F] = mat_to_quat(axis_angle([0, 0, 1], delta) @ rg.rotation(base))
    P.refresh(ti)
    P.touched.add((F, 'rotation'))
    Wn = P.W[ti, H, :3, 3]
    P.set_world_rot(ti, U, rot_between(Wn - S, T - S) @ P.rotw(ti, U))
    P.set_world_rot(ti, H, RH)


def swivel(P, ti, side, ang):
    """Rotates the upper arm + forearm about the shoulder-wrist line (hand world transform kept)."""
    n = P.b.names
    U, H = n[f'B_{side}_UpperArm'], n[f'B_{side}_Hand']
    S, Wr = P.W[ti, U, :3, 3], P.W[ti, H, :3, 3]
    RH = P.rotw(ti, H)
    R = axis_angle(Wr - S, ang)
    P.set_world_rot(ti, U, R @ P.rotw(ti, U))
    P.set_world_rot(ti, H, RH)


class Grip:
    """A prop's grip for one hand, in prop-local Z-up coordinates."""

    def __init__(self, prop, selector, grip_point_gltf=None, spacing=0.0012):
        self.prop = prop
        gm = prop.select(selector)
        gfaces = prop.faces[gm[prop.faces].all(1)]
        v = prop.rest[gm]
        c = v.mean(0); _, _, vt = np.linalg.svd(v - c)
        self.axis = vt[0]; self.centre = c
        if grip_point_gltf is not None:
            g = np.array(grip_point_gltf, float)
            self.station = np.array([g[0], -g[2], g[1]])
        else:
            self.station = c
        self.gs = self._samples(gfaces, spacing)[0]
        self.gtree = cKDTree(self.gs)

    def _samples(self, faces, spacing):
        tris = self.prop.rest[faces]
        area = 0.5 * np.linalg.norm(np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]), axis=1)
        n_per = np.maximum(1, np.ceil(area / spacing ** 2)).astype(int)
        pts, fid = [], []
        rng = np.random.default_rng(1)
        for k in np.unique(n_per):
            sel = np.flatnonzero(n_per == k)
            p, f = surface_samples(self.prop.rest, faces[sel], int(k), seed=int(k))
            pts.append(p); fid.append(sel[f])
        pts = np.concatenate([self.prop.rest[np.unique(faces)], *pts])
        return pts, None

    def solid_near(self, centre, radius=0.3, spacing=0.0015):
        """Signed-distance samples of the whole prop near a prop-local point (face normals, outward winding)."""
        tris = self.prop.rest[self.prop.faces]
        cen = tris.mean(1)
        keep = np.linalg.norm(cen - centre, axis=1) < radius
        faces = self.prop.faces[keep]; tris = tris[keep]
        nrm = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
        area = 0.5 * np.linalg.norm(nrm, axis=1)
        nrm = nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
        n_per = np.maximum(1, np.ceil(area / spacing ** 2)).astype(int)
        pts, nn = [], []
        for k in np.unique(n_per):
            sel = np.flatnonzero(n_per == k)
            p, f = surface_samples(self.prop.rest, faces[sel], int(k), seed=int(k) + 7)
            pts.append(p); nn.append(nrm[sel][f])
        return Solid(np.concatenate(pts), np.concatenate(nn))


class Solid:
    def __init__(self, pts, nrm):
        self.p, self.n = pts, nrm
        self.tree = cKDTree(pts)

    def sd(self, x, k=6):
        """Signed distance estimate: nearest samples' plane distance (majority sign of k neighbours)."""
        shp = x.shape[:-1]
        x = x.reshape(-1, 3)
        d, i = self.tree.query(x, k=k, distance_upper_bound=0.03, workers=-1)
        far = ~np.isfinite(d[:, 0])
        i = np.where(np.isfinite(d), i, 0); d = np.where(np.isfinite(d), d, 0.03)
        side = np.einsum('pkj,pkj->pk', x[:, None, :] - self.p[i], self.n[i])
        side[far] = 1
        inside = (side < 0).sum(1) > k // 2
        out = np.where(inside, -d[:, 0], d[:, 0])
        return out.reshape(shp)


class Finger:
    """Skinning of one finger chain's vertices with the chain's local rotations as free parameters."""

    def __init__(self, body, side, f):
        self.b = body; m = body.mesh
        self.names = chain(side, f)
        self.idx = [body.names[n] for n in self.names]
        joint_slot = {int(np.flatnonzero(m.skin_nodes == i)[0]): k for k, i in enumerate(self.idx)}
        w_chain = np.zeros((len(m.vertices), 3))
        for k in range(m.weights.shape[1]):
            for slot, j in joint_slot.items():
                w_chain[:, j] += np.where(m.joints[:, k] == slot, m.weights[:, k], 0)
        self.vid = np.flatnonzero(w_chain.sum(1) > 0.05)
        self.wc = w_chain[self.vid]
        self.seg = np.argmax(self.wc, 1)
        self.digit = np.flatnonzero(w_chain[self.vid].sum(1) > 0.3)   # the gate's digit group (weight > .3)
        self.v = m.vertices[self.vid]
        self.bind = [m.bind[int(np.flatnonzero(m.skin_nodes == i)[0])] for i in self.idx]
        self.u = [(B[:3, :3] @ self.v.T).T + B[:3, 3] for B in self.bind]   # bone-local positions

    def fixed_part(self, W):
        """Posed contribution of all non-chain bones (frame W)."""
        m = self.b.mesh
        mats = W[m.skin_nodes] @ m.bind
        out = np.zeros_like(self.v)
        chain_slots = {int(np.flatnonzero(m.skin_nodes == i)[0]) for i in self.idx}
        for k in range(m.weights.shape[1]):
            jj = m.joints[self.vid, k]; ww = m.weights[self.vid, k].copy()
            ww[np.isin(jj, list(chain_slots))] = 0
            mm = mats[jj]
            out += (np.einsum('nij,nj->ni', mm[:, :3, :3], self.v) + mm[:, :3, 3]) * ww[:, None]
        return out

    def posed(self, Wparent, locs, fixed):
        """locs: list of 3 arrays (C,4,4) local matrices per combo -> points (C,V,3)."""
        G = Wparent[None] @ locs[0]
        out = np.repeat(fixed[None], len(locs[0]), 0)
        for j in range(3):
            if j:
                G = G @ locs[j]
            out += (np.einsum('cij,vj->cvi', G[:, :3, :3], self.u[j]) + G[:, None, :3, 3]) * self.wc[None, :, j, None]
        return out


def local_mats(P, ti, i, axis, angles):
    """Local matrices of node i with its rotation post-multiplied by rotations about its own `axis`."""
    base = P.lmat(ti, i)
    out = np.repeat(base[None], len(angles), 0)
    for k, a in enumerate(angles):
        out[k, :3, :3] = base[:3, :3] @ axis_angle(axis, a)
    return out


def solve_finger(P, ti, fing, M_inv, grip, solid, start=None, thumb=False, span=None, axes_override=None,
                 nrm_world=None):
    """Grid search of three joint angles (relative to the clip's own local rotations at this frame)."""
    W = P.W[ti]
    parent = P.b.parents[fing.idx[0]]
    fixed = fing.fixed_part(W)
    Z = np.array([0., 0, 1]); X = np.array([1., 0, 0])

    def evaluate(combos, axes):
        a1, a2, a3 = combos.T
        L0 = np.stack([local_mats(P, ti, fing.idx[0], axes[0], [a])[0] for a in a1])
        L1 = np.stack([local_mats(P, ti, fing.idx[1], axes[1], [a])[0] for a in a2])
        L2 = np.stack([local_mats(P, ti, fing.idx[2], axes[2], [a])[0] for a in a3])
        pts = fing.posed(W[parent], [L0, L1, L2], fixed)              # (C,V,3) world
        loc = np.einsum('ij,cvj->cvi', M_inv[:3, :3], pts) + M_inv[:3, 3]
        sd = solid.sd(loc)                                             # (C,V)
        gd, _ = grip.gtree.query(loc.reshape(-1, 3), distance_upper_bound=0.08, workers=-1)
        gd = np.minimum(gd, 0.08)
        gd = gd.reshape(sd.shape)
        pen = np.maximum(0, -sd.min(1) - PEN_FREE)
        digit = gd[:, fing.digit].min(1)
        seg = [np.where(fing.seg[None] == j, gd, 1.0).min(1) for j in range(3)]
        c = 1e6 * pen ** 2 + 30 * np.maximum(digit - 0.0006, 0) ** 2 \
            + np.maximum(seg[2] - 0.001, 0) ** 2 + 0.4 * np.maximum(seg[1] - 0.001, 0) ** 2 \
            + 2e-4 * ((combos / DEG) ** 2).sum(1) * 1e-4 \
            + (0 if thumb else 1.0) * (combos[:, 2] > combos[:, 1] + 15 * DEG)
        return c, pen, digit, seg

    best = None
    axis_sets = [(X, Z, Z), (Z, Z, Z), (np.array([0., 1, 0]), Z, Z)] if thumb else [(Z, Z, Z)]
    if axes_override is not None:
        ax = [np.asarray(a, float) for a in axes_override]
        # positive curl moves the tip toward the palm side
        if nrm_world is not None:
            tip_rest = fing.posed(W[parent], [local_mats(P, ti, fing.idx[k], ax[k], [0.0]) for k in range(3)], fixed)[0]
            tip_bent = fing.posed(W[parent], [local_mats(P, ti, fing.idx[k], ax[k], [0.3]) for k in range(3)], fixed)[0]
            if ((tip_bent - tip_rest).mean(0) @ nrm_world) < 0:
                ax = [-a for a in ax]
        if thumb:
            # swing about the root's other axes, then flex about the handle axis
            Rr = W[fing.idx[0], :3, :3] / np.linalg.norm(W[fing.idx[0], :3, :3], axis=0)
            axis_sets = [(ax[0], ax[1], ax[2])] + [(e, ax[1], ax[2]) for e in (X, Z, np.array([0., 1, 0]))]
        else:
            axis_sets = [tuple(ax)]
    for axes in axis_sets:
        if start is None:
            if thumb:
                g = [np.arange(-60, 61, 10), np.arange(-20, 91, 10), np.arange(-20, 91, 10)]
            else:
                g = [np.arange(-20, 111, 10), np.arange(-10, 111, 10), np.arange(-10, 101, 10)]
        else:
            s = np.asarray(start) / DEG
            r = span or 15
            g = [s[k] + np.arange(-r, r + 0.1, 5) for k in range(3)]
        combos = np.stack(np.meshgrid(*g, indexing='ij'), -1).reshape(-1, 3) * DEG
        for chunk in range(0, len(combos), 400):
            cc = combos[chunk:chunk + 400]
            c, pen, digit, seg = evaluate(cc, axes)
            k = int(np.argmin(c))
            if best is None or c[k] < best[0]:
                best = (c[k], cc[k], axes)
    # refine
    for step in (2.5, 1.0):
        s = best[1] / DEG
        g = [s[k] + np.arange(-2 * step, 2 * step + 0.01, step) for k in range(3)]
        combos = np.stack(np.meshgrid(*g, indexing='ij'), -1).reshape(-1, 3) * DEG
        c, pen, digit, seg = evaluate(combos, best[2])
        k = int(np.argmin(c))
        if c[k] < best[0]:
            best = (c[k], combos[k], best[2])
    c, pen, digit, seg = evaluate(best[1][None], best[2])
    return best[1], best[2], {'pen_mm': float(pen[0] * 1000), 'digit_gap_mm': float(digit[0] * 1000),
                              'seg_mm': [float(s[0] * 1000) for s in seg]}


def apply_finger(P, ti, fing, angles, axes):
    for k, i in enumerate(fing.idx):
        L = local_mats(P, ti, i, axes[k], [angles[k]])[0]
        P.loc['r'][ti, i] = mat_to_quat(L[:3, :3])
        P.touched.add((i, 'rotation'))
    P.refresh(ti)


def palm_ids(body, side):
    return np.flatnonzero(body.mesh.weight([f'B_{side}_Hand']) > 0.3)


def palm_normal(P, ti, side):
    """Gate convention: cross(index root - wrist, pinky root - wrist), R positive, L negative."""
    n = P.b.names
    wr = P.W[ti, n[f'B_{side}_Hand'], :3, 3]
    a = P.W[ti, n[f'B_{side}_Finger1'], :3, 3] - wr
    b = P.W[ti, n[f'B_{side}_Finger4'], :3, 3] - wr
    v = np.cross(a, b) * (1 if side == 'R' else -1)
    return v / np.linalg.norm(v)


def station_delta(P, ti, side, M, grip, solid, pids, slide, contact=0.0004):
    """World translation for the hand: the palm onto the grip (touching, not inside); slide hands to the station."""
    Minv = np.linalg.inv(M)
    d = np.zeros(3)
    if slide:
        wr = P.W[ti, P.b.names[f'B_{side}_Hand'], :3, 3]
        fr = np.mean([P.W[ti, P.b.names[f'B_{side}_Finger{f}'], :3, 3] for f in (1, 2, 3, 4)], axis=0)
        pc = 0.5 * (wr + fr)
        loc = Minv[:3, :3] @ pc + Minv[:3, 3]
        along = (grip.station - loc) @ grip.axis
        d += M[:3, :3] @ (grip.axis * along)
    pv = P.b.skin(P.W[ti], ids=pids)
    for _ in range(12):
        loc = (Minv[:3, :3] @ (pv + d).T).T + Minv[:3, 3]
        sd = solid.sd(loc)
        lo = sd.min()
        if abs(lo - (-contact)) < 0.0003:
            break
        k = int(np.argmin(sd))
        _, j = solid.tree.query(loc[k])
        nw = M[:3, :3] @ solid.n[j]
        d += nw * (-contact - lo)
    return d


def smooth(x, sigma):
    if sigma <= 0 or len(x) < 3:
        return x
    r = int(3 * sigma)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2); k /= k.sum()
    pad = np.pad(x, [(r, r)] + [(0, 0)] * (x.ndim - 1), mode='edge')
    return np.stack([np.convolve(pad[:, j], k, mode='valid') for j in range(x.shape[1])], 1) if x.ndim > 1 \
        else np.convolve(pad, k, mode='valid')


def held_mask(times, intervals):
    if intervals is None:
        return np.ones(len(times), bool)
    m = np.zeros(len(times), bool)
    for a, b in intervals:
        m |= (times >= a - 1e-9) & (times <= b + 1e-9)
    return m


def fade_weights(times, held, fade=0.15):
    """1 while held, easing to 0 over `fade` s after (and before) a hold."""
    w = held.astype(float)
    if held.all() or not held.any():
        return w
    ht = times[held]
    for k, t in enumerate(times):
        if not held[k]:
            d = np.min(np.abs(ht - t))
            w[k] = max(0.0, 1 - d / fade)
            w[k] = w[k] * w[k] * (3 - 2 * w[k])
    return w


def hand_frame(P, ti, side, body):
    """Hand-local canonical axes (in the hand node's world frame columns): wrist, knuckle mid, finger dir, knuckle
    line, palm side (where the fingertips go when the middle joints curl)."""
    n = body.names
    Hw = P.W[ti, n[f'B_{side}_Hand']]
    R = Hw[:3, :3] / np.linalg.norm(Hw[:3, :3], axis=0)
    inv = lambda x: R.T @ (x - Hw[:3, 3])
    k = [inv(P.W[ti, n[f'B_{side}_Finger{f}'], :3, 3]) for f in (1, 2, 3, 4)]
    kmid = np.mean(k, axis=0)
    fdir = kmid / np.linalg.norm(kmid)
    kl = k[3] - k[0]; kl -= (kl @ fdir) * fdir; kl /= np.linalg.norm(kl)
    nrm = np.cross(kl, fdir); nrm /= np.linalg.norm(nrm)
    # curl side: tips of fingers 1-4 relative to their roots in the rest-like pose
    tips = [inv(P.W[ti, n[chain(side, f)[2]], :3, 3]) for f in (1, 2, 3, 4)]
    if np.mean([(t - kk) @ nrm for t, kk in zip(tips, k)]) < 0:
        nrm = -nrm
    return {'kmid': kmid, 'fdir': fdir, 'kl': kl, 'n': nrm}


def desired_hand(Hcur, M, grip, hf, c_local, station_mode):
    """World matrix of the hand with its knuckle line along the grip axis (minimal turn from Hcur) and the handle
    centre c_local on the grip station (or on the axis point nearest the hand's current handle centre)."""
    R = Hcur[:3, :3] / np.linalg.norm(Hcur[:3, :3], axis=0)
    g = M[:3, :3] @ grip.axis; g /= np.linalg.norm(g)
    k = R @ hf['kl']
    if k @ g < 0:
        g = -g
    R2 = rot_between(k, g) @ R
    if station_mode == 'touch':
        cw = Hcur[:3, 3] + R @ c_local
        Minv = np.linalg.inv(M)
        cl = Minv[:3, :3] @ cw + Minv[:3, 3]
        along = (cl - grip.station) @ grip.axis
        if getattr(grip, 'slide_range', None):
            along = float(np.clip(along, *grip.slide_range))
        p = M[:3, :3] @ (grip.station + grip.axis * along) + M[:3, 3]
    else:
        p = M[:3, :3] @ grip.station + M[:3, 3]
    H = np.eye(4); H[:3, :3] = R2; H[:3, 3] = p - R2 @ c_local
    return H


def place(P, ti, side, Hdes, w=1.0):
    hn = P.b.names[f'B_{side}_Hand']
    Hc = P.W[ti, hn]
    Rc = Hc[:3, :3] / np.linalg.norm(Hc[:3, :3], axis=0)
    ik_move(P, ti, side, (Hdes[:3, 3] - Hc[:3, 3]) * w)
    q0 = mat_to_quat(Rc); q1 = mat_to_quat(Hdes[:3, :3])
    if q0 @ q1 < 0:
        q1 = -q1
    q = (1 - w) * q0 + w * q1
    P.set_world_rot(ti, hn, rg.rotation(q / np.linalg.norm(q)))


def solve_hand(body, fingers, R, side, M, grip, solid, mode, fist_fingers, report):
    """At the reference pose R (frame 0): canonical hand placement + one fist. Returns c_local, finger rotations."""
    hn = body.names[f'B_{side}_Hand']
    hf = hand_frame(R, 0, side, body)
    if mode == 'keep':
        # authored hand placement kept; each finger re-solved within +-25 deg of its authored curl
        Rt = Pose(body, R.clip, [R.times[0]])
        Minv = np.linalg.inv(M)
        sol = {}
        for f in fist_fingers:
            fing = fingers[(side, f)]
            ang, axes_used, info = solve_finger(Rt, 0, fing, Minv, grip, solid, thumb=f == 0, start=[0, 0, 0],
                                                span=25)
            apply_finger(Rt, 0, fing, ang, axes_used)
            info['deg'] = [float(x) for x in np.degrees(ang)]
            sol[f] = info
        rot = {i: Rt.loc['r'][0, i].copy() for f in range(5) for i in fingers[(side, f)].idx}
        report.update({'mode': 'keep', 'fingers': sol})
        return None, hf, rot, Rt, Rt.W[0, hn].copy()
    h = 0.03
    pids = palm_ids(body, side)
    Minv = np.linalg.inv(M)
    H0 = R.W[0, hn].copy()
    def palm_lo(h):
        c_local = hf['kmid'] - hf['fdir'] * 0.015 + hf['n'] * h
        Hd = desired_hand(H0, M, grip, hf, c_local, 'touch' if mode == 'touch' else 'station')
        Rt = Pose(body, R.clip, [R.times[0]])
        place(Rt, 0, side, Hd)
        pv = body.skin(Rt.W[0], ids=pids)
        return solid.sd((Minv[:3, :3] @ pv.T).T + Minv[:3, 3]).min(), c_local, Hd, Rt
    # smallest palm depth whose palm skin stays out of the prop (<= 0.6 mm inside)
    for h in np.arange(0.02, 0.10, 0.002):
        lo, c_local, Hd, Rt = palm_lo(h)
        if lo >= -0.0006:
            break
    turn = np.degrees(np.arccos(np.clip((np.trace((H0[:3, :3] / np.linalg.norm(H0[:3, :3], axis=0)).T @ Hd[:3, :3]) - 1) / 2, -1, 1)))
    # fist: fingers from their bind rotations; every finger curls about the handle axis (local axis per bone),
    # the thumb swings across first
    for f in range(5):
        for i in fingers[(side, f)].idx:
            Rt.loc['r'][0, i] = body.glb.nodes[i].get('rotation', [0, 0, 0, 1])
    Rt.refresh(0)
    g = M[:3, :3] @ grip.axis
    sol = {}
    for f in fist_fingers:
        fing = fingers[(side, f)]
        axes = []
        for i in fing.idx:
            Rb = Rt.W[0, i, :3, :3] / np.linalg.norm(Rt.W[0, i, :3, :3], axis=0)
            axes.append(Rb.T @ g / np.linalg.norm(g))
        ang, axes_used, info = solve_finger(Rt, 0, fing, Minv, grip, solid, thumb=f == 0,
                                            axes_override=axes, nrm_world=Rt.W[0, hn, :3, :3] @ hf['n'])
        apply_finger(Rt, 0, fing, ang, axes_used)
        info['deg'] = [float(x) for x in np.degrees(ang)]
        sol[f] = info
    rot = {i: Rt.loc['r'][0, i].copy() for f in range(5) for i in fingers[(side, f)].idx}
    report.update({'palm_depth_h_mm': h * 1000, 'wrist_turn_deg': float(turn), 'fingers': sol})
    return c_local, hf, rot, Rt, Hd


def prop_clear(P, body, prop, worlds, cfg):
    """Moves a prop's world path (in place) out of the body skin in a window: per frame the deepest prop vertex is
    pushed along the nearest skin face's normal; offsets are spread, smoothed and re-measured (gate rule, gatesdf)."""
    from gatesdf import ExactSigned
    m = body.mesh
    mask = np.ones(len(m.vertices), bool)
    for s in cfg.get('exclude', ''):
        mask &= ~(m.weight([f'B_{s}_Hand*', f'B_{s}_Finger*']) > .3)
    faces = m.faces[mask[m.faces].all(1)]
    t0, t1 = cfg['window']
    frames = [k for k, t in enumerate(P.times) if t0 - 1e-9 <= t <= t1 + 1e-9]
    off = np.zeros((len(P.times), 3))
    log = []
    for rnd in range(cfg.get('rounds', 3)):
        add = np.zeros_like(off)
        worst = 0.0
        for k in frames:
            pts = body.skin(P.W[k])
            ex = ExactSigned(pts, faces, m.faces)
            q = rg.transform(worlds[k] @ CI, prop.rest) + off[k]
            sd = ex.signed(q); i = int(np.argmin(sd))
            if sd[i] < -cfg.get('target_mm', 1.0) / 1000:
                worst = max(worst, -sd[i])
                _, fi = ex.closest(q[i][None])
                add[k] = ex.n[fi[0]] * (-sd[i] + 0.0015)
        log.append(round(worst * 1000, 2))
        if not add.any():
            break
        for j in range(3):
            a = add[:, j]
            spread = np.array([a[max(0, k - 2):k + 3][np.argmax(np.abs(a[max(0, k - 2):k + 3]))] for k in range(len(a))])
            add[:, j] = np.convolve(np.pad(spread, 3, mode='edge'), np.array([1, 2, 3, 4, 3, 2, 1]) / 16, mode='valid')
        inwin = np.array([t0 - 1e-9 <= t <= t1 + 1e-9 for t in P.times], float)
        off += add * 1.3 * inwin[:, None]           # never outside the window (a held prop stays in the fist)
    for k in range(len(P.times)):
        worlds[k][:3, 3] += off[k]
    return {'worst_mm_per_round': log, 'max_offset_mm': round(float(np.linalg.norm(off, axis=1).max() * 1000), 1)}


def solve(spec_path):
    spec = json.loads(Path(spec_path).read_text())
    root = Path(spec_path).resolve().parent
    body = Body(root / spec['body'])
    out = {}
    report = {}
    props = {}
    for p in spec['props']:
        props[p['name']] = (p, Prop(root / p['file']))
    fingers = {(s, f): Finger(body, s, f) for s in 'LR' for f in range(5)}
    hands = {}
    for name, (p, prop) in props.items():
        node = body.names[p['node']]
        for hand in p['hands']:
            side = hand['side']
            if hand.get('mode') in ('polished', 'support'):   # grip_polish.py result: hand-in-prop + fingers
                # polish_clips: {clip: polish json} = another solved fist for those clips (a support hand whose
                # library pose reaches the haft from another side there)
                for key, path in [((name, side), hand['polish'])] + \
                        [((name, side, c), pth) for c, pth in hand.get('polish_clips', {}).items()]:
                    pol = json.loads((root / path).read_text())[f'{name} {side}']
                    hands[key] = {'X': np.array(pol['X']), 'move': hand.get('move', 'prop'),
                                  'rot': {body.names[k]: np.array(q) for k, q in pol['fingers'].items()}}
                    if hand.get('mode') == 'support':
                        from support_arm2 import SupportArmBody
                        from support_arm3 import SupportArmRegrip
                        sup = dict(hand['support'], **hand.get('support_by_clip', {}).get(key[-1], {}))
                        cls = SupportArmRegrip if sup.get('regrip') else SupportArmBody   # forge3: regrip
                        hands[key]['sa'] = cls(body, side, pol['X'], sup['axis'], sup['point'], sup,
                                               hands[key]['rot'])
                continue
            grip = Grip(prop, hand['surface'], hand.get('grip_point'))
            if hand.get('axis'):
                grip.axis = np.array(hand['axis'], float) / np.linalg.norm(hand['axis'])
            grip.slide_range = hand.get('slide_range')
            solid = grip.solid_near(grip.station, 0.35)
            rc, rt = hand.get('ref', [spec['clips'][0], 0.0])
            R = Pose(body, rc, [rt]); R.clip = rc
            M = R.W[0, node] @ CI
            rep = report.setdefault('_hands', {}).setdefault(f'{name} {side}', {})
            c_local, hf, rot, Rt, Hd = solve_hand(body, fingers, R, side, M, grip, solid, hand.get('mode', 'rigid'),
                                                  hand.get('fingers', [1, 2, 3, 4, 0]), rep)
            hands[(name, side)] = {'grip': grip, 'c': c_local, 'hf': hf, 'rot': rot,
                                   'in_prop': np.linalg.inv(M) @ Rt.W[0, body.names[f'B_{side}_Hand']]}
            print('HAND', name, side, json.dumps(rep, default=float)[:900], flush=True)
    for clip in spec['clips']:
        a = body.anims[clip]
        times = max((body.glb.accessor(s['input']).ravel() for s in a['samplers']), key=len)
        hz = spec.get('min_hz', {}).get(clip, spec.get('min_hz', {}).get('*'))
        if hz:                                       # sparse library keys: solve on a denser grid so the hand stays
            dense = np.arange(times[0], times[-1] + 1e-6, 1.0 / hz)   # on the moving prop between the keys
            go = spec.get('grid_only')               # forge: the grid alone (no 60 fps library keys 4 ms from a grid
            if go is True or (isinstance(go, list) and clip in go):   # key); forge2: true or a list of clips
                times = np.unique(np.round(np.concatenate([dense, [times[-1]]]), 6)).astype(times.dtype)
            else:
                times = np.unique(np.round(np.concatenate([times, dense, [times[-1]]]), 6)).astype(times.dtype)
        P = Pose(body, clip, times); P.clip = clip
        T = len(times)
        rep = report.setdefault(clip, {})
        lift = spec.get('lift', {}).get(clip)
        if lift:
            from scipy.ndimage import maximum_filter1d
            pel = body.names['B_Pelvis']
            fid = np.flatnonzero(body.mesh.weight(['B_L_Foot*', 'B_R_Foot*', 'B_L_Toe*', 'B_R_Toe*']) > 0.3)
            fine = np.linspace(times[0], times[-1], 4 * T)
            Wf = body.pose(clip, fine)
            lowf = np.array([body.skin(Wf[k], ids=fid)[:, 2].min() for k in range(len(fine))])
            from scipy.ndimage import minimum_filter1d
            lowf = minimum_filter1d(lowf, 9)
            low = np.interp(times, fine, lowf)
            need = np.maximum(0, lift.get('floor', 0.0) + lift.get('margin', 0.0005) - low)
            need = np.where(held_mask(times, lift.get('intervals')), need, 0)
            sig = lift.get('sigma', 4)
            need = smooth(maximum_filter1d(need, size=int(4 * sig) + 1), sig)
            for ti in range(T):
                if need[ti] > 1e-6:
                    M = P.W[ti, pel].copy(); M[2, 3] += need[ti]
                    P.set_world(ti, pel, M)
            rep['lift_mm_max'] = float(need.max() * 1000)
        for bump in spec.get('neck', {}).get(clip, []):
            t0, t1, deg = bump[:3]
            nk = body.names['B_Neck']
            for ti in range(T):
                t = times[ti]
                if t0 < t < t1:
                    u = np.sin(np.pi * (t - t0) / (t1 - t0)) ** 2
                    ax = P.rotw(ti, body.names['B_Spine2'])[:, 0]
                    P.set_world_rot(ti, nk, axis_angle(ax, deg * DEG * u) @ P.rotw(ti, nk))
        for bump in spec.get('clavicle', {}).get(clip, []):
            t0, t1, axi, deg = bump[:4]
            for ti in range(T):
                t = times[ti]
                if t0 < t < t1:
                    u = np.sin(np.pi * (t - t0) / (t1 - t0)) ** 2
                    for side, mir in (('L', 1), ('R', -1)):
                        c = body.names[f'B_{side}_Clavicle']; ax = P.rotw(ti, body.names['B_Spine2'])[:, axi]
                        P.set_world_rot(ti, c, axis_angle(ax, mir * deg * DEG * u) @ P.rotw(ti, c))
        for (bone, f, t0, t1, *rp) in spec.get('damp', {}).get(clip, []):
            # court7: the bone's local rotation eased toward the clip's first frame by f (sin^2 over [t0, t1]; with a
            # 5th item, a plateau with sin^2 ramps of that length, s)
            bi = body.names[bone]
            q0 = body.local(clip, np.array([times[0]]))['r'][0, bi]
            for ti in range(T):
                t = times[ti]
                if t0 < t < t1:
                    u = f * (np.sin(np.pi / 2 * max(0.0, min(1.0, (t - t0) / rp[0], (t1 - t) / rp[0]))) ** 2 if rp else
                             np.sin(np.pi * (t - t0) / (t1 - t0)) ** 2)
                    q1 = P.loc['r'][ti, bi]
                    q1 = -q1 if q0 @ q1 < 0 else q1
                    q = (1 - u) * q1 + u * q0
                    P.loc['r'][ti, bi] = q / np.linalg.norm(q)
                    P.touched.add((bi, 'rotation'))
                    P.refresh(ti)
        for (src, ts_, bones, t0, t1, rp) in spec.get('pose_from', {}).get(clip, []):
            # court8: local rotations of <bones> eased toward another clip's pose at time ts_ (plateau over [t0, t1]
            # with sin^2 ramps of rp s): a rebuilt free limb (Mraal's Cleave L arm) from a clip where it is clear
            q_src = body.local(src, np.array([ts_]))['r'][0]
            for bone in bones:
                bi = body.names[bone]; q0 = q_src[bi]
                for ti in range(T):
                    t = times[ti]
                    if t0 < t < t1:
                        u = np.sin(np.pi / 2 * max(0.0, min(1.0, (t - t0) / rp, (t1 - t) / rp))) ** 2
                        q1 = P.loc['r'][ti, bi]
                        q1 = -q1 if q0 @ q1 < 0 else q1
                        q = (1 - u) * q1 + u * q0
                        P.loc['r'][ti, bi] = q / np.linalg.norm(q)
                        P.touched.add((bi, 'rotation'))
            for ti in range(T):
                P.refresh(ti)
        for (bone, t0, t1, axi, deg, *ramp) in spec.get('bone_bump', {}).get(clip, []):
            bi = body.names[bone]                       # eased extra rotation about a chest (B_Spine2) axis
            for ti in range(T):                         # court7: optional 6th item = plateau ramp (s), as local_bump
                t = times[ti]
                if t0 < t < t1:
                    u = np.sin(np.pi * (t - t0) / (t1 - t0)) ** 2 if not ramp else \
                        np.sin(np.pi / 2 * max(0.0, min(1.0, (t - t0) / ramp[0], (t1 - t) / ramp[0]))) ** 2
                    ax = P.rotw(ti, body.names['B_Spine2'])[:, axi]
                    P.set_world_rot(ti, bi, axis_angle(ax, deg * DEG * u) @ P.rotw(ti, bi))
        for (bone, t0, t1, ax, deg, *ramp) in spec.get('local_bump', {}).get(clip, []):
            bi = body.names[bone]                       # eased rotation about the bone's own local axis (wings)
            for ti in range(T):                         # optional 6th item: plateau with sin^2 ramps of that length (s)
                t = times[ti]
                if t0 < t < t1:
                    u = np.sin(np.pi * (t - t0) / (t1 - t0)) ** 2 if not ramp else \
                        np.sin(np.pi / 2 * max(0.0, min(1.0, (t - t0) / ramp[0], (t1 - t) / ramp[0]))) ** 2
                    P.loc['r'][ti, bi] = mat_to_quat(rg.rotation(P.loc['r'][ti, bi]) @ axis_angle(ax, deg * DEG * u))
                    P.touched.add((bi, 'rotation'))
                    P.refresh(ti)
        if spec.get('head_fix', {}).get(clip):
            from head_fix import HeadGate, head_fix

            class GateHead(HeadGate):                   # obstacles exactly as the shared gate: every solid vertex
                def __init__(self, body):               # with B_Head + B_Neck weight < 0.2 (wings and plates too)
                    super().__init__(body)
                    m = body.mesh
                    obst = m.weight(['B_Head', 'B_Neck']) < .2
                    hz = body.glb.rest[body.names['B_Head'], :3, 3]   # speed: only skin within 0.4 m of the head
                    obst &= np.linalg.norm(m.rest - hz, axis=1) < 0.4  # at rest (whole components still closed
                    self.faces = m.faces[obst[m.faces].all(1)]        # enough there: the gate verifies)
            HeadGate = GateHead
            log = []
            head_fix(P, HeadGate(body), spec['head_fix'][clip], log)
            rep['head_fix'] = log
        for (side, t0, t1, deg) in spec.get('swivel', {}).get(clip, []):
            for ti in range(T):
                t = times[ti]
                if t0 < t < t1:
                    u = np.sin(np.pi * (t - t0) / (t1 - t0)) ** 2
                    swivel(P, ti, side, deg * DEG * u)
        for fa in spec.get('free_arm', {}).get(clip, []):
            fa = {'side': fa} if isinstance(fa, str) else fa
            side = fa['side']
            # a free (non-holding) arm rebuilt by construction on its own authored wrist and hand: true elbow hinge,
            # forearm twist at 0.6 of the hand roll, elbow swivel chosen over the whole clip (SupportArm with the
            # authored hand as its target): removes library forearm rolls and elbow-plane breaks, keeps the gesture
            from support_arm import SupportArm
            cfg = dict({'s_lo': 0, 's_hi': 0, 's_step': 1, 'rho': 0, 'rho_step': 10, 'phi': 90, 'phi_step': 5,
                        'w_s': 0, 't_s': 0}, **spec.get('free_arm_cfg', {}), **fa.get('cfg', {}))
            if cfg.get('body_w'):                      # forge: the free arm's swivel also avoids the body
                from support_arm2 import SupportArmBody
                sa = SupportArmBody(body, side, np.eye(4), [0, 0, 1], [0, 0, 0], cfg)
            else:
                sa = SupportArm(body, side, np.eye(4), [0, 0, 1], [0, 0, 0], cfg)
            hn = body.names[f'B_{side}_Hand']
            frames = list(range(T))
            Ms = [P.W[ti, hn].copy() for ti in frames]
            slog = {}
            if fa.get('offset'):                       # forge: the free hand carried by a world offset (m) over a
                o0, o1 = fa.get('offset_window', [times[0], times[-1]]); orp = fa.get('offset_ramp', 0.1)  # window
                for ti in frames:
                    t = times[ti]
                    if o0 - 1e-9 <= t <= o1 + 1e-9:
                        u = np.sin(np.pi / 2 * max(0.0, min(1.0, (t - o0) / orp, (o1 - t) / orp))) ** 2
                        Ms[ti][:3, 3] += np.asarray(fa['offset'], float) * u
            solved = False
            if fa.get('clear_prop'):
                # a free hand passing through a prop: the wrist target moves out by the hand's depth (+ margin) along
                # the prop's radial direction at the deepest point, max-filtered and smoothed over the window.
                # forge2: measured with support_arm2.CandSigned (ExactSigned's centroid search misses the maul's
                # 1.46 m haft strip) and repeated over "prop_rounds" (default 1): re-solve, re-measure, accumulate
                from support_arm2 import CandSigned
                from scipy.ndimage import maximum_filter1d
                pp, prp = props[fa['clear_prop']]
                ex = CandSigned(prp.rest, prp.faces)
                pn = body.names[pp['node']]
                hid = np.flatnonzero(body.weight([f'B_{side}_Hand*', f'B_{side}_Finger*']) > .3)
                w0, w1 = fa.get('window', [times[0], times[-1]])
                Ms0 = [M.copy() for M in Ms]; acc = np.zeros((T, 3)); hist = []
                for rnd in range(fa.get('prop_rounds', 1)):
                    off = np.zeros((T, 3)); worst = 0.0
                    for ti in frames:
                        if not (w0 - 1e-9 <= times[ti] <= w1 + 1e-9):
                            continue
                        Mp = P.W[ti, pn] @ CI
                        loc = rg.transform(np.linalg.inv(Mp), body.skin(P.W[ti], ids=hid))
                        sd = ex.signed(loc); k = int(np.argmin(sd))
                        worst = max(worst, -sd[k])
                        if sd[k] < 0:
                            q = loc.mean(0) if fa.get('radial') == 'centroid' else loc[k]   # forge2: the hand's
                            radial = q - np.array([0, 0, q[2]])     # centroid side (a finger tip past the haft
                            radial = radial / max(np.linalg.norm(radial), 1e-9)   # axis flips its own radial)
                            off[ti] = Mp[:3, :3] @ radial * (-sd[k] + fa.get('margin', 0.003))
                    hist.append(round(worst * 1000, 1))
                    if not off.any():
                        break
                    mag = np.linalg.norm(off, axis=1)
                    sig = fa.get('sigma', 1.5)
                    magf = smooth(maximum_filter1d(mag, size=int(4 * sig) + 1), sig)
                    dirs = np.array([off[ti] / mag[ti] if mag[ti] > 0 else np.zeros(3) for ti in frames])
                    nz = np.flatnonzero(mag > 0)
                    for ti in frames:                     # direction: nearest frame that had one
                        if mag[ti] == 0 and magf[ti] > 0:
                            dirs[ti] = dirs[nz[np.argmin(np.abs(nz - ti))]]
                        acc[ti] += dirs[ti] * magf[ti]
                    Ms = [M0.copy() for M0 in Ms0]
                    for ti in frames:
                        Ms[ti][:3, 3] += acc[ti]
                    if fa.get('prop_rounds', 1) > 1:
                        chosen = sa.solve(P, frames, Ms, [0.0] * T, slog)
                        for st, ti in zip(chosen, frames):
                            sa.apply(P, ti, st, 1.0)
                        solved = True
                slog['clear_mm_max'] = round(float(np.linalg.norm(acc, axis=1).max() * 1000), 1)
                slog['prop_mm_rounds'] = hist
            if not solved:
                chosen = sa.solve(P, frames, Ms, [0.0] * T, slog)
                for st, ti in zip(chosen, frames):
                    sa.apply(P, ti, st, 1.0)
            if fa.get('clear_body'):
                # the gate's arm_body_penetration (hand + forearm samples against the skin of everything but this
                # limb): the wrist target moves out along the nearest skin normal by the depth + margin, max-filtered
                # and smoothed over the window, re-solved, re-measured (rounds accumulate)
                from gatesdf import ExactSigned
                from scipy.ndimage import maximum_filter1d
                m = body.mesh
                limb = m.weight([f'B_{side}_{x}*' for x in ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Finger')]) > .2
                samp = np.flatnonzero((m.weight([f'B_{side}_Hand*', f'B_{side}_Finger*']) > .3)
                                      | (m.weight([f'B_{side}_Forearm*']) > .5))
                bfaces = m.faces[(~limb)[m.faces].all(1)]
                w0, w1 = fa.get('window', [times[0], times[-1]])
                acc = np.zeros((T, 3)); hist = []
                for rnd in range(fa.get('body_rounds', 4)):
                    off = np.zeros((T, 3)); worst = 0.0
                    for ti in frames:
                        if not (w0 - 1e-9 <= times[ti] <= w1 + 1e-9):
                            continue
                        pts = body.skin(P.W[ti])
                        ex = ExactSigned(pts, bfaces, m.faces)
                        sd = ex.signed(pts[samp]); k = int(np.argmin(sd))
                        worst = max(worst, -sd[k])
                        if sd[k] < -0.0012:
                            _, fi = ex.closest(pts[samp[k]][None])
                            off[ti] = ex.n[fi[0]] * (-sd[k] + fa.get('body_margin', 0.004))
                    hist.append(round(worst * 1000, 1))
                    if not off.any():
                        break
                    mag = np.linalg.norm(off, axis=1)
                    sig = fa.get('sigma', 1.5)
                    magf = smooth(maximum_filter1d(mag, size=int(4 * sig) + 1), sig)
                    nz = np.flatnonzero(mag > 0)
                    for ti in frames:
                        j = ti if mag[ti] > 0 else nz[np.argmin(np.abs(nz - ti))]
                        acc[ti] += off[j] / mag[j] * magf[ti]
                    Ms2 = [M.copy() for M in Ms]
                    for k2, ti in enumerate(frames):
                        Ms2[k2][:3, 3] += acc[ti]
                    chosen = sa.solve(P, frames, Ms2, [0.0] * T, slog)
                    for st, ti in zip(chosen, frames):
                        sa.apply(P, ti, st, 1.0)
                slog['body_mm_rounds'] = hist
                slog['body_push_mm_max'] = round(float(np.linalg.norm(acc, axis=1).max() * 1000), 1)
            rep[f'free_arm {side}'] = slog
        for (side, t0, t1, deg) in spec.get('swivel_after', {}).get(clip, []):   # after the free-arm rebuild
            for ti in range(T):
                t = times[ti]
                if t0 < t < t1:
                    u = np.sin(np.pi * (t - t0) / (t1 - t0)) ** 2
                    swivel(P, ti, side, deg * DEG * u)
        for (bone, t0, t1, ax, deg, *ramp) in spec.get('local_bump_after', {}).get(clip, []):
            # court9: local_bump after the free-arm rebuild (the rebuild re-derives the elbow from the authored hand,
            # so an arm bump scanned on a solved build is only reproduced on top of the rebuilt arm)
            bi = body.names[bone]
            for ti in range(T):
                t = times[ti]
                if t0 < t < t1:
                    u = np.sin(np.pi * (t - t0) / (t1 - t0)) ** 2 if not ramp else \
                        np.sin(np.pi / 2 * max(0.0, min(1.0, (t - t0) / ramp[0], (t1 - t) / ramp[0]))) ** 2
                    P.loc['r'][ti, bi] = mat_to_quat(rg.rotation(P.loc['r'][ti, bi]) @ axis_angle(ax, deg * DEG * u))
                    P.touched.add((bi, 'rotation'))
                    P.refresh(ti)
        for rc in spec.get('reach', {}).get(clip, []):
            # a support station the extended library arm cannot reach (the solved fist sits outside the library hand,
            # which was inside the prop): the clavicle swings the shoulder toward the station by the deficit plus a
            # margin (elbow left bent), smoothed over the clip, capped (playbook: clavicle reach <= ~8-12 deg)
            from scipy.ndimage import maximum_filter1d
            hs0 = hands.get((rc['prop'], rc['side'], clip), hands[(rc['prop'], rc['side'])])
            pn = body.names[props[rc['prop']][0]['node']]
            U = body.names[f"B_{rc['side']}_UpperArm"]; Cl = body.names[f"B_{rc['side']}_Clavicle"]
            Rr = body.glb.rest
            Lr = sum(np.linalg.norm(Rr[body.names[f"B_{rc['side']}_{b2}"]][:3, 3] - Rr[body.names[f"B_{rc['side']}_{b1}"]][:3, 3])
                     for b1, b2 in (('UpperArm', 'Forearm'), ('Forearm', 'Hand')))
            T0 = np.eye(4); T0[:3, 3] = np.asarray(rc.get('axis', [0, 0, 1]), float) * rc.get('s', 0.0)
            ang = np.zeros(T); axs = np.zeros((T, 3))
            for ti in range(T):
                w = (P.W[ti, pn] @ CI @ T0 @ hs0['X'])[:3, 3]
                S = P.W[ti, U, :3, 3]; C0 = P.W[ti, Cl, :3, 3]
                e = np.linalg.norm(w - S) - (Lr - rc.get('margin', 0.025))
                arm_c = S - C0; to_w = w - C0
                ax = np.cross(arm_c, to_w)
                if np.linalg.norm(ax) > 1e-9:
                    axs[ti] = ax / np.linalg.norm(ax)
                    ang[ti] = max(e, 0.0) / np.linalg.norm(arm_c)
            sig = rc.get('sigma', 2)
            ang = np.minimum(smooth(maximum_filter1d(ang, size=int(4 * sig) + 1), sig), rc.get('max_deg', 12) * DEG)
            for ti in range(T):
                if ang[ti] > 1e-5:
                    P.set_world_rot(ti, Cl, axis_angle(axs[ti], ang[ti]) @ P.rotw(ti, Cl))
            rep[f"reach_{rc['side']}_deg_max"] = float(np.degrees(ang.max()))
        prop_world = {name: P.W[:, body.names[p['node']]].copy() for name, (p, _) in props.items()}
        for po in spec.get('prop_offset', {}).get(clip, []):
            # forge: a held prop's whole world path moved by a constant world offset (m) over the clip (eased in/out
            # over `ramp` s at an optional [t0, t1] window): the maul carried a little further from the apron plates
            w0, w1 = po.get('window', [times[0], times[-1]]); rp = po.get('ramp', 0.0)
            for ti in range(T):
                t = times[ti]
                if w0 - 1e-9 <= t <= w1 + 1e-9:
                    u = 1.0 if rp <= 0 else np.sin(np.pi / 2 * max(0.0, min(1.0, (t - w0) / rp, (w1 - t) / rp))) ** 2
                    prop_world[po['prop']][ti, :3, 3] += np.asarray(po['world'], float) * u
        for name, (p, prop) in props.items():
            for hand in p['hands']:
                side = hand['side']
                if hand.get('only_clips') is not None and clip not in hand['only_clips']:
                    continue                                    # forge2: an entry (the second R pass) limited to clips
                held = held_mask(times, hand.get('intervals', {}).get(clip))
                if not held.any():
                    continue
                wfade = fade_weights(times, held, hand.get('fade', 0.15))
                hs = hands.get((name, side, clip), hands[(name, side)])
                mode = hand.get('mode', 'rigid')
                if clip in hand.get('touch_clips', []):
                    mode = 'touch'
                hn = body.names[f'B_{side}_Hand']
                shift = []
                hidx = np.flatnonzero(held)
                if mode == 'support' and hand.get('support_clips') is not None and clip not in hand['support_clips']:
                    mode = 'polished'                           # outside its clips the hand is rigid on the prop
                    hs = dict(hs, move='hand')
                if mode == 'support':
                    sa = hs['sa']
                    frames = [ti for ti in range(T) if wfade[ti] > 0]
                    Ms, s_auth = [], []
                    hfr = hs['X']                                    # hand in prop at the reference station
                    for ti in frames:
                        k = ti if held[ti] else int(hidx[np.argmin(np.abs(hidx - ti))])
                        M = prop_world[name][k] @ CI
                        Ms.append(M)
                        loc = np.linalg.inv(M) @ P.W[ti, hn][:, 3]
                        s_auth.append(float(np.clip((loc[:3] - hfr[:3, 3]) @ sa.a, sa.s_vals[0], sa.s_vals[-1])))
                    slog = {}
                    sup = dict(hand['support'], **hand.get('support_by_clip', {}).get(clip, {}))
                    if sup.get('s_add'):
                        # forge2: [[t, ds (m)], ...] added to the authored slide (linear between keys, 0 outside):
                        # the hand moved along the haft over a window, e.g. away from the head in a windup
                        tk, dk = np.asarray(sup['s_add'], float).T
                        s_auth = [float(np.clip(s0 + np.interp(times[ti], tk, dk, 0.0, 0.0), sa.s_vals[0],
                                                sa.s_vals[-1])) for s0, ti in zip(s_auth, frames)]
                    if sup.get('pin'):
                        s_auth = [float(np.median(s_auth))] * len(s_auth) if sup['pin'] == 'median' else \
                            [float(sup['pin'])] * len(s_auth)
                    avoid = None
                    if sup.get('avoid'):                        # keep this fist clear of the other hand on the haft
                        oh = body.names[f"B_{sup['avoid']['side']}_Hand"]
                        avoid = []
                        for M, ti in zip(Ms, frames):
                            loc = np.linalg.inv(M) @ P.W[ti, oh][:, 3]
                            avoid.append((float(loc[:3] @ sa.a), sup['avoid']['min_gap']))
                    chosen = sa.solve(P, frames, Ms, s_auth, slog, avoid)
                    open_w = getattr(sa, 'open_w', {})          # forge3: regrip frames, fingers open toward rest
                    for st, ti in zip(chosen, frames):
                        sa.apply(P, ti, st, wfade[ti])
                        for i, q in hs['rot'].items():
                            q0 = P.loc['r'][ti, i]
                            qq = q if q @ q0 >= 0 else -q
                            v = (1 - wfade[ti]) * q0 + wfade[ti] * qq
                            if ti in getattr(sa, 'curl', {}):          # forge3: searched curl on regrip frames
                                v = sa.curl_q(i, sa.curl[ti])
                            elif open_w.get(ti, 0) > 0:
                                Lr = np.linalg.inv(body.glb.rest[body.parents[i]]) @ body.glb.rest[i]
                                qr = mat_to_quat(Lr[:3, :3] / np.linalg.norm(Lr[:3, :3], axis=0))
                                v = v / np.linalg.norm(v); qr = qr if qr @ v >= 0 else -qr
                                v = (1 - open_w[ti]) * v + open_w[ti] * qr
                            P.loc['r'][ti, i] = v / np.linalg.norm(v)
                            P.touched.add((i, 'rotation'))
                        P.refresh(ti)
                    rep[f'{name} {side} support'] = slog
                    continue
                if mode == 'polished':
                    for ti in range(T):
                        if wfade[ti] <= 0:
                            continue
                        if hs['move'] == 'prop':
                            if held[ti]:
                                prop_world[name][ti] = P.W[ti, hn] @ np.linalg.inv(hs['X']) @ rg.C
                        else:
                            k = ti if held[ti] else int(hidx[np.argmin(np.abs(hidx - ti))])
                            place(P, ti, side, prop_world[name][k] @ CI @ hs['X'], wfade[ti])
                        for i, q in hs['rot'].items():
                            q0 = P.loc['r'][ti, i]
                            qq = q if q @ q0 >= 0 else -q
                            v = (1 - wfade[ti]) * q0 + wfade[ti] * qq
                            P.loc['r'][ti, i] = v / np.linalg.norm(v)
                            P.touched.add((i, 'rotation'))
                        P.refresh(ti)
                    continue
                corr = {}
                for ti in hidx:
                    M = prop_world[name][ti] @ CI
                    if mode in ('rigid', 'keep'):
                        Hd = M @ hs['in_prop']
                    else:
                        Hd = desired_hand(P.W[ti, hn], M, hs['grip'], hs['hf'], hs['c'],
                                          'touch' if mode == 'touch' else 'station')
                    corr[ti] = np.linalg.inv(P.W[ti, hn]) @ Hd        # correction in the hand's own frame
                for ti in range(T):
                    if wfade[ti] <= 0:
                        continue
                    k = ti if held[ti] else int(hidx[np.argmin(np.abs(hidx - ti))])
                    Hd = P.W[ti, hn] @ corr[k]
                    shift.append(np.linalg.norm(Hd[:3, 3] - P.W[ti, hn, :3, 3]))
                    place(P, ti, side, Hd, wfade[ti])
                    for i, q in hs['rot'].items():
                        q0 = P.loc['r'][ti, i]
                        qq = q if q @ q0 >= 0 else -q
                        v = (1 - wfade[ti]) * q0 + wfade[ti] * qq
                        P.loc['r'][ti, i] = v / np.linalg.norm(v)
                        P.touched.add((i, 'rotation'))
                    P.refresh(ti)
                rep[f'{name} {side} hand_shift_mm_max'] = float(max(shift) * 1000) if shift else 0
        for pc in spec.get('prop_clear', {}).get(clip, []):
            rep.setdefault('prop_clear', []).append(prop_clear(P, body, props[pc['prop']][1], prop_world[pc['prop']],
                                                               pc))
        for side in spec.get('rebake_twist', {}).get(clip, spec.get('rebake_twist', {}).get('*', [])):
            from armkin import Arm, rebake_twist
            arm = Arm(body, side)
            for ti in range(T):
                rebake_twist(P, ti, arm, spec.get('twist_share', 0.6))
        for name, (p, _) in props.items():
            node = body.names[p['node']]
            for ti in range(T):
                if np.abs(P.W[ti, node] - prop_world[name][ti]).max() > 1e-7:
                    P.set_world(ti, node, prop_world[name][ti])
        for (i, path) in sorted(P.touched):
            arr = P.loc['r'][:, i] if path == 'rotation' else P.loc['t'][:, i]
            if path == 'rotation':
                arr = continuous(arr)
            oc = clip.replace(spec['rename']['from'], spec['rename']['to']) if spec.get('rename') else clip
            out[f'{oc}|{body.glb.nodes[i]["name"]}|{path}|t'] = times.astype(np.float32)
            out[f'{oc}|{body.glb.nodes[i]["name"]}|{path}|v'] = arr.astype(np.float32)
        if spec.get('rename'):
            out[f'__copy__|{oc}|{clip}|-'] = np.zeros(1, np.float32)
        print('SOLVED', clip, json.dumps(rep, default=float)[:400], flush=True)
    for clip, path in spec.get('keep_npz', {}).items():
        # forge2: a clip's channels taken unchanged from an earlier fix (Forge_Attack: the round-1 channels, see README)
        kept = np.load(root / path)
        for k in kept.files:
            if k.split('|')[0] == clip:
                out[k] = kept[k]
        report.setdefault(clip, {})['kept_from'] = path
    np.savez_compressed(root / spec['out'], **out)
    Path(root / spec['out']).with_suffix('.json').write_text(json.dumps(report, indent=1, default=float))
    print('WROTE', root / spec['out'])


def apply(src, dst, npz):
    from glb import Glb
    g = Glb(src)
    data = np.load(npz)
    names = {n.get('name'): i for i, n in enumerate(g.doc['nodes'])}
    anims = {a['name']: a for a in g.doc['animations']}
    groups = {}
    for k in data.files:                       # clip copies first: a new animation sharing the source's samplers
        if k.startswith('__copy__|'):
            _, new, src, _ = k.split('|')
            if new not in anims:
                import copy
                a = copy.deepcopy(anims[src]); a['name'] = new
                g.doc['animations'].append(a); anims[new] = a
    for k in data.files:
        if k.startswith('__copy__|'):
            continue
        clip, node, path, kind = k.split('|')
        groups.setdefault((clip, node, path), {})[kind] = data[k]
    count = 0
    for (clip, node, path), d in groups.items():
        a = anims[clip]
        ni = names[node]
        chans = [c for c in a['channels'] if c['target']['node'] == ni and c['target']['path'] == path]
        times, vals = d['t'], d['v']
        acc_in = add_accessor(g, times.reshape(-1).astype(np.float32), 'SCALAR', minmax=True)
        acc_out = add_accessor(g, vals.astype(np.float32), 'VEC4' if path == 'rotation' else 'VEC3')
        if chans:
            s = a['samplers'][chans[0]['sampler']]
            s['input'] = acc_in; s['output'] = acc_out; s['interpolation'] = 'LINEAR'
        else:
            a['samplers'].append({'input': acc_in, 'output': acc_out, 'interpolation': 'LINEAR'})
            a['channels'].append({'sampler': len(a['samplers']) - 1, 'target': {'node': ni, 'path': path}})
        count += 1
    g.save(dst)
    print('APPLIED', count, 'channels ->', dst)


def add_accessor(g, array, typ, minmax=False):
    array = np.ascontiguousarray(array, dtype=np.float32)
    g.doc['bufferViews'].append({'buffer': 0, 'byteLength': array.nbytes})
    vi = len(g.doc['bufferViews']) - 1
    g.views[vi] = array.tobytes()
    acc = {'bufferView': vi, 'componentType': 5126, 'count': int(array.shape[0]), 'type': typ}
    if minmax:
        flat = array.reshape(len(array), -1)
        acc['min'] = flat.min(0).tolist(); acc['max'] = flat.max(0).tolist()
    g.doc['accessors'].append(acc)
    return len(g.doc['accessors']) - 1


if __name__ == '__main__':
    if sys.argv[1] == 'solve':
        solve(sys.argv[2])
    elif sys.argv[1] == 'apply':
        apply(*sys.argv[2:5])
