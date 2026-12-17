"""Grip audit (2026-12-11, lane L6 helper): the right hand of rob_soldier against its Xbase prop (spear or glaive).

Posing is claude_shared/floor/glb_pose.py's (LINEAR keys, linear-blend skinning). The prop is rigid on Xbase, authored
in Xbase space (as the engine attaches it and as viewer_rob.py bakes it), so its posed vertices are world[Xbase] @ p.
Every metric is computed in the prop's own space (a rigid change of frame: distances and angles are kept).

Hand parts by dominant skin joint: palm = 'Bip01 R Hand'; fingers Index/Middle/Ring/Pinky 1-3; thumb Thumb1-3.
Dorsal normal: an axis of the hand bone's frame, chosen and verified by grip_audit_gate.py (see DORSAL_LOCAL).
"""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

FINGERS = ('Index', 'Middle', 'Ring', 'Pinky')
FPS = 48.0
IMPACT = 0.351                      # actors.yml impact of Attack (B/C) and AttackThrust (A)
# Thresholds (stated up front, the coordinator's suggestion plus a channel limit)
TH = {'axis_palm_side': 0.0,        # axis signed dorsal height vs the hand's mid-plane must be < 0 (palm side)
      'channel_mm': None,           # reported only: axis to a circle fitted to the inner skin round the axis (the
                                    # fingers run on past the shaft, which pulls the fit off; not a pass criterion)
      'finger_wrap': 150.0,         # index-pinky contiguous wrap, degrees, each finger
      'tip_gap_mm': 8.0,            # index-pinky distal segment to shaft surface, each finger
      # thumb (coordinator, 2026-12-11: the gap-only pass is dropped): all of
      'thumb_wrap': 90.0,           # thumb contiguous wrap, degrees
      'thumb_gap_mm': 3.0,          # thumb distal segment to shaft surface
      'thumb_pen_mm': 4.0,          # thumb skin at most this deep inside the shaft
      'thumb_opposite_deg': 90.0,   # thumb contact angle at least this far round the axis from the fingers' mean
      'dorsal_mm': 3.0}             # zero shaft vertices more than this beyond the dorsal skin
CONTACT_MM = 15.0                   # skin within this of the shaft surface counts for wrap
BIN_DEG = 10
FOOTPRINT_MM = 12.0                 # a shaft vertex is under the hand when skin lies within this, sideways


