"""Pointed ears for the Executioner (coordinator, 2026-12-11: Maestro xm1024 has long pointed devil ears, ours were
round). Pure numpy, shared by the Blender edit (ears_ex.py) and the preview (ears_plan.py).

pointed_ears(P, T) works in Blender world coordinates of the rest pose (Z up, front -Y, the model's right at -X):
- the head's skin piece is the largest connected piece of the head faces T;
- per side, the skull side near the ear is fitted as x = quadratic(y, z) (iterated, the ear's outliers dropped), and
  the ear flap is where a vertex stands out of that fit: flap = smoothstep(excess, EX0, EX1), inside a box round
  the ear;
- the height along the ear h = smoothstep((z - Z_ROOT) / (Z_TOP - Z_ROOT)), the weight w = flap * h ** POW;
- each vertex keeps its place relative to the ear's centre line at its height, moved by w * D (out, back, up) and
  drawn in towards the line by (1 - TAPER * w): the top rim gathers into a point, the root stays where it is.
Returns the new positions, w per vertex and a report."""
import numpy as np

# cm, Blender world (the blend's own units are metres; values below are converted)
EAR_BOX = dict(x_min=8.5, y_min=-3.6, y_max=1.8, z_min=58.6, z_max=67.0)
EX0, EX1 = 0.25, 0.85
Z_ROOT, Z_TOP = 60.8, 65.8
POW = 1.4
D = (3.6, 3.0, 4.4)        # out (away from the head), back (+y), up (+z) at the tip
TAPER = 0.82


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def skin_piece(T):
    hv = np.unique(T)
    par = {int(v): int(v) for v in hv}

    def f(a):
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    for t in T:
        a, b, c = f(int(t[0])), f(int(t[1])), f(int(t[2])); par[b] = a; par[c] = a
    lab = np.array([f(int(v)) for v in hv]); u, cnt = np.unique(lab, return_counts=True)
    return hv[lab == u[np.argmax(cnt)]]


def pointed_ears(P, T):
    skin = skin_piece(T)
    Q = P * 100.0
    W = np.zeros(len(P)); NEW = Q.copy(); rep = {}
    for side in (1, -1):
        X = Q[skin].copy(); X[:, 0] *= side
        reg = (X[:, 0] > 7) & (np.abs(X[:, 1]) < 7) & (X[:, 2] > 55) & (X[:, 2] < 73)
        idx = np.nonzero(reg)[0]

        def A(Y):
            y, z = Y[:, 1], Y[:, 2] - 64
            return np.c_[np.ones_like(y), y, z, y * y, y * z, z * z]
        keep = np.ones(len(idx), bool)
        for _ in range(6):
            c, *_ = np.linalg.lstsq(A(X[idx[keep]]), X[idx[keep], 0], rcond=None)
            r = X[idx, 0] - A(X[idx]) @ c
            keep = r < 0.35
        Y = X[idx]
        box = ((Y[:, 0] > EAR_BOX['x_min']) & (Y[:, 1] > EAR_BOX['y_min']) & (Y[:, 1] < EAR_BOX['y_max'])
               & (Y[:, 2] > EAR_BOX['z_min']) & (Y[:, 2] < EAR_BOX['z_max']))
        flap = smoothstep(EX0, EX1, r) * box
        h = smoothstep(Z_ROOT, Z_TOP, Y[:, 2])
        w = flap * h ** POW
        ear = flap > 0.5
        lo = ear & (h < 0.25); hi = ear & (h > 0.75)
        c_lo = Y[lo].mean(0); c_hi = Y[hi].mean(0)
        Dv = np.array(D)
        lp = c_lo + h[:, None] * (c_hi - c_lo)
        moved = lp + w[:, None] * Dv + (1 - TAPER * w)[:, None] * (Y - lp)
        moved[:, 0] *= side
        vid = skin[idx]
        sel = w > 1e-4
        NEW[vid[sel]] = moved[sel]; W[vid[sel]] = w[sel]
        tip = moved[np.argmax(w)]
        rep['R' if side < 0 else 'L'] = dict(ear_vertices=int(ear.sum()), moved=int(sel.sum()), c_lo=c_lo.round(2).tolist(),
                                            c_hi=c_hi.round(2).tolist(), tip_cm=tip.round(2).tolist())
    return NEW / 100.0, W, rep
