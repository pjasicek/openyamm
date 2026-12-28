"""Clearance on every frame, exact against the proxy's convex pieces: bow, strings and arrow against the body; arrow against the riser; draw arm against head, trunk and bow; floor. touch(R, p, s) -> table of the deepest contacts."""
from scipy.spatial import ConvexHull
from motion import *
PCN = [str(x) for x in g['pieces']]; pc = g['piece']; HULL = []
for i, n in enumerate(PCN):
    if n.startswith('skip'): continue
    j = ix[n.split(':')[1]]; q = (V[pc == i] - Bp[j]) @ BR[j]; HULL.append((n, j, ConvexHull(q, qhull_options='QJ').equations, q[ConvexHull(q, qhull_options='QJ').vertices]))
SPH = {n: (q.mean(0), np.linalg.norm(q - q.mean(0), axis=1).max()) for n, _, _, q in HULL}
def near(q, nm, p, R, pad=.006): c, r = SPH[nm]; m = np.linalg.norm(q - (p + R @ c), axis=1) < r + pad; return q[m]          # broad phase: only points inside the piece's sphere
nb = np.nonzero(pc < 0)[0][-1] + 1 - len([str(x) for x in g['bowpart']]) if 0 else int((W[:, NB:].sum(1) < .5).sum()); BP_ = np.array([str(x) for x in g['bowpart']]); bf = FC[(FC >= nb).all(1)] - nb; PV = {k: np.unique(bf[BP_ == k]) for k in dict.fromkeys(BP_)}; BV, BW_ = V[nb:], W[nb:]
def dense(idx, step=.02):                                  # vertices plus points along the piece's edges
    f = bf[np.isin(bf, idx).all(1)]; e = np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0); A = [(a, a, 0.) for a in idx]
    for a, b in e:
        L = np.linalg.norm(BV[a] - BV[b]); A += [(a, b, k / n) for n in [int(L / step)] for k in range(1, n)] if L > step else []
    return np.array([x[0] for x in A]), np.array([x[1] for x in A]), np.array([x[2] for x in A])[:, None]
GRP = {'bow': ['Grip', 'Ring', 'Riser', 'Plate', 'Claw'], 'limbs': ['Limb', 'Shoe', 'Wheel', 'Axle', 'Dish'], 'spare arrows': ['Spare'], 'string': ['String'], 'arrow': ['Arrow']}; DN = {k: dense(np.concatenate([PV[x] for x in v])) for k, v in GRP.items()}
RH = []                                                    # riser, ring, plate as convex pieces in the bow's frame
for k in ('Riser', 'Ring', 'Grip', 'Plate'):
    for s in (1, -1):
        q = BV[PV[k]] - Bp[NB]; q = q[q[:, 2] * s > (0 if k != 'Grip' else -1)]; RH.append((k, ConvexHull(q).equations))