class Rig:
    def __init__(self, body_path, prop_path):
        self.curl = None              # {(finger, segment): degrees} preview of a curl correction (grip_curl.py)
        self._curl_axes = {}
        self.g = Glb(body_path)
        self.m = Model(self.g)
        names = [n.get('name') for n in self.g.json['nodes']]
        self.names = names
        self.jn = [names[j] for j in self.m.joints]
        body = self.m.primitives[0]
        self.body = body
        dom = np.array([self.jn[j] for j in body['joints'][np.arange(len(body['joints'])), body['weights'].argmax(1)]])
        self.dom = dom
        self.parts = {'palm': np.where(dom == 'Bip01 R Hand')[0]}
        for f in FINGERS + ('Thumb',):
            for s in (1, 2, 3):
                self.parts[f'{f}{s}'] = np.where(dom == f'Bip01 R {f}{s}')[0]
            self.parts[f] = np.concatenate([self.parts[f'{f}{s}'] for s in (1, 2, 3)])
        self.parts['forearm'] = np.where(np.isin(dom, ['Bip01 R Forearm', 'Bip01 R Forearm_H']))[0]
        self.skin_ids = np.concatenate([self.parts['palm']] + [self.parts[f] for f in FINGERS + ('Thumb',)])
        self.sub = np.unique(np.concatenate([self.skin_ids, self.parts['forearm']]))
        self.xbase = names.index('Xbase')
        self.hand = names.index('Bip01 R Hand')
        self.joint_node = {n: names.index(n) for n in names if n and n.startswith('Bip01 R')}
        hg = Glb(prop_path)
        prim = hg.json['meshes'][0]['primitives']
        self.prop_pos = np.concatenate([hg.accessor(p['attributes']['POSITION']).astype(float) for p in prim])
        tris, off = [], 0
        for p in prim:
            t = hg.accessor(p['indices']).astype(np.int64).reshape(-1, 3)
            tris.append(t + off)
            off += hg.accessor(p['attributes']['POSITION']).shape[0]
        self.prop_tris = np.concatenate(tris)
        self.prop_orig_count = len(self.prop_pos)
        # the glaive's shaft is one tube from the butt ring to the collar (no vertex for ~1 m): split every prop
        # triangle at its longest edge until no edge is over 6 mm, so its vertices sample the surface densely
        # only the prop within 25 cm (prop z) of where the hand ever is matters (Xbase is keyed in every clip: the
        # hand's span in Xbase space is taken over 12 samples of every clip)
        hz = []
        for clip in self.m.clips:
            for t in np.linspace(0, self.m.clip_times(clip)[-1], 12):
                hz.append(self.pose(clip, t)[2][:, 2])
        hz = np.concatenate(hz)
        Tz = self.prop_pos[self.prop_tris][:, :, 2]
        near_t = (Tz.max(1) > hz.min() - 0.25) & (Tz.min(1) < hz.max() + 0.25)
        self.prop_pos, self.prop_tris = subdivide(self.prop_pos, self.prop_tris[near_t], 0.006)
        tz = self.prop_pos[self.prop_tris][:, :, 2]
        keep_t = (tz.max(1) > hz.min() - 0.25) & (tz.min(1) < hz.max() + 0.25)
        self.prop_pos = self.prop_pos[self.prop_tris[keep_t]].reshape(-1, 3)
        self.prop_tris = np.arange(len(self.prop_pos)).reshape(-1, 3)
        # body triangles of the rendered subset (hand, fingers, thumb, forearm)
        T = body['triangles']
        keep = np.isin(T, self.sub).all(1)
        remap = -np.ones(len(body['positions']), np.int64)
        remap[self.sub] = np.arange(len(self.sub))
        self.sub_tris = remap[T[keep]]

    def times(self, clip):
        dur = self.m.clip_times(clip)[-1]
        n = int(np.floor(dur * FPS + 1e-6))
        t = [k / FPS for k in range(n + 1)]
        if dur - t[-1] > 1e-4:
            t.append(dur)
        return t

    def pose(self, clip, t):
        """World matrices, posed subset vertices (len(sub), 3) in world, then everything in prop space."""
        if getattr(self, 'curl', None):
            import grip_curl
            if clip not in self._curl_axes:
                self._curl_axes[clip] = grip_curl.local_axes(self, clip)
            axes = self._curl_axes[clip]
            w = self.m.world(grip_curl.curled_local(self, clip, t, self.curl, axes))
        else:
            w = self.m.world(self.m.sample(clip, float(t)))
        pal = w[self.m.joints] @ self.m.inverse_binds
        J = self.body['joints'][self.sub]
        Wt = self.body['weights'][self.sub]
        P = self.body['positions'][self.sub]
        H = np.concatenate([P, np.ones((len(P), 1))], 1)
        B = np.einsum('vk,vkij->vij', Wt, pal[J])
        world_pts = np.einsum('vij,vj->vi', B, H)[:, :3]
        X = w[self.xbase]
        Xi = np.linalg.inv(X)
        local = world_pts @ Xi[:3, :3].T + Xi[:3, 3]
        return w, world_pts, local


