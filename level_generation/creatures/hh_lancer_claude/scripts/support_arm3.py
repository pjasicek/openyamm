"""V-C2b-forge3: SupportArmBody (support_arm2.py) with a regrip (lead ruling, lanes/V-C2b_forge_brief.md, forge3).

The library slam asks the Forgemaster's L hand for a roll past 180 deg relative to its forearm; with a true elbow hinge
every continuous path then crosses the twist wrap (the 172 deg one-frame pop of runs a3-a9). With a regrip the hand
may hold the haft in a second grip: the polished fist turned 180 deg about the hand's finger axis through the haft
axis (the turned-over fist; the rotation maps the haft onto itself, so the solved finger curls still wrap it), which
shifts the needed roll by 180 deg. Each support state gets a grip index g (0 = the polished fist, 1 = turned over).
The Viterbi pass may change g only at frames inside cfg['regrip']['windows'] (the fast part of the swing), at a cost
t_g; s and phi stay continuous across a change (the elbow does not jump), rho and the wrist roll do not count there.
The clip starts and ends in g 0.

The change itself is blended over `blend` frames before and after it (2-4 frames in all): the hand moves from its last
pure-g frame to its first pure-g' frame along a turn about the finger axis through the haft (sign chosen so the hand
roll stays inside +-180, i.e. the twist unwinds), lifted off the haft by `lift_m` along the turn axis (the palm faces
the haft along it: the open hand spins flat on the haft), while the fingers open toward their rest pose by `open`
(sin-shaped; self.open_w, read by motion_fix2.py); the slide and the roll about the haft between the two pure frames
are spread over the blend (the hand stays on the haft). So the hand lets go,
turns over and re-takes the haft; no one-frame pop. The gate config must list those frames as released for that
hand (intervals), see README "Gates (V-C2b forge3)".

cfg['regrip'] keys: windows [[t0, t1], ...] (s; window 0 allows one change 0 -> 1, window 1 one change 1 -> 0, ...), t_g (cost of one change, 50), blend (frames on each side, 2),
lift_m (0.035), open (0.85), gap_extra (m added to the support avoid gap for g 1 states: the turned-over
fist's index reaches toward the other hand), span [t0, t1] (g 1 states are only built inside it; default: first window start to
last window end), fit {prop, zmax 0.89, w 20, ok_mm 2.5} (grip-fit unary cost per (g, s, rho): the polished fist
placed on the maul at that state, gate-like gap of the palm and every digit to the grip surface and depth in the maul
(CandSigned); cost w * (max(0, worst - ok_mm))^2 per mm of gap and of depth; the haft's bands every 6-7 cm make some
stations leave a digit 4-5 mm off the bare core), cache (path of a pickle: the Viterbi path before the blends is
saved there; with use_cache true it is loaded instead of solved, so blend settings are tuned without a new solve),
shape (exponent of the sin-shaped lift/open profile, 1.0; smaller = flatter, fingers open sooner).
"""
import numpy as np

from support_arm2 import SupportArmBody
from support_arm import _frame
from armkin import swing_twist, unit, axes
from fistkit import axis_angle

DEG = np.pi / 180


def _rot4(axis, ang, pivot):
    T = np.eye(4); R = axis_angle(axis, ang)
    T[:3, :3] = R; T[:3, 3] = pivot - R @ pivot
    return T


def _log_small(D):
    """Rotation vector and translation of a small rigid motion."""
    R = D[:3, :3]
    c = np.clip((np.trace(R) - 1) / 2, -1, 1); ang = np.arccos(c)
    if ang < 1e-9:
        return np.zeros(3), D[:3, 3].copy()
    v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (2 * np.sin(ang))
    return v * ang, D[:3, 3].copy()


def _exp_small(rv, t, u):
    T = np.eye(4); a = np.linalg.norm(rv)
    if a > 1e-12:
        T[:3, :3] = axis_angle(rv / a, a * u)
    T[:3, 3] = t * u
    return T


