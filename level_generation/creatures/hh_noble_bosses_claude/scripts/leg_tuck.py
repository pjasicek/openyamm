#!/usr/bin/env python3
"""V-C2b-court4 (lead ruling 8): keep the Hierarch's legs inside his rigid floor-length mantle (on B_Spine2) where
they swing out through its back.

Measure (numpy, in the mantle node's frame as placed at rest, so the mantle's depth buffers are fixed): a leg vertex
(weight > .5 to B_*_Thigh/Calf/Foot/Toe) is exposed in a view when it projects outside the mantle's silhouette or lies
more than 5 mm in front of the mantle's nearest surface; views: back and 45 deg back-left/right (the open front is
not a fault).

Correction per clip, per leg, per frame (at --hz): the thigh swings about the mantle frame's lateral axis (rx, -
swings forward) and forward axis (ry, in/out) by the smallest rotation on a --grid deg grid (rx within +-max, ry
within +-side) whose exposure is within --tol vertices of the best; the knee may then fold (calf about the lateral
axis, flexion 0..--knee) the same way. No candidate may push the leg (every 2nd vertex) deeper than 2 mm (or than as authored)
into the other leg or either arm (exact signed distance as the gate's; L is solved first, R against the corrected
L), checked lazily from the best exposure down. Solved at --hz, the angles interpolated onto --out-hz keys. The angle curves are then widened (running max of |angle| over +-0.1 s, sign kept; Noble_Flight loops:
wrapped, first = last) and low-passed (Gaussian sigma --sigma s), so the correction eases in and out. Only the two thigh
and calf rotation channels change. Writes a motion_fix_court-style npz (`<clip>|<node>|rotation|t/v`); apply with
`../hh_nobles_claude/scripts/motion_fix_court.py apply <in.glb> <out.glb> <npz>`.

    leg_tuck.py <glb> <mantle glb> <out.npz> [clips...] [--hz 48] [--max 40] [--knee 40] [--sigma 0.06]
    leg_tuck.py measure <glb> <mantle glb> [clips...]      exposure per clip (sum over frames and worst frame)
"""
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'level_generation/creatures/hh_lancer_claude/scripts'))
from fistkit import Body, Prop, CI, rg, mat_to_quat, axis_angle, continuous  # noqa: E402
sys.path.insert(0, str(REPO / 'level_generation/creatures/hh_lancer_claude/scripts'))

OPT = {'--hz': 12.0, '--out-hz': 24.0, '--max': 50.0, '--side': 30.0, '--knee': 40.0, '--sigma': 0.06, '--grid': 5.0, '--tol': 3.0}
LOOP = {'Noble_Flight'}            # standing / walking / fidget: a loop
CLIPS = ['Noble_Flight', 'Noble_AttackMelee', 'Noble_AttackRanged', 'Noble_Hit', 'Noble_Cast', 'Noble_WingSpread']
SIZE, SPAN = 320, 3.0
c45, s45 = np.cos(np.pi / 4), np.sin(np.pi / 4)
VIEWS = [np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], float),
         np.array([[-c45, -s45, 0], [0, 0, 1], [-s45, c45, 0]]),
         np.array([[-c45, s45, 0], [0, 0, 1], [s45, c45, 0]]),
         # court4 v6: the sides too (the open front is at -y: a leg out of the front is outside the mantle's side
         # silhouette only in front of the body, which counts as exposed only behind the pelvis, see exposed())
         np.array([[0, -1, 0], [0, 0, 1], [-1, 0, 0]], float), np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], float)]


def zbuf(V, F, R, c):
    q = (V - c) @ R.T
    px = (q[:, 0] / SPAN + 0.5) * SIZE; py = (0.5 - q[:, 1] / SPAN) * SIZE
    zb = np.full((SIZE, SIZE), -np.inf)
    for T in F:
        xs = px[T]; ys = py[T]; zs = q[T, 2]
        x0, x1 = int(max(np.floor(xs.min()), 0)), int(min(np.ceil(xs.max()), SIZE - 1))
        y0, y1 = int(max(np.floor(ys.min()), 0)), int(min(np.ceil(ys.max()), SIZE - 1))
        if x1 < x0 or y1 < y0:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
        den = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
        if abs(den) < 1e-12:
            continue
        l0 = ((ys[1] - ys[2]) * (X - xs[2]) + (xs[2] - xs[1]) * (Y - ys[2])) / den
        l1 = ((ys[2] - ys[0]) * (X - xs[2]) + (xs[0] - xs[2]) * (Y - ys[2])) / den
        l2 = 1 - l0 - l1
        m = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
        if not m.any():
            continue
        z = np.where(m, l0 * zs[0] + l1 * zs[1] + l2 * zs[2], -np.inf)
        sub = zb[y0:y1 + 1, x0:x1 + 1]
        np.maximum(sub, z, out=sub)
    return zb