def subdivide(P, T, max_edge):
    """Longest-edge bisection until every edge is <= max_edge; returns unshared vertices (3 per triangle)."""
    tri = P[T]                                           # (n, 3, 3)
    done = []
    while len(tri):
        e = np.stack([np.linalg.norm(tri[:, 1] - tri[:, 0], axis=1), np.linalg.norm(tri[:, 2] - tri[:, 1], axis=1),
                      np.linalg.norm(tri[:, 0] - tri[:, 2], axis=1)], 1)
        k = e.argmax(1)
        small = e.max(1) <= max_edge
        done.append(tri[small])
        big = tri[~small]
        k = k[~small]
        # rotate so the longest edge is v0-v1
        idx = np.stack([k, (k + 1) % 3, (k + 2) % 3], 1)
        big = np.take_along_axis(big, idx[:, :, None], 1)
        mid = (big[:, 0] + big[:, 1]) / 2
        a = np.stack([big[:, 0], mid, big[:, 2]], 1)
        b = np.stack([mid, big[:, 1], big[:, 2]], 1)
        tri = np.concatenate([a, b])
    tri = np.concatenate(done)
    return tri.reshape(-1, 3), np.arange(len(tri) * 3).reshape(-1, 3)


BRIDGE_DEG = 40                     # a gap up to this between neighbouring contact vertices is still one wrap (low poly)


def circ_span(angles_deg):
    """Largest circular arc covered by the angles where neighbours are at most BRIDGE_DEG apart, degrees (rounded to
    BIN_DEG). The skin is low poly (a finger segment's vertex rings are 8-12 mm apart, 20-30 deg round the shaft)."""
    if len(angles_deg) < 2:
        return 0
    a = np.sort(np.mod(np.asarray(angles_deg, float), 360))
    gaps = np.diff(np.r_[a, a[0] + 360])
    big = np.where(gaps > BRIDGE_DEG)[0]
    if len(big) == 0:
        span = 360 - gaps.max() if gaps.max() > 0 else 0
        return int(round(min(span, 360) / BIN_DEG) * BIN_DEG)
    best = 0.0
    for i, g in enumerate(big):
        start = (g + 1) % len(a)
        end = big[(i + 1) % len(big)]
        s = (a[end] - a[start]) % 360
        best = max(best, s)
    return int(round(best / BIN_DEG) * BIN_DEG)


def kasa(xy):
    A = np.c_[2 * xy, np.ones(len(xy))]
    b = (xy ** 2).sum(1)
    sol = np.linalg.lstsq(A, b, rcond=None)[0]
    c = sol[:2]
    r = np.sqrt(max(sol[2] + c @ c, 0))
    return c, r


