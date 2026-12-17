"""Pure numpy helpers for the rider rig (used inside Blender and offline): rotations, bone-frame cloning, finger chain
kinematics, the fist solve round a cylinder (grip_solve.py's method, m246), the finger solve against a surface (the
saddle horn) and a two-bone IK."""
import numpy as np


def unit(v):
    v = np.asarray(v, float)
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.maximum(n, 1e-12)


def rot(axis, ang):
    """Rotation matrix about a unit axis by ang radians (Rodrigues)."""
    k = unit(axis)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * K @ K


def rot_many(axis, angs):
    """(N, 3, 3) rotations about one axis."""
    k = unit(axis)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    s, c = np.sin(angs)[:, None, None], np.cos(angs)[:, None, None]
    return np.eye(3)[None] + s * K[None] + (1 - c) * (K @ K)[None]


def swing(a, b):
    """Smallest rotation taking direction a onto direction b."""
    a, b = unit(a), unit(b)
    v = np.cross(a, b)
    s, c = np.linalg.norm(v), float(a @ b)
    if s < 1e-9:
        if c > 0:
            return np.eye(3)
        p = unit(np.cross(a, [1, 0, 0] if abs(a[0]) < 0.9 else [0, 1, 0]))
        return rot(p, np.pi)
    return rot(v / s, np.arctan2(s, c))


def basis(f, t):
    """Right-handed frame with columns f, t (made normal to f), f x t."""
    f = unit(f)
    t = unit(t - f * (t @ f))
    return np.column_stack([f, t, np.cross(f, t)])


def angle_deg(R):
    return float(np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))))


