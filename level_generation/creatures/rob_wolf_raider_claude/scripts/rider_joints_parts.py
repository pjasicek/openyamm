"""Joint estimators used by rider_joints.py: arms and legs, each with two independent estimates (A ring centres,
B landmarks). Kept apart so rider_joints.py stays readable."""
import numpy as np

import rider_geom as G
from rider_trace import trace


def loop_aspect(lp):
    """Aspect ratio of a section loop (sqrt of the PCA eigenvalue ratio)."""
    q = lp['pts'] - lp['pts'].mean(0)
    ev = np.sort(np.linalg.eigvalsh(q.T @ q / len(q)))[::-1]
    return float(np.sqrt(ev[0] / max(ev[1], 1e-12)))


def split_two(C, lo, hi):
    """Split index k in [lo, hi] of a polyline into two straight runs (least summed distance to both lines)."""
    best = None
    for k in range(lo, hi + 1):
        c1, d1 = G.fit_line(C[:k + 1])
        c2, d2 = G.fit_line(C[k:])
        r1 = np.linalg.norm(np.cross(C[:k + 1] - c1, d1), axis=1).sum()
        r2 = np.linalg.norm(np.cross(C[k:] - c2, d2), axis=1).sum()
        if best is None or r1 + r2 < best[0]:
            best = (r1 + r2, k, (c1, d1), (c2, d2))
    return best[1:]


def orient(d, ref):
    return d if d @ ref >= 0 else -d


def arm(co, T, x0, sg):
    """sg -1 right, +1 left. Returns the trace and both estimates of shoulder, elbow and wrist."""
    z = 2.55
    L = [l for l in G.section(co, T, np.array([0, 0, z]), np.array([0, 0, 1.0]))
         if l['closed'] and (l['centroid'][0] - x0) * sg > 0.3]
    seed = max(L, key=lambda l: (l['centroid'][0] - x0) * sg)['centroid']
    L2 = [l for l in G.section(co, T, np.array([0, 0, z + 0.05]), np.array([0, 0, 1.0]))
          if l['closed'] and (l['centroid'][0] - x0) * sg > 0.3]
    up = max(L2, key=lambda l: (l['centroid'][0] - x0) * sg)['centroid']
    tr = trace(co, T, seed, seed - up, step=0.02, nmax=80)
    C = np.array([t[0] for t in tr])
    R = np.array([t[1] for t in tr])
    if C[0, 2] < C[-1, 2]:
        C, R = C[::-1], R[::-1]
    n = len(C)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    # ---- wrist A: the narrowest ring of the distal half, before the hand's last sections
    lo = n // 2
    hand_max = lo + int(np.argmax(R[lo:]))           # the widest ring of the hand
    wi = lo + int(np.argmin(R[lo:hand_max]))
    wristA = C[wi]
    # ---- elbow A: the split of the shoulder..wrist centreline into two straight runs, kept in its middle
    klo = int(np.searchsorted(s, s[wi] * 0.3))
    khi = int(np.searchsorted(s, s[wi] * 0.75))
    k, (c1, d1), (c2, d2) = split_two(C[:wi + 1], klo, khi)
    d1 = orient(d1, C[k] - C[0])
    d2 = orient(d2, C[wi] - C[k])
    bend = float(np.degrees(np.arccos(np.clip(d1 @ d2, -1, 1))))
    if bend > 20:
        elbowA, gap = G.closest_between_lines(c1, d1, c2, d2)
    else:
        elbowA, gap = C[k], 0.0
    r_el = float(R[k])
    # ---- elbow B: the olecranon, the skin point farthest out along the bend's outer bisector near the elbow,
    # moved in by the elbow ring radius
    outer = G.unit(d1 - d2)
    near = co[np.unique(T)]
    near = near[np.linalg.norm(near - elbowA, axis=1) < 1.3 * r_el + 0.05]
    ole = near[np.argmax((near - elbowA) @ outer)]
    elbowB = ole - outer * r_el
    if bend < 30:
        # a nearly straight arm has no clear olecranon: B is the elbow's waist, the narrowest ring within 0.1 of A
        win = np.nonzero(np.abs(s - s[k]) < 0.1)[0]
        elbowB = C[win[np.argmin(R[win])]]
    # ---- wrist B: the palm starts where the sections turn flat (aspect over 1.6), one wrist radius before it
    asp = []
    for i in range(wi, n):
        loops = [l for l in G.section(co, T, C[i], G.unit(C[min(i + 1, n - 1)] - C[max(i - 1, 0)])) if l['closed']]
        lp = min(loops, key=lambda l: np.linalg.norm(l['centroid'] - C[i])) if loops else None
        asp.append(loop_aspect(lp) if lp is not None else 0)
    asp = np.array(asp)
    flat = np.nonzero(asp > 1.6)[0]
    pi = wi + (int(flat[0]) if len(flat) else 0)
    dh = orient(G.unit(C[-1] - C[wi]), C[-1] - C[wi])
    wristB = C[pi] - dh * float(R[wi])
    # ---- shoulder: the upper-arm axis (rings from the trace top to the elbow)
    cu, du = G.fit_line(C[:k + 1])
    du = orient(du, C[k] - C[0])                 # points down the arm
    r_up = float(np.median(R[:max(k - 1, 3)]))
    # A: the armpit (the top of the free arm, where the section merges into the trunk) plus one upper-arm radius
    # up the axis
    t_top = (C[0] - cu) @ du
    shoulderA = cu + du * (t_top - r_up)
    # B: the acromion - the highest skin over the axis (within 1.2 radii of it, at most 0.45 above the armpit), less
    # one upper-arm radius down the axis
    rel = co[np.unique(T)] - cu
    along = rel @ du
    rad = np.linalg.norm(rel - np.outer(along, du), axis=1)
    lateral = (co[np.unique(T)][:, 0] - x0) * sg > (C[0, 0] - x0) * sg - 0.5 * r_up   # not the trapezius slope
    ok = (rad < 1.2 * r_up) & (along < t_top) & (along > t_top - 0.45) & lateral
    cand = co[np.unique(T)][ok]
    top = cand[np.argmax(cand[:, 2])]
    shoulderB = cu + du * (((top - cu) @ du) + r_up)
    return {'trace': C, 'radius': R, 'arc': s, 'wrist_i': wi, 'elbow_i': k, 'palm_i': pi, 'r_up': r_up,
            'r_elbow': r_el, 'bend_deg': bend, 'aspect': asp,
            'shoulderA': shoulderA, 'shoulderB': shoulderB, 'elbowA': elbowA, 'elbowB': elbowB,
            'elbow_line_gap': gap, 'wristA': wristA, 'wristB': wristB, 'up_dir': du, 'fore_dir': d2, 'hand_dir': dh,
            'shoulder_top': top, 'olecranon': ole, 'hand_end': C[-1]}