def metrics(rig, clip, t, dorsal_local):
    """All grip metrics of one frame (prop space). dorsal_local: unit vector in the hand bone's local frame."""
    w, world_pts, L = rig.pose(clip, t)
    idx = {k: np.searchsorted(rig.sub, v) for k, v in rig.parts.items()}
    Xi = np.linalg.inv(w[rig.xbase])
    nd = Xi[:3, :3] @ (w[rig.hand][:3, :3] @ dorsal_local)
    nd /= np.linalg.norm(nd)
    skin = L[np.searchsorted(rig.sub, rig.skin_ids)]
    palm = L[idx['palm']]
    # shaft axis: prop vertices near the hand (prop axis ~ local z), fitted line
    Q = rig.prop_pos
    # shaft surface samples (subdivided prop) over the hand's span +- 8 cm: per 2 cm slab along prop z keep what lies
    # within 25 mm of the slab's median (drops blade, hook, lugs), fit the line (SVD of a tube = its axis), refine
    z0, z1 = skin[:, 2].min() - 0.08, skin[:, 2].max() + 0.08
    keep = np.zeros(len(Q), bool)
    for z in np.arange(z0, z1, 0.02):
        k = np.where((Q[:, 2] >= z) & (Q[:, 2] < z + 0.02))[0]
        if len(k) < 6:
            continue
        cxy = np.median(Q[k, :2], 0)
        keep[k[np.linalg.norm(Q[k, :2] - cxy, axis=1) < 0.025]] = True
    S = Q[keep]
    for _ in range(2):
        c0 = S.mean(0)
        u = np.linalg.svd(S - c0, full_matrices=False)[2][0]
        if u[2] < 0:
            u = -u
        dq = Q - c0
        rq = np.linalg.norm(dq - np.outer(dq @ u, u), axis=1)
        aq = dq @ u
        S = Q[keep & (rq < 0.03)]
    near = (rq < 0.03) & (aq > ((skin - c0) @ u).min() - 0.01) & (aq < ((skin - c0) @ u).max() + 0.01)
    S = Q[near]

    def radial(P):
        v = P - c0
        a = v @ u
        pr = v - np.outer(a, u)
        return a, pr, np.linalg.norm(pr, axis=1)
    _, prS, rS = radial(S)
    R = float(np.median(rS))
    # frame round the axis: e1 = -dorsal projected (points into the palm), e2 = u x e1
    e1 = -(nd - (nd @ u) * u)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(u, e1)
    out = {'t': round(float(t), 4), 'R_mm': R * 1000}
    hc = palm.mean(0)
    a_hc = (hc - c0) @ u
    axis_pt = c0 + a_hc * u
    out['axis_side_mm'] = float((axis_pt - hc) @ nd) * 1000           # < 0: palm side of the hand mid-plane
    out['palm_skin_mm'] = float(np.percentile((palm - hc) @ nd, 5)) * 1000
    out['dorsal_skin_mm'] = float(np.percentile((palm - hc) @ nd, 95)) * 1000
    # palm channel: inner skin (closest point per angular bin) of fingers + palm-side palm, circle fit
    ring_ids = np.concatenate([idx[f] for f in FINGERS] + [idx['palm'][((palm - hc) @ nd) < 0]])
    aR, prR, rR = radial(L[ring_ids])
    finger_a = radial(L[np.concatenate([idx[f] for f in FINGERS])])[0]
    win = (aR > finger_a.min() - 0.005) & (aR < finger_a.max() + 0.005) & (rR < R + 0.05)
    ang = np.degrees(np.arctan2(prR @ e2, prR @ e1))
    inner = []
    for b in range(0, 360, BIN_DEG):
        k = win & (np.mod(ang, 360) >= b) & (np.mod(ang, 360) < b + BIN_DEG)
        if k.any():
            j = np.where(k)[0][np.argmin(rR[k])]
            inner.append([prR[j] @ e1, prR[j] @ e2])
    if len(inner) >= 4:
        c, rho = kasa(np.array(inner))
        out['channel_mm'] = float(np.linalg.norm(c)) * 1000
        out['channel_r_mm'] = float(rho) * 1000
        out['channel_bins'] = len(inner)
    else:
        out['channel_mm'] = 999.0
        out['channel_r_mm'] = 0.0
        out['channel_bins'] = len(inner)
    contact_angles = []
    pen = 0.0
    for f in FINGERS + ('Thumb',):
        a, pr, r = radial(L[idx[f]])
        k = (r - R) * 1000 <= CONTACT_MM
        angs = np.degrees(np.arctan2(pr[k] @ e2, pr[k] @ e1))
        out[f'{f}_wrap'] = circ_span(angs)
        a3, pr3, r3 = radial(L[idx[f + '3']])
        j = int(np.argmin(r3))
        out[f'{f}_gap_mm'] = float(r3[j] - R) * 1000
        out[f'{f}_tip_ang'] = float(np.degrees(np.arctan2(pr3[j] @ e2, pr3[j] @ e1)))
        out[f'{f}_pen_mm'] = float((R - r).max()) * 1000
        pen = max(pen, out[f'{f}_pen_mm'])
        if f != 'Thumb':
            contact_angles.append(angs)
    ca = np.concatenate(contact_angles) if contact_angles else np.zeros(0)
    if len(ca):
        mean = np.degrees(np.arctan2(np.sin(np.radians(ca)).mean(), np.cos(np.radians(ca)).mean()))
        d = abs((out['Thumb_tip_ang'] - mean + 180) % 360 - 180)
        out['finger_mean_ang'] = float(mean)
        out['thumb_opposite_deg'] = float(d)
    else:
        out['finger_mean_ang'] = 0.0
        out['thumb_opposite_deg'] = 0.0
    out['penetration_mm'] = pen
    # dorsal: shaft vertices (whole prop) within the hand's axial window, under the skin footprint
    aS_all, _, _ = radial(Q)
    # the back of the hand: dorsal half (above the palm's mid-plane) of the palm and the proximal finger segments
    # (knuckles); a shaft point counts when such skin lies within FOOTPRINT_MM sideways and it is higher than that
    # skin by more than TH['dorsal_mm'] (beside the fist, under curled fingertips, is not 'over the back')
    back = np.concatenate([idx['palm']] + [idx[f + '1'] for f in FINGERS])
    back = back[((L[back] - hc) @ nd) > 0]
    skinb = L[back]
    aK, _, _ = radial(skin)
    inwin = (aS_all >= aK.min()) & (aS_all <= aK.max())
    Qw = Q[inwin]
    hQ = (Qw - hc) @ nd
    hK = (skinb - hc) @ nd
    skin = skinb
    latQ = (Qw - hc) - np.outer(hQ, nd)
    latK = (skin - hc) - np.outer(hK, nd)
    pairs = cKDTree(latQ).sparse_distance_matrix(cKDTree(latK), FOOTPRINT_MM / 1000, output_type='ndarray')
    local_top = np.full(len(Qw), -np.inf)
    if len(pairs):
        np.maximum.at(local_top, pairs['i'], hK[pairs['j']])
    covered = np.isfinite(local_top)
    excess = (hQ - local_top) * 1000
    bad = covered & (excess > TH['dorsal_mm'])
    out['dorsal_count'] = int(bad.sum())
    out['dorsal_max_mm'] = float(excess[covered].max()) if covered.any() else -999.0
    out['_frame'] = {'u': u, 'c0': c0, 'nd': nd, 'e1': e1, 'e2': e2, 'hc': hc, 'R': R,
                     'bad_shaft': np.where(inwin)[0][bad]}
    out['_L'] = L
    return out