def mat_quat(R):
    """(w, x, y, z) of a rotation matrix."""
    m = np.asarray(R, float)
    t = np.trace(m)
    if t > 0:
        s = np.sqrt(t + 1.0) * 2
        q = [0.25 * s, (m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s]
    elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = np.sqrt(1.0 + m[0, 0] - m[1, 1] - m[2, 2]) * 2
        q = [(m[2, 1] - m[1, 2]) / s, 0.25 * s, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s]
    elif m[1, 1] > m[2, 2]:
        s = np.sqrt(1.0 + m[1, 1] - m[0, 0] - m[2, 2]) * 2
        q = [(m[0, 2] - m[2, 0]) / s, (m[0, 1] + m[1, 0]) / s, 0.25 * s, (m[1, 2] + m[2, 1]) / s]
    else:
        s = np.sqrt(1.0 + m[2, 2] - m[0, 0] - m[1, 1]) * 2
        q = [(m[1, 0] - m[0, 1]) / s, (m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, 0.25 * s]
    q = np.array(q)
    return q / np.linalg.norm(q)


def local_from_world(R_rest, D):
    """Pose-bone basis rotation for a world-frame rotation D at a bone whose parents carry their own world deltas
    composed in the rest world frame: Q = R_rest^-1 D R_rest."""
    return R_rest.T @ D @ R_rest


# ------------------------------------------------------------------ finger chains


def chain_fk(P, axis, th):
    """P (m, 3): joint heads j0..j(m-2) and the tip; axis: the hinge axis (world, rest); th (N, m-1) flex angles.
    Every joint turns the rest of the chain about the same hinge axis through the joint (a planar finger).
    Returns (N, m, 3)."""
    N = len(th)
    out = np.repeat(P[None].astype(float), N, axis=0)
    for i in range(P.shape[0] - 1):
        Rm = rot_many(axis, th[:, i])                       # (N, 3, 3)
        rel = out[:, i + 1:] - out[:, i:i + 1]
        out[:, i + 1:] = out[:, i:i + 1] + np.einsum('nij,nkj->nki', Rm, rel)
    return out


def seg_points(X, k=6):
    """(N, m, 3) chain points -> (N, (m-1)*k, 3) samples along every segment (both ends excluded but the last)."""
    t = np.linspace(0, 1, k + 1)[1:]
    a, b = X[:, :-1], X[:, 1:]
    return (a[:, :, None] + (b - a)[:, :, None] * t[None, None, :, None]).reshape(len(X), -1, 3)


def cyl_dist(Q, c, u):
    """Distance of points to the axis line (c, u) and their coordinate along it."""
    v = Q - c
    s = v @ u
    return np.linalg.norm(v - s[..., None] * u, axis=-1), s


def solve_finger_cyl(P, axis, r_f, c, u, R, grids, prev=None, sep=None):
    """Fist solve for one long finger round the cylinder (c, u, R): flex angles (deg grids per joint) that put the
    phalanx axes at R + r_f from the handle axis (skin on the handle surface), never closer than R + 0.8 r_f (sink),
    and wrap as far as the chain reaches. prev: an already solved neighbouring finger chain (M, 3) to keep r_f*1.6
    away from (no finger through finger). Returns (angles deg, chain points, report)."""
    G = np.array(np.meshgrid(*[np.radians(g) for g in grids], indexing='ij')).reshape(len(grids), -1).T
    X = chain_fk(P, axis, G)
    S = seg_points(X, 6)
    d, s = cyl_dist(S, c, u)
    target = R + r_f + 0.001
    err = d - target
    sink = np.maximum(0, (R + 0.8 * r_f) - d)
    cost = (err ** 2).mean(1) + 40 * (sink ** 2).sum(1)
    # wrap reward: the tip's angle round the axis from the knuckle (more wrap is better up to 300 deg)
    e0 = unit(P[0] - c - ((P[0] - c) @ u) * u)
    e1 = np.cross(u, e0)
    rv = S - c - (s[..., None] * u)
    th = np.arctan2(rv @ e1, rv @ e0)
    dth = (np.diff(th, axis=1) + np.pi) % (2 * np.pi) - np.pi
    wrap = np.abs(np.degrees(dth.sum(1)))
    cost = cost - 2e-6 * np.minimum(wrap, 300)
    if prev is not None and sep is not None:
        dd = np.linalg.norm(S[:, :, None, :] - prev[None, None, :, :], axis=-1).min(axis=(1, 2))
        cost = cost + 40 * np.maximum(0, sep - dd) ** 2
    k = int(np.argmin(cost))
    rep = {'angles_deg': [round(float(np.degrees(x)), 1) for x in G[k]], 'rms_err': round(float(np.sqrt((err[k] ** 2).mean())), 5),
           'sink': round(float(sink[k].max()), 5), 'wrap_deg': round(float(wrap[k]), 1),
           'min_axis_dist': round(float(d[k].min()), 5)}
    return np.degrees(G[k]), X[k], S[k], rep


def solve_finger_surface(P, axis, r_f, sdist, grids, contact=('tip', 'mid')):
    """Finger solve against a surface: sdist(points (M, 3)) -> signed distances (negative inside). Penetration of the
    phalanx skin (sdist < r_f) is penalised hard; the fingertip pad and the middle phalanx should touch (sdist ~ r_f).
    Returns (angles deg, chain points, report)."""
    G = np.array(np.meshgrid(*[np.radians(g) for g in grids], indexing='ij')).reshape(len(grids), -1).T
    X = chain_fk(P, axis, G)
    S = seg_points(X, 5)
    N, M = S.shape[:2]
    sd = sdist(S.reshape(-1, 3)).reshape(N, M)
    pen = np.maximum(0, r_f * 0.95 - sd)
    cost = 200 * (pen ** 2).sum(1)
    tip = sd[:, -2:].mean(1)
    mid = sd[:, M * 2 // 3 - 2:M * 2 // 3 + 1].mean(1)
    cost = cost + (tip - r_f) ** 2 + 0.5 * (mid - r_f) ** 2
    k = int(np.argmin(cost))
    rep = {'angles_deg': [round(float(np.degrees(x)), 1) for x in G[k]], 'penetration': round(float(pen[k].max()), 5),
           'tip_gap': round(float(tip[k] - r_f), 5), 'mid_gap': round(float(mid[k] - r_f), 5)}
    return np.degrees(G[k]), X[k], S[k], rep


# ------------------------------------------------------------------ IK


def two_bone_ik(S, L1, L2, T, pole):
    """Shoulder S, segment lengths, target T, pole direction (where the elbow should point). Returns (elbow, reach
    ratio). The target is pulled in when out of reach."""
    d = T - S
    D = float(np.linalg.norm(d))
    Dc = min(max(D, abs(L1 - L2) + 1e-4), L1 + L2 - 1e-4)
    dn = d / max(D, 1e-9)
    a = (L1 ** 2 - L2 ** 2 + Dc ** 2) / (2 * Dc)
    h = np.sqrt(max(L1 ** 2 - a ** 2, 0))
    p = pole - (pole @ dn) * dn
    p = unit(p) if np.linalg.norm(p) > 1e-9 else unit(np.cross(dn, [0, 0, 1]))
    return S + dn * a + p * h, D / (L1 + L2)


def bone_world_rot(R_rest, head, tail_new, roll_ref=None):
    """World rotation delta D that takes a bone's rest frame (direction R_rest[:,1]) onto a new direction by the
    smallest swing (optionally followed by a twist about the new direction to bring R_rest[:,2] toward roll_ref)."""
    y0 = R_rest[:, 1]
    y1 = unit(tail_new - head)
    D = swing(y0, y1)
    if roll_ref is not None:
        z = D @ R_rest[:, 2]
        zr = roll_ref - (roll_ref @ y1) * y1
        if np.linalg.norm(zr) > 1e-9:
            zr = unit(zr)
            ang = np.arctan2(np.cross(z, zr) @ y1, z @ zr)
            D = rot(y1, ang) @ D
    return D


def swing_twist(Rq, axis):
    """Split a rotation into twist about axis (deg) and the remaining swing (deg)."""
    q = mat_quat(Rq)
    p = np.array(axis) * (q[1:] @ axis)
    tw = np.array([q[0], *p])
    n = np.linalg.norm(tw)
    if n < 1e-9:
        return 180.0, angle_deg(Rq)
    tw = tw / n
    twist = 2 * np.degrees(np.arctan2(np.linalg.norm(tw[1:]), tw[0]))
    twist = (twist + 180) % 360 - 180
    sign = np.sign(tw[1:] @ axis) or 1.0
    Rt = rot(axis, np.radians(twist * sign))
    return float(twist * sign), angle_deg(Rq @ Rt.T)