def sd(q, eq): return (q @ eq[:, :3].T + eq[:, 3]).max(-1)
SKIP = {'bow': ('B_L_Hand', 'B_L_Finger1', 'B_L_Finger11'), 'arrow': ('B_L_Hand', 'B_L_Finger1', 'B_L_Finger11', 'B_R_Hand', 'B_R_Finger1', 'B_R_Finger11'), 'string': ('B_R_Hand', 'B_R_Finger1', 'B_R_Finger11'), 'spare arrows': (), 'limbs': ()}
def touch(R, p, s, tol=.003, fr0=0):
    out = {}; v = skin(R, p, None, s)[:, nb:]; n = len(R)
    def note(k, f, d):
        if d < -tol: a = out.setdefault(k, [0, 0, []]); a[2].append(f + fr0); a[0], a[1] = (d, f + fr0) if d < a[0] else (a[0], a[1])
    for f in range(n):
        for k, (a, b, t) in DN.items():
            if k == 'arrow' and s[f] < .02: continue
            q = v[f, a] * (1 - t) + v[f, b] * t
            for nm, j, eq, _ in HULL:
                if NM[j] in SKIP[k]: continue
                qn = near(q, nm, p[f, j], R[f, j])
                if len(qn): note(f'{k} in {nm}', f, sd((qn - p[f, j]) @ R[f, j], eq).min())
            if k == 'arrow':
                for nm, eq in RH: note(f'arrow in {nm}', f, sd((q - p[f, NB]) @ R[f, NB], eq).min())
            note(f'{k} in the floor', f, q[:, 2].min())
        for nm, j, eq, q0 in HULL:                         # arms against head, trunk, bow and thighs
            jn = NM[j]
            if not any(x in jn for x in ('Hand', 'Finger', 'Forearm')): continue
            a = q0[None]; r = np.concatenate([q0, (q0[:, None] * .5 + q0[None] * .5).reshape(-1, 3)[::max(1, len(q0) ** 2 // 400)]]) @ R[f, j].T + p[f, j]
            for nm2, j2, eq2, _ in HULL:
                if NM[j2] in ('B_Head', 'B_Neck', 'B_Spine', 'B_Spine1', 'B_Spine2', 'B_Pelvis') or 'Thigh' in NM[j2]: rn = near(r, nm2, p[f, j2], R[f, j2]); len(rn) and note(f'{nm} in {nm2}', f, sd((rn - p[f, j2]) @ R[f, j2], eq2).min())
            if jn[2] == 'R':
                for nm2, eq2 in RH: note(f'{nm} in {nm2}', f, sd((r - p[f, NB]) @ R[f, NB], eq2).min())
    return out
def show(name, o):
    print(f'  {name} contacts:', 'none' if not o else '')
    for k, (d, f, l) in sorted(o.items(), key=lambda x: x[1][0]): print(f'    {k}: {-d * 1000:.0f} mm at frame {f}, {len(l)} frames {l[0]}-{l[-1]}')
SGN = {}; SIDE_ = [int(os.environ.get('SIDE', 99))]      # frames over which the string keeps to one side of the bow arm
def push(R, p, s, tol=.002, gap=.004):
    """(n,3) shift that takes bow, limbs, dish, spare arrows and clipped arrow out of the body (deepest contact of every frame, along the plane it is nearest to), and (n,) turn of the string off the bow arm, radians."""
    v = skin(R, p, None, s)[:, nb:]; n = len(R); out = np.zeros((n, 3)); turn = np.zeros(n); fa = ix['B_L_Forearm']
    if SIDE_[0] >= 99 and not SGN: x0 = R[0, NB].T @ (p[0, fa] * .55 + p[0, HL] * .45 - p[0, NB]); SGN[0] = 1 if x0[0] > 0 else -1            # the side of the first frame, for the whole clip
    for f in range(n):
        best = -tol
        for k, (a, b, t) in DN.items():
            q = v[f, a] * (1 - t) + v[f, b] * t
            for nm, j, eq, _ in HULL:
                if NM[j] in SKIP[k] or NM[j][:4] == 'B_R_' and ('Hand' in NM[j] or 'Finger' in NM[j] or 'Forearm' in NM[j]) or (k == 'arrow' and s[f] > CLIP * 1.05): continue
                qn = near(q, nm, p[f, j], R[f, j])
                if not len(qn): continue
                D = (qn - p[f, j]) @ R[f, j] @ eq[:, :3].T + eq[:, 3]; m = D.max(1); i = m.argmin()
                if m[i] >= -tol: continue
                if j == fa and k == 'string': x = R[f, NB].T @ (p[f, j] * .55 + p[f, HL] * .45 - p[f, NB]); near_ = [q_ for q_ in SGN if abs(q_ - f) <= SIDE_[0]]; sg = SGN[min(near_, key=lambda q_: abs(q_ - f))] if near_ else (1 if x[0] > 0 else -1); SGN[f] = sg; turn[f] = sg * max(abs(turn[f]), -m[i] + gap + .004); continue
                if m[i] < best:                            # of all planes the one that frees every point with the shortest way
                    N3 = eq[:, :3] @ R[f, j].T; h = np.where(np.abs(N3[:, 2]) < .8, -(D.min(0)), 9.); c = h.argmin(); best = m[i]; out[f] = N3[c] * (min(h[c], .05) + gap)
    return out, turn / .13
def widen(x, r=3, sg=1.3):                                 # neighbours share the shift, so that the path stays smooth
    a = x.reshape(len(x), -1); q = np.pad(a, ((r, r), (0, 0))); hi = np.max([q[i:len(a) + i] for i in range(2 * r + 1)], 0); lo = np.min([q[i:len(a) + i] for i in range(2 * r + 1)], 0); w = np.where(hi > -lo, hi, lo); return gaussian_filter1d(w, sg, axis=0).reshape(x.shape)