class Scene:
    def __init__(self, glb, mantle):
        self.b = b = Body(glb); m = b.mesh; pr = Prop(mantle)
        self.ni = b.names['B_Spine2']
        self.rest = b.pose(None, [0.0])[0]
        Q = rg.transform(self.rest[self.ni] @ CI, pr.rest); self.c = self.rest[b.names['B_Spine1'], :3, 3]
        self.zb = [zbuf(Q, pr.faces, R, self.c) for R in VIEWS]
        self.front_y = self.rest[b.names['B_Pelvis'], 1, 3]
        self.leg = {s: np.flatnonzero(m.weight([f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', f'B_{s}_Toe*']) > .5)
                    for s in 'LR'}
        self.arm = np.flatnonzero(m.weight(['B_*_Forearm*', 'B_*_Hand*', 'B_*_Finger*']) > .5)
        armw = m.weight(['B_*_UpperArm*', 'B_*_Forearm*', 'B_*_Hand*', 'B_*_Finger*'])
        self.armsamp = np.flatnonzero((m.weight(['B_*_Hand*', 'B_*_Finger*']) > .3) | (m.weight(['B_*_Forearm*']) > .5))
        self.legf = {s: m.faces[(m.weight([f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', f'B_{s}_Toe*']) > .5)[m.faces].all(1)]
                     for s in 'LR'}
        self.obst = {}
        for s, o in (('L', 'R'), ('R', 'L')):
            ow = m.weight([f'B_{o}_Thigh', f'B_{o}_Calf', f'B_{o}_Foot', f'B_{o}_Toe*'])
            self.obst[s] = m.faces[((ow > .5) | (armw > .5))[m.faces].all(1)]

    def pen(self, W, s):
        """Deepest point of leg s (every 2nd vertex) inside the other leg or either arm, or of a forearm/hand sample
        (the gate's arm_body samples) inside leg s (exact signed distance of the gate's kind, open surfaces
        oriented), metres; positive = clear."""
        from gatesdf import ExactSigned
        P = self.b.skin(W)
        ex = ExactSigned(P, self.obst[s], self.b.mesh.faces)
        d = float(ex.signed(P[self.leg[s][::2]]).min())
        own = ExactSigned(P, self.legf[s], self.b.mesh.faces)   # and the gate's arm samples into this leg
        return min(d, float(own.signed(P[self.armsamp]).min()))

    def arm_gap(self, W, ids):
        """Smallest distance from a forearm/hand vertex (either side) or a vertex of the other leg to these leg
        vertices at pose W: (arm gap, leg gap)."""
        from scipy.spatial import cKDTree
        other = self.leg['R'] if ids is self.leg['L'] else self.leg['L']
        P = self.b.skin(W, ids=np.concatenate([ids, self.arm, other]))
        d = cKDTree(P[:len(ids)]).query(P[len(ids):])[0]
        return float(d[:len(self.arm)].min()), float(d[len(self.arm):].min())

    def exposed(self, W, ids):
        """Exposed count for the vertex ids at pose W (world matrices)."""
        A = self.rest[self.ni] @ np.linalg.inv(W[self.ni])
        P = rg.transform(A, self.b.skin(W, ids=ids))
        bad = np.zeros(len(ids), bool)
        for R, zb in zip(VIEWS, self.zb):
            q = (P - self.c) @ R.T
            px = ((q[:, 0] / SPAN + 0.5) * SIZE).astype(int); py = ((0.5 - q[:, 1] / SPAN) * SIZE).astype(int)
            inside = (px >= 0) & (px < SIZE) & (py >= 0) & (py < SIZE)
            z = np.full(len(ids), -np.inf); z[inside] = zb[py[inside], px[inside]]
            hit = q[:, 2] > z + 0.005
            if R[2, 1] == 0:                   # side views: only legs behind the pelvis's frontal plane count
                hit &= P[:, 1] > self.front_y
            bad |= hit
        return int(bad.sum())


def rotate_local(b, loc, ti, bone, axis_world, W, deg):
    """Rotate bone (local quaternion at frame ti) by deg about a world axis (through its own joint)."""
    bi = b.names[bone]; pa = b.parents[bi]
    Rp = W[pa, :3, :3]; Rp = Rp / np.linalg.norm(Rp, axis=0, keepdims=True)
    ax = Rp.T @ axis_world
    loc['r'][ti, bi] = mat_to_quat(axis_angle(ax, deg * np.pi / 180) @ rg.rotation(loc['r'][ti, bi]))


def frame_axes(sc, W):
    """World directions of the mantle frame's lateral (x) and forward (y) axes at pose W."""
    Ainv = W[sc.ni] @ np.linalg.inv(sc.rest[sc.ni])
    R = Ainv[:3, :3] / np.linalg.norm(Ainv[:3, :3], axis=0, keepdims=True)
    return R[:, 0], R[:, 1]


def corrected(sc, loc, ti, s, rx, ry, knee, W):
    """loc slice (one frame) with the thigh swung rx about the lateral and ry about the forward axis, then the
    calf folded by knee about the lateral axis."""
    b = sc.b
    L = {k: v[ti:ti + 1].copy() for k, v in loc.items()}
    lat, fwd = frame_axes(sc, W)
    rv = lat * rx + fwd * ry; ang = np.linalg.norm(rv)
    if ang > 1e-9:
        rotate_local(b, L, 0, f'B_{s}_Thigh', rv / ang, W, ang)
    if knee:
        rotate_local(b, L, 0, f'B_{s}_Calf', lat, b.world(L)[0], knee)
    return L


def solve_clip(sc, clip):
    b = sc.b
    t0, t1 = b.clip_range(clip); n = int(round((t1 - t0) * OPT['--hz'])) + 1
    ts = np.linspace(t0, t1, n)
    no = int(round((t1 - t0) * OPT['--out-hz'])) + 1; to = np.linspace(t0, t1, no)
    loc = b.local(clip, ts); W0 = b.world(loc)
    loc0 = {k: v.copy() for k, v in loc.items()}
    mx = OPT['--max']; st = OPT['--grid']
    gx = np.arange(-mx, mx + 1e-6, st); gy = np.arange(-OPT['--side'], OPT['--side'] + 1e-6, st)
    kgrid = np.arange(0, OPT['--knee'] + 1e-6, st)   # flexion only (+ folds the foot back; - would hyperextend)
    ang = {(s, k): np.zeros(n) for s in 'LR' for k in ('rx', 'ry', 'knee')}
    before = after = 0
    for ti in range(n):
        Wt = W0[ti]
        for s in 'LR':
            ids = sc.leg[s]
            e0 = sc.exposed(Wt, ids); before += e0
            if e0 <= OPT['--tol']:
                continue
            p0 = sc.pen(Wt, s)
            pmin = min(p0, 0.0) - 0.002          # no new penetration of this leg into the other leg / arms (2 mm)
            cache = {}

            def clear(key, Wc):
                if key not in cache:
                    cache[key] = sc.pen(Wc, s) >= pmin
                return cache[key]
            res = []
            for rx in gx:
                for ry in gy:
                    Wc = b.world(corrected(sc, loc, ti, s, rx, ry, 0, Wt))[0]
                    res.append((sc.exposed(Wc, ids), rx * rx + ry * ry, rx, ry, Wc))
            res.sort(key=lambda r: (r[0], r[1]))
            pick = None; checks = 0
            for r in res:                          # lazily: the best exposures first, clearance on demand
                if pick is not None and r[0] > pick[0] + OPT['--tol']:
                    break
                if pick is not None and r[1] >= pick[1]:
                    continue
                if r[0] >= e0:                     # no better than as authored: keep the authored leg
                    if pick is None:
                        pick = (e0, 0.0, 0.0, 0.0, Wt)
                    break
                checks += 1
                if checks > 60:
                    break
                if clear((r[2], r[3], 0), r[4]):
                    pick = r
            if pick is None:
                pick = (e0, 0.0, 0.0, 0.0, Wt)
            e, _, rx, ry, _ = pick
            kres = [(e, 0.0, 0.0)]
            if rx or ry:
                for kd in kgrid[1:]:
                    Wc = b.world(corrected(sc, loc, ti, s, rx, ry, kd, Wt))[0]
                    ek = sc.exposed(Wc, ids)
                    if ek < e - OPT['--tol'] and clear((rx, ry, kd), Wc):
                        kres.append((ek, abs(kd), kd))
            kb = min(r[0] for r in kres)
            kd = min((r for r in kres if r[0] <= kb + OPT['--tol']), key=lambda r: r[1])[2]
            ang[(s, 'rx')][ti], ang[(s, 'ry')][ti], ang[(s, 'knee')][ti] = rx, ry, kd
            if s == 'L':                          # R is searched against the corrected L of this frame
                Lc = corrected(sc, loc, ti, 'L', rx, ry, kd, Wt)
                for k in loc:
                    loc[k][ti] = Lc[k][0]
                Wt = b.world(Lc)[0]
    # widen (running max of |angle| over +-0.1 s, sign kept) and low-pass: eased in and out
    w = max(1, int(round(0.1 * OPT['--hz'])))
    sig = OPT['--sigma'] * OPT['--hz']; kx = np.arange(-int(4 * sig) - 1, int(4 * sig) + 2)
    ker = np.exp(-0.5 * (kx / sig) ** 2); ker /= ker.sum()
    for key, a in ang.items():
        if clip in LOOP:                      # first and last frame are one pose: wrap around
            aa = np.concatenate([a[-w - 1:-1], a, a[1:w + 1]])
            wide = np.array([aa[i:i + 2 * w + 1][np.argmax(np.abs(aa[i:i + 2 * w + 1]))] for i in range(n)])
        else:
            wide = np.array([a[max(0, i - w):i + w + 1][np.argmax(np.abs(a[max(0, i - w):i + w + 1]))]
                             for i in range(n)])
        pad = np.pad(wide, len(kx) // 2, mode='wrap' if clip in LOOP else 'edge')
        ang[key] = np.convolve(pad, ker, mode='valid')[:n]
        if clip in LOOP:
            ang[key][-1] = ang[key][0] = 0.5 * (ang[key][0] + ang[key][-1])
    ang = {k: np.interp(to, ts, a) for k, a in ang.items()}      # onto the output keys
    ts, n = to, no
    base = b.local(clip, ts); W0 = b.world(base)

    def fac(sv, k):                       # scale value 1..0 scales the in/out swing (ry) first, then all (-1..0)
        return (1.0 if sv >= 0 else 0.0) if k != 'ry' else max(sv, 0.0) if sv >= 0 else 0.0

    def eff(sv, k):
        return fac(sv, k) if sv >= 0 else (1.0 + sv if k != 'ry' else 0.0)

    def build(scale):
        loc = {k: v.copy() for k, v in base.items()}
        for ti in range(n):
            for s in 'LR':
                L = corrected(sc, loc, ti, s, *(eff(scale[ti], k) * ang[(s, k)][ti] for k in ('rx', 'ry', 'knee')), W0[ti])
                for k in loc:
                    loc[k][ti] = L[k][0]
        return loc
    # the widened, low-passed curves combine leg poses the per-frame search never met: where a leg then sinks more
    # than 2 mm (or than authored) into the other leg or an arm, both legs' corrections are scaled down on that
    # frame: scale 1 .. 0 shrinks the in/out swing (ry) only, 0 .. -1 then the forward swing and knee too; the scale
    # curve is widened (running min +-0.1 s) and low-passed like the angles
    scale = np.ones(n)
    p0 = [min(sc.pen(W0[ti], 'L'), sc.pen(W0[ti], 'R')) for ti in range(n)]
    for it in range(3):
        loc = build(scale); W1 = b.world(loc); bad = 0
        for ti in range(n):
            lim = min(p0[ti], 0.0) - 0.002
            if min(sc.pen(W1[ti], 'L'), sc.pen(W1[ti], 'R')) >= lim:
                continue
            bad += 1
            for f in np.arange(scale[ti] - 0.2, -1.0 - 1e-6, -0.2):
                one = {k: v[ti:ti + 1].copy() for k, v in base.items()}
                for s in 'LR':
                    one = corrected(sc, one, 0, s, *(eff(f, k) * ang[(s, k)][ti] for k in ('rx', 'ry', 'knee')), W0[ti])
                Wf = b.world(one)[0]
                scale[ti] = f
                if min(sc.pen(Wf, 'L'), sc.pen(Wf, 'R')) >= lim:
                    break
        if not bad:
            break
        wo = max(1, int(round(0.1 * OPT['--out-hz'])))
        mn = np.array([scale[max(0, i - wo):i + wo + 1].min() for i in range(n)])
        so = OPT['--sigma'] * OPT['--out-hz']; kx2 = np.arange(-int(4 * so) - 1, int(4 * so) + 2)
        k2 = np.exp(-0.5 * (kx2 / so) ** 2); k2 /= k2.sum()
        scale = np.minimum(scale, np.convolve(np.pad(mn, len(kx2) // 2, mode='edge'), k2, mode='valid')[:n])
        print(f'  {clip}: separation pass {it}: {bad} frames with legs inside each other/arms, scale min '
              f'{scale.min():.2f}', flush=True)
    if clip in LOOP:
        scale[0] = scale[-1] = min(scale[0], scale[-1])
    loc = build(scale); W1 = b.world(loc)
    for k in ang:
        ang[k] = ang[k] * np.array([eff(v, k[1]) for v in scale])
    worst = min(min(sc.pen(W1[ti], 'L'), sc.pen(W1[ti], 'R')) - min(p0[ti], 0.0) for ti in range(n))
    print(f'  {clip}: deepest new leg-in-leg/arm after the separation {-worst * 1000:.1f} mm', flush=True)
    for ti in range(n):
        for s in 'LR':
            after += sc.exposed(W1[ti], sc.leg[s])
    out = {}
    for s in 'LR':
        for bone in (f'B_{s}_Thigh', f'B_{s}_Calf'):
            bi = b.names[bone]
            out[f'{clip}|{bone}|rotation|t'] = ts.astype(np.float32)
            out[f'{clip}|{bone}|rotation|v'] = continuous(loc['r'][:, bi]).astype(np.float32)
    rep = {f'{s}_{k}': (round(float(ang[(s, k)].min()), 1), round(float(ang[(s, k)].max()), 1))
           for s in 'LR' for k in ('rx', 'ry', 'knee')}
    print(f'{clip}: exposed leg-vertex frames {before} -> {after}; angle ranges {rep}', flush=True)
    return out


def measure(a):
    sc = Scene(a[0], a[1])
    for clip in a[2:] or CLIPS + ['Noble_Death', 'Noble_Dead']:
        t0, t1 = sc.b.clip_range(clip); ts = np.arange(t0, t1 + 1e-6, 1 / OPT['--hz'])
        Ws = sc.b.pose(clip, ts)
        e = [(sc.exposed(Ws[i], sc.leg['L']), sc.exposed(Ws[i], sc.leg['R'])) for i in range(len(ts))]
        tot = sum(x + y for x, y in e); wi = int(np.argmax([x + y for x, y in e]))
        print(f'{clip}: exposed {tot} (L {sum(x for x, _ in e)}, R {sum(y for _, y in e)}), worst '
              f'{e[wi]} at {ts[wi]:.3f} of {len(ts)} frames, leg verts L {len(sc.leg["L"])} R {len(sc.leg["R"])}')


def main():
    args = sys.argv[1:]
    for k in list(OPT):
        while k in args:
            i = args.index(k); OPT[k] = float(args[i + 1]); args = args[:i] + args[i + 2:]
    if args[0] == 'measure':
        return measure(args[1:])
    glb, mantle, outp = args[:3]
    sc = Scene(glb, mantle); out = {}
    for clip in args[3:] or CLIPS:
        out.update(solve_clip(sc, clip))
    np.savez_compressed(outp, **out)
    print('WROTE', outp)


if __name__ == '__main__':
    main()