def judge(o):
    """Per-criterion pass flags of one frame."""
    f = {}
    f['a_palm_side'] = o['axis_side_mm'] < TH['axis_palm_side']
    f['b_wrap'] = all(o[f'{x}_wrap'] >= TH['finger_wrap'] for x in FINGERS)
    f['b_tip'] = all(o[f'{x}_gap_mm'] <= TH['tip_gap_mm'] for x in FINGERS)
    f['c_thumb'] = (o['Thumb_wrap'] >= TH['thumb_wrap'] and o['Thumb_gap_mm'] <= TH['thumb_gap_mm']
                    and o['Thumb_pen_mm'] <= TH['thumb_pen_mm']
                    and o['thumb_opposite_deg'] >= TH['thumb_opposite_deg'])
    f['d_dorsal'] = o['dorsal_count'] == 0
    return f


def severity(o):
    """Larger = worse; used to pick a clip's worst frame."""
    s = 0.0
    s += max(0.0, o['axis_side_mm'] + 0.0) / 5
    for x in FINGERS:
        s += max(0.0, TH['finger_wrap'] - o[f'{x}_wrap']) / 30
        s += max(0.0, o[f'{x}_gap_mm'] - TH['tip_gap_mm']) / 5
    s += max(0.0, TH['thumb_wrap'] - o['Thumb_wrap']) / 30
    s += max(0.0, o['Thumb_gap_mm'] - TH['thumb_gap_mm']) / 5
    s += max(0.0, o['Thumb_pen_mm'] - TH['thumb_pen_mm']) / 5
    s += max(0.0, TH['thumb_opposite_deg'] - o['thumb_opposite_deg']) / 30
    s += o['dorsal_count'] + max(0.0, o['dorsal_max_mm'] - TH['dorsal_mm']) / 5
    # tie-break among passing frames: least finger wrap slack
    s += 1e-3 * max(0.0, 360 - min(o[f'{x}_wrap'] for x in FINGERS))
    return s