def leg(co, T, x0, sg, Vall):
    """sg -1 right, +1 left. Thigh and calf traces, both estimates of the knee (and ankle where the foot exists)."""
    seed = np.array([x0 + sg * 0.30, 0.15, 1.96])
    trT = trace(co, T, seed, np.array([sg * 0.56, -0.74, -0.37]), step=0.02, nmax=40, rmax=0.27)
    CT = np.array([t[0] for t in trT])
    RT = np.array([t[1] for t in trT])
    if CT[0, 1] < CT[-1, 1]:        # order hip -> knee (the knee is forward, -Y)
        CT, RT = CT[::-1], RT[::-1]
    # the free thigh: past the pelvis (radius under 0.235) and before the knee bend (local direction within 30
    # degrees of the seed direction, contiguous from the root)
    d_seed = G.unit(np.array([sg * 0.56, -0.74, -0.37]))
    loc = np.array([G.unit(CT[min(i + 1, len(CT) - 1)] - CT[max(i - 1, 0)]) for i in range(len(CT))])
    straight = loc @ d_seed > np.cos(np.radians(30))
    stop = len(CT)
    for i in range(len(CT) // 3, len(CT)):
        if not straight[i]:
            stop = i
            break
    CT, RT = CT[:stop], RT[:stop]
    free = RT < 0.235
    ct, dt = G.fit_line(CT[free])
    dt = orient(dt, CT[-1] - CT[0])
    L = [l for l in G.section(co, T, np.array([0, 0, 1.6]), np.array([0, 0, 1.0]))
         if l['closed'] and (l['centroid'][0] - x0) * sg > 0.3]
    cseed = L[0]['centroid']
    trC = trace(co, T, cseed, np.array([0, 0.25, -1.0]), step=0.02, nmax=60)
    CC = np.array([t[0] for t in trC])
    RC = np.array([t[1] for t in trC])
    if CC[0, 2] < CC[-1, 2]:
        CC, RC = CC[::-1], RC[::-1]
    n = len(CC)
    has_foot = CC[-1, 2] < 1.3
    ai = (n // 3 + int(np.argmin(RC[n // 3:n - 4]))) if has_foot else n - 1
    cc, dc = G.fit_line(CC[:ai + 1])
    dc = orient(dc, np.array([0, 0, -1.0]))
    kneeA, gk = G.closest_between_lines(ct, dt, cc, dc)
    outer = G.unit(dt - dc)
    r_knee = float(np.median(np.r_[RT[-3:], RC[:3]]))
    near = Vall[np.linalg.norm(Vall - kneeA, axis=1) < 1.3 * r_knee + 0.05]
    cap = near[np.argmax((near - kneeA) @ outer)]
    kneeB = cap - outer * r_knee
    out = {'thigh_trace': CT, 'thigh_radius': RT, 'calf_trace': CC, 'calf_radius': RC, 'thigh_dir': dt,
           'calf_dir': dc, 'thigh_line': (ct, dt), 'kneeA': kneeA, 'kneeB': kneeB, 'knee_line_gap': gk,
           'kneecap': cap, 'r_knee': r_knee, 'r_thigh': float(np.median(RT[free])), 'calf_end': CC[-1],
           'thigh_root': CT[0], 'ankle_i': ai}
    if has_foot:
        ankleA = CC[ai]
        cf, df = G.fit_line(CC[ai + 2:])
        df = orient(df, CC[-1] - CC[ai])
        ankleB, ga = G.closest_between_lines(cc, dc, cf, df)
        tip_cand = Vall[np.linalg.norm(Vall - CC[-1], axis=1) < 0.35]
        tip = tip_cand[np.argmax((tip_cand - ankleA) @ df)]
        out.update(ankleA=ankleA, ankleB=ankleB, ankle_line_gap=ga, foot_dir=df, toe_tip=tip)
    return out