class SupportArmRegrip(SupportArmBody):
    def __init__(self, body, side, X, rail_axis, rail_point, cfg, finger_rot=None):
        super().__init__(body, side, X, rail_axis, rail_point, cfg, finger_rot)
        rc = cfg.get('regrip', {})
        self.rc = rc
        a = self.arm
        self.n_loc = a.hr.T @ a.axis_h                       # finger axis in the hand's local frame
        n = body.names; R = body.glb.rest
        wr = R[a.h][:3, 3]
        nrm = np.cross(R[n[f'B_{side}_Finger1']][:3, 3] - wr, R[n[f'B_{side}_Finger4']][:3, 3] - wr)
        self.palm_loc = a.hr.T @ unit(nrm * (1 if side == 'R' else -1))   # gate convention: toward the grip
        self.X0 = np.asarray(X, float)
        self.Xs = [self.X0, self.flip(self.X0)]
        self.open_w = {}
        self.regrip_log = []

    # -- grips --------------------------------------------------------------------------------------------------
    def turn_axis(self, G):
        """Turn-over axis (direction, pivot) for a hand-in-prop matrix G: the line from the rail point level with the
        wrist to the wrist (perpendicular to the rail, so the turn maps the haft onto itself; the wrist stays put: the
        fist turns over about the forearm's line to the haft). Falls back to the finger axis made perpendicular."""
        p = G[:3, 3]
        q = self.c0 + self.a * ((p - self.c0) @ self.a)
        n = p - q
        if np.linalg.norm(n) < 1e-4:
            n = axes(G) @ self.n_loc
            n = n - (n @ self.a) * self.a
        return unit(n), q

    def flip(self, X):
        n, q = self.turn_axis(X)
        Xf = _rot4(n, np.pi, q) @ X
        self.flip_shift_mm = float(np.linalg.norm(Xf[:3, 3] - X[:3, 3]) * 1000)
        return Xf

    # -- one arm state for a given hand world matrix and swivel (same construction as SupportArm.states) ---------
    def arm_for(self, P, ti, H, phi):
        a = self.arm; W = P.W[ti]; cfg = self.cfg
        S = W[a.u, :3, 3]; E0 = W[a.f, :3, 3]
        Pa = axes(W[a.parent_u]); Par = axes(self.b.glb.rest[a.parent_u])
        w = H[:3, 3]; Hr = axes(H)
        d = np.linalg.norm(w - S); nn = (w - S) / d
        dd = min(d, self.Lu + self.Lf - 0.002)
        x = (self.Lu ** 2 - self.Lf ** 2 + dd ** 2) / (2 * dd)
        r = np.sqrt(max(self.Lu ** 2 - x ** 2, 1e-12))
        c = S + nn * x
        ref = E0 - c; ref -= (ref @ nn) * nn
        ref = unit(ref) if np.linalg.norm(ref) > 1e-9 else unit(np.cross(nn, [0, 0, 1]))
        e = c + r * (axis_angle(nn, phi) @ ref)
        u = unit(e - S); f = unit(w - e); h = unit(np.cross(u, f))
        Up = _frame(u, h) @ self.Brest.T @ a.ur
        Fp = _frame(f, h) @ self.Arest.T @ a.fr
        _, tau = swing_twist((Fp @ a.fr.T @ a.hr).T @ Hr, a.hr.T @ a.axis_h)
        share = cfg.get('share', 0.6)
        Tw = axis_angle(Fp @ a.fr.T @ a.rf, share * tau * DEG) @ Fp @ a.fr.T @ a.tr
        wf, wr = swing_twist((Tw @ a.tr.T @ a.hr).T @ Hr, a.hr.T @ a.axis_h)
        _, uar = swing_twist((Pa @ Par.T @ a.ur).T @ Up, a.ur.T @ a.ru)
        return (0.0, None, None, phi, Up, Fp, Hr, Tw, wf, wr, uar), float(tau), bool(d <= self.Lu + self.Lf - 0.002)

    # -- finger curl on regrip frames -------------------------------------------------------------------------------
    def curl_q(self, i, f):
        """Local rotation (xyzw) of finger node i at curl f: rest * exp(f * log(rest^-1 polished))."""
        from fistkit import mat_to_quat, rg
        R = self.b.glb.rest
        Lr = np.linalg.inv(R[self.b.parents[i]]) @ R[i]
        Rr = Lr[:3, :3] / np.linalg.norm(Lr[:3, :3], axis=0)
        Rp = rg.rotation(self.finger_rot[i])
        rv, _ = _log_small(np.block([[Rr.T @ Rp, np.zeros((3, 1))], [np.zeros((1, 3)), np.ones((1, 1))]]))
        a = np.linalg.norm(rv)
        Rf = Rr @ (axis_angle(rv / a, a * f) if a > 1e-9 else np.eye(3))
        return mat_to_quat(Rf)

    def _curl_geom(self):
        if hasattr(self, '_cg'):
            return self._cg
        import grip_polish as gp
        import motion_fix as mf
        from fistkit import Prop, CI
        from support_arm2 import CandSigned
        rc = self.rc
        prop = Prop(rc['curl_search']['prop'])
        exact = CandSigned(prop.rest, prop.faces, None, 0.004)
        tris, _ = gp.hand_samples(self.b, self.side)
        sub = slice(None, None, rc['curl_search'].get('every', 3))
        hl = {}
        for f in rc['curl_search'].get('f', [0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6]):
            Q = mf.Pose(self.b, rc['curl_search'].get('ref_clip', 'Forge_Attack'), [0.0])
            for i in self.finger_rot:
                Q.loc['r'][0, i] = self.curl_q(i, f)
            Q.refresh(0)
            node = self.b.names[rc['curl_search'].get('node', 'Thunder_Maul')]
            mf.place(Q, 0, self.side, Q.W[0, node] @ CI @ self.X0)
            Hw = Q.W[0, self.arm.h]
            wpts = gp.samples_world(self.b, Q.W[0], tris)[sub]
            hl[f] = np.linalg.inv(Hw) @ np.c_[wpts, np.ones(len(wpts))].T
        self._cg = (exact, hl)
        return self._cg

    def swivel_dp(self, P, frames, pre, tau0, tau1):
        span = self.rc.get('swivel_deg', 42) * DEG
        dps = np.arange(-span, span + 1e-9, 3.5 * DEG)
        layers = []
        for j, Hm, phi0, *_ in pre:
            row = []
            for dp in dps:
                st, tau, reach = self.arm_for(P, frames[j], Hm, phi0 + dp)
                wf, wr = st[8], st[9]
                c = (50 * max(0, wf - 58) ** 2 + 50 * max(0, abs(wr) - 40) ** 2 + 0.3 * abs(dp / DEG)
                     + (0 if reach else 1e5))
                row.append((c, tau, st))
            layers.append(row)

        def tc(a, b):
            d = abs((a - b + 180) % 360 - 180)
            return 30 * max(0, d - 42) ** 2
        acc = [r[0] + tc(tau0, r[1]) for r in layers[0]]; back = []
        for li in range(1, len(layers)):
            new = []; bk = []
            for r in layers[li]:
                v = [acc[i] + tc(layers[li - 1][i][1], r[1]) for i in range(len(acc))]
                i = int(np.argmin(v)); new.append(v[i] + r[0]); bk.append(i)
            acc = new; back.append(bk)
        acc = [a + tc(layers[-1][i][1], tau1) for i, a in enumerate(acc)]
        path = [int(np.argmin(acc))]
        for bk in reversed(back):
            path.append(bk[path[-1]])
        path = path[::-1]
        return [layers[li][i][2] for li, i in enumerate(path)]

    def best_swivel(self, P, ti, Hm, phi0):
        """The elbow swivel near phi0 (+-rc['swivel_deg'], 42) that keeps the wrist flexion and roll inside the
        gate's limits on a blend frame (the lifted, turned hand otherwise bent the wrist 74 deg, r6r)."""
        span = self.rc.get('swivel_deg', 42) * DEG
        best = None
        for dp in np.arange(-span, span + 1e-9, 3.5 * DEG):
            st, tau, reach = self.arm_for(P, ti, Hm, phi0 + dp)
            wf, wr = st[8], st[9]
            cost = (50 * max(0, wf - 58) ** 2 + 50 * max(0, abs(wr) - 40) ** 2 + 0.3 * abs(dp / DEG)
                    + (0 if reach else 1e5))
            if best is None or cost < best[0]:
                best = (cost, st)
        return best[1]

    def curl_search(self, M, A, B, nax, u):
        exact, hl = self._curl_geom()
        cs = self.rc['curl_search']
        best = None
        for L in cs.get('lift', [0.0, 0.02, 0.04, 0.06, 0.08, 0.10, 0.12]):
            Lf = np.eye(4); Lf[:3, 3] = nax * L
            G = A @ Lf @ B
            for f, h in hl.items():
                pts = (G @ h).T[:, :3]
                pen = max(0.0, -exact.signed(pts).min()) * 1000
                cost = 1000 * max(0.0, pen - cs.get('ok_mm', 1.0)) + cs.get('w_lift', 0.3) * L * 1000 \
                    + cs.get('w_curl', 8.0) * abs(f - 1.0)
                if best is None or cost < best[0]:
                    best = (cost, f, L, pen)
        return best[1], best[2], best[3]

    # -- grip fit table ---------------------------------------------------------------------------------------------
    def fit_table(self, P, ti):
        import grip_polish as gp
        import motion_fix as mf
        from fistkit import Prop, rg
        from support_arm2 import CandSigned
        fc = self.rc['fit']
        prop = Prop(fc['prop'])
        z = fc.get('zmax', 0.89)
        grip = mf.Grip(prop, {'bounds': [[-0.035, -0.035, -0.61], [0.035, 0.035, z]]}, [0, 0, 0.365])
        exact = CandSigned(prop.rest, prop.faces, None, 0.004)
        b = self.b; side = self.side
        tris, labels = gp.hand_samples(b, side)
        from fistkit import CI
        rc_, rt = fc.get('ref', [P.clip, 0.0])            # as forge/tools/fist_slide.py: the polished fist placed
        Q = mf.Pose(b, rc_, [float(rt)])                   # on the maul by arm IK at a reference pose (the wrist
        for i, q in self.finger_rot.items():               # skin follows the forearm, so the hand must be there)
            Q.loc['r'][0, i] = q
        Q.refresh(0)
        node = b.names[fc.get('node', 'Thunder_Maul')]
        mf.place(Q, 0, side, Q.W[0, node] @ CI @ self.X0)
        Hw = Q.W[0, self.arm.h]
        wpts = gp.samples_world(b, Q.W[0], tris)
        hl = np.linalg.inv(Hw) @ np.c_[wpts, np.ones(len(wpts))].T
        ok = fc.get('ok_mm', 2.5); w = fc.get('w', 20.0)
        tab = {}; worst = {}
        for g, X in enumerate(self.Xs):
            for s in self.s_vals:
                for rho in self.r_vals:
                    T = np.eye(4); T[:3, :3] = axis_angle(self.a, rho); T[:3, 3] = self.c0 - T[:3, :3] @ self.c0 + self.a * s
                    lp = (T @ X @ hl).T[:, :3]
                    sd = exact.signed(lp); gd, _ = grip.gtree.query(lp, workers=-1)
                    gap = max(gd[m].min() for m in labels.values() if m.any()) * 1000
                    pen = max(0.0, -sd.min()) * 1000
                    key = (g, round(float(s), 4), round(float(rho), 4))
                    tab[key] = w * (max(0, gap - ok) ** 2 + max(0, pen - ok) ** 2)
                    worst[key] = (round(gap, 2), round(pen, 2))
        self.fit = tab; self.fit_worst = worst

    # -- states ---------------------------------------------------------------------------------------------------
    def states(self, P, ti, M, s_auth, avoid=None):
        if self.rc.get('fit') and not hasattr(self, 'fit'):
            self.fit_table(P, ti)
        t = float(P.times[ti])
        lo, hi = self.span
        rc = self.rc
        out = []
        for g, X in enumerate(self.Xs):
            self.X = X
            if g == 1 and not (lo - 1e-9 <= t <= hi + 1e-9):
                base = out[:]                              # placeholders: g 1 not allowed here
                out += [(1e12,) + tuple(st[1:-2]) + (1, None) for st in base]
                continue
            av = avoid
            if g == 1 and avoid is not None and rc.get('gap_extra'):
                av = (avoid[0], avoid[1] + rc['gap_extra'])  # the turned-over fist reaches further toward the other
            sts = super().states(P, ti, M, s_auth, av)
            fit = getattr(self, 'fit', None)
            for st in sts:
                s, rho = st[1], st[2]
                Hm = self.hand_target(M, s, rho)
                c0 = st[0] + (fit[(g, round(float(s), 4), round(float(rho), 4))] if fit else 0.0)
                out.append((c0,) + tuple(st[1:]) + (g, Hm))
        self.X = self.X0
        return out

    def solve(self, P, frames, Ms, s_auth, log, avoid=None):
        cfg = self.cfg; rc = self.rc
        wins = rc.get('windows', [])
        self.span = rc.get('span', [min(w[0] for w in wins), max(w[1] for w in wins)] if wins else [1e9, -1e9])
        import pickle, os
        cpath = rc.get('cache')
        if cpath and rc.get('use_cache') and os.path.exists(cpath):
            chosen, fitw = pickle.load(open(cpath, 'rb'))
            assert len(chosen) == len(frames)
            self.fit_worst = fitw
            return self._finish(P, frames, Ms, chosen, log)
        all_states = [self.states(P, ti, Ms[k], s_auth[k], None if avoid is None else avoid[k])
                      for k, ti in enumerate(frames)]
        n = len(all_states[0]); nh = n // 2
        key = np.array([[st[1], st[2], st[3]] for st in all_states[0][:nh]])
        ds = key[:, None, 0] - key[None, :, 0]; dr = (key[:, None, 1] - key[None, :, 1]) / DEG
        dp = (key[:, None, 2] - key[None, :, 2]) / DEG
        common = (cfg.get('t_s', 400) * np.abs(ds) + cfg.get('t_phi', 0.15) * np.abs(dp)
                  + cfg.get('t_s2', 0.0) * (ds * 1000) ** 2 + cfg.get('t_phi2', 0.0) * dp ** 2)
        same = common + cfg.get('t_rho', 0.3) * np.abs(dr) + cfg.get('t_rho2', 0.0) * dr ** 2
        # across a change the turned-over fist at rho' matches the fist at rho when rho' = -rho (the turn about a line
        # perpendicular to the rail inverts rotations about the rail), so rho continuity there is |rho + rho'|
        dx = (key[:, None, 1] + key[None, :, 1]) / DEG
        cross = common + cfg.get('t_rho', 0.3) * np.abs(dx) + cfg.get('t_rho2', 0.0) * dx ** 2 + rc.get('t_g', 50.0)
        del ds, dr, dp, dx, common
        t_g = rc.get('t_g', 50.0); t_wr2 = cfg.get('t_wr2', 0.0)
        un = [np.array([st[0] for st in sts]) for sts in all_states]
        wrs = [np.array([st[9] for st in sts]) for sts in all_states]
        acc = un[0].copy(); acc[nh:] = np.inf                # start in g 0
        back = []
        for k in range(1, len(frames)):
            t = float(P.times[frames[k]])
            # window i allows one change: even windows 0 -> 1, odd windows 1 -> 0 (no back-and-forth)
            win = [i for i, (w0, w1) in enumerate(wins) if w0 - 1e-9 <= t <= w1 + 1e-9]
            can = bool(win); dirn = (win[0] % 2) if win else None
            new = np.empty(n); bk = np.empty(n, int)
            for gt in (0, 1):
                best = None
                for gs in (0, 1):
                    if gs != gt and (not can or gs != dirn):
                        continue
                    src = slice(gs * nh, (gs + 1) * nh); dst = slice(gt * nh, (gt + 1) * nh)
                    if gs == gt:
                        tot = acc[src][:, None] + same
                        if t_wr2:
                            tot = tot + t_wr2 * ((wrs[k - 1][src][:, None] - wrs[k][dst][None, :] + 180) % 360
                                                 - 180) ** 2
                    else:
                        tot = acc[src][:, None] + cross
                    j = np.argmin(tot, axis=0); v = tot[j, np.arange(nh)]
                    if best is None:
                        best = (v, j + gs * nh)
                    else:
                        m = v < best[0]
                        best = (np.where(m, v, best[0]), np.where(m, j + gs * nh, best[1]))
                    del tot
                new[gt * nh:(gt + 1) * nh] = best[0] + un[k][gt * nh:(gt + 1) * nh]
                bk[gt * nh:(gt + 1) * nh] = best[1]
            acc = new; back.append(bk)
        acc[nh:] = np.inf                                    # end in g 0
        path = [int(np.argmin(acc))]
        for j in reversed(back):
            path.append(int(j[path[-1]]))
        path = path[::-1]
        chosen = [list(all_states[k][i]) for k, i in enumerate(path)]
        del all_states
        if cpath:
            pickle.dump((chosen, getattr(self, 'fit_worst', None)), open(cpath, 'wb'))
        return self._finish(P, frames, Ms, chosen, log)

    def _finish(self, P, frames, Ms, chosen, log):
        cfg = self.cfg; rc = self.rc
        chosen = [list(c) for c in chosen]
        gs = [c[-2] for c in chosen]
        fw = getattr(self, 'fit_worst', None)
        if fw:
            vals = [fw[(c[-2], round(float(c[1]), 4), round(float(c[2]), 4))] for c in chosen]
            log['fit_gap_mm_max'] = max(v[0] for v in vals); log['fit_pen_mm_max'] = max(v[1] for v in vals)
        # -- blend every grip change ---------------------------------------------------------------------------
        nb = rc.get('blend', 2); lift = rc.get('lift_m', 0.035); op = rc.get('open', 0.85)
        ex = rc.get('shape', 1.0)
        self.open_w = {}; self.curl = {}; self.regrip_log = []
        changes = [k for k in range(1, len(gs)) if gs[k] != gs[k - 1]]
        for k in changes:
            k0, k1 = k - nb - 1, k + nb                      # last pure frame before, first pure frame after
            if k0 < 0 or k1 >= len(frames):
                raise ValueError(f'regrip at frame {k} too near the clip ends')
            G0 = np.linalg.inv(Ms[k0]) @ chosen[k0][-1]; G1 = np.linalg.inv(Ms[k1]) @ chosen[k1][-1]
            nax, q = self.turn_axis(G0)
            pn = axes(G0) @ self.palm_loc
            pn = pn - (pn @ self.a) * self.a - (pn @ nax) * nax
            pn = unit(pn) if np.linalg.norm(pn) > 1e-6 else pn * 0
            best = None
            for th in (np.pi, -np.pi):
                # haft-relative blend: the turn about the wrist-haft line, then the slide ds along the rail and the
                # roll drho about it that carry the turned fist to G1 (so the hand stays on the haft), then the small
                # hand-local residual E; the lift (palm away from the haft) is added last along the current palm
                F0 = _rot4(nax, th, q) @ G0
                pf, p1 = F0[:3, 3] - self.c0, G1[:3, 3] - self.c0
                ds = (p1 - pf) @ self.a
                rf_ = pf - (pf @ self.a) * self.a; r1_ = p1 - (p1 @ self.a) * self.a
                drho = np.arctan2(np.cross(rf_, r1_) @ self.a, rf_ @ r1_)
                Tz = np.eye(4); Tz[:3, 3] = self.a * ds
                E = np.linalg.inv(Tz @ _rot4(self.a, drho, self.c0) @ F0) @ G1
                rv, tv = _log_small(E)
                trial = []; taus = []
                for j in range(k0 + 1, k1):
                    u = (j - k0) / (k1 - k0)
                    Tu = np.eye(4); Tu[:3, 3] = self.a * ds * u
                    # lift along the turn axis (haft -> wrist: the palm faces the haft along it, so with the fingers
                    # open the hand spins flat on the haft and the lift only clears the palm); a sideways lift or one
                    # that turned with the hand swept the palm into the haft (r1-r5r)
                    Lf = np.eye(4); Lf[:3, 3] = nax * lift * np.sin(np.pi * u) ** ex
                    A = Tu @ _rot4(self.a, drho * u, self.c0); B = _rot4(nax, th * u, q) @ G0 @ _exp_small(rv, tv, u)
                    G = A @ Lf @ B
                    phi = (1 - u) * chosen[k0][3] + u * chosen[k1][3]
                    st, tau, reach = self.arm_for(P, frames[j], Ms[j] @ G, phi)
                    trial.append((j, st, Ms[j] @ G, u, A, B, nax, phi)); taus.append(tau)
                _, tau0, _ = self.arm_for(P, frames[k0], chosen[k0][-1], chosen[k0][3])
                _, tau1, _ = self.arm_for(P, frames[k1], chosen[k1][-1], chosen[k1][3])
                seq = np.array([tau0] + taus + [tau1])
                dstep = (np.diff(seq) + 180) % 360 - 180
                step = np.abs(dstep)
                unw = tau0 + np.r_[0, np.cumsum(dstep)]          # the roll path as the twist rebake will see it
                wraps = bool(np.abs(unw).max() >= 179.0)        # crossing +-180 flips the rebaked twist
                score = (wraps, step.max(), np.abs(seq).max())
                if best is None or score < best[0]:
                    best = (score, th, trial, seq, np.degrees(np.linalg.norm(rv)), np.linalg.norm(tv) * 1000,
                            float(np.degrees(drho)), float(ds * 1000))
            (wraps, smax, amax), th, trial, seq, rdeg, tmm, drho_d, ds_mm = best
            curl_log = []
            if rc.get('curl_search'):
                # forge3: the Forgemaster's claws reach ~30 cm from the wrist, so an open hand cannot turn over near
                # the haft: per blend frame the finger curl f (0 rest, 1 polished fist, > 1 clenched) and the lift
                # along the turn axis are searched for the least depth of the hand in the maul; then the elbow
                # swivels over the blend by a small DP (wrist limits per frame, hand-roll step between frames: a
                # per-frame swivel stepped the twist 44 deg, r6p)
                pre = []
                for j, st, Hm, u, A, B, nax_, phi in trial:
                    f, L, pen = self.curl_search(Ms[j], A, B, nax_, u)
                    Lf = np.eye(4); Lf[:3, 3] = nax_ * L
                    pre.append((j, Ms[j] @ A @ Lf @ B, phi, f, L, pen))
                _, t0_, _ = self.arm_for(P, frames[k0], chosen[k0][-1], chosen[k0][3])
                _, t1_, _ = self.arm_for(P, frames[k1], chosen[k1][-1], chosen[k1][3])
                sts = self.swivel_dp(P, frames, pre, t0_, t1_)
                trial = [(j, st_, Hm_, None, None, None, None, None) for (j, Hm_, *_), st_ in zip(pre, sts)]
                for (j, Hm_, phi_, f, L, pen) in pre:
                    self.curl[frames[j]] = f
                    curl_log.append([round(f, 2), round(L * 1000), round(pen, 1)])
            for j, st, Hm, u, A, B, nax_, phi in trial:
                if not rc.get('curl_search'):
                    self.open_w[frames[j]] = op * np.sin(np.pi * u) ** ex
                c = list(st); c[1] = chosen[j][1]; c[2] = chosen[j][2]
                chosen[j] = c + [chosen[j][-3] if len(chosen[j]) > 13 else 0.0, gs[j], Hm]
            self.regrip_log.append({'t_change': round(float(P.times[frames[k]]), 4),
                                    'blend_t': [round(float(P.times[frames[k0 + 1]]), 4),
                                                round(float(P.times[frames[k1 - 1]]), 4)],
                                    'to_grip': int(gs[k]), 'turn_deg': round(float(np.degrees(th)), 1),
                                    'roll_seq': [round(float(x), 1) for x in seq],
                                    'roll_step_max': round(float(smax), 1), 'wraps': wraps, 'residual_deg': round(float(rdeg), 1),
                                    'residual_mm': round(float(tmm), 1), 'slide_mm': round(ds_mm, 1),
                                    'roll_about_haft_deg': round(drho_d, 1), 'curl_lift_pen': curl_log})
        log.update({'s_mm': [round(c[1] * 1000, 1) for c in chosen][::4],
                    'rho_deg': [round(c[2] / DEG, 1) for c in chosen][::4],
                    'phi_deg': [round(c[3] / DEG, 1) for c in chosen][::4],
                    'grip': ''.join(str(g) for g in gs),
                    'regrips': self.regrip_log, 'flip_shift_mm': round(self.flip_shift_mm, 1),
                    'wrist_flex_max': round(max(c[8] for c in chosen), 1),
                    'wrist_roll_max': round(max(abs(c[9]) for c in chosen), 1),
                    'upper_arm_roll_max': round(max(abs(c[10]) for c in chosen), 1),
                    'unary_max': round(max(c[0] for c in chosen), 2)})
        if self.body_w > 0:
            dd = [c[11] for c in chosen if len(c) > 13]
            log['body_mm_max'] = round(float(max(dd)), 2) if dd else None
            log['body_mm'] = [round(float(c[11]), 1) if len(c) > 13 else None for c in chosen][::4]
        self.cache = {}
        return [tuple(c[:11]) for c in chosen]
