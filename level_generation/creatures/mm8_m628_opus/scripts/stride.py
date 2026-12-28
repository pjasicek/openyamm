"""Feet of a gait from planted contacts: the heel point is fixed on the ground while the toes come down, then heel and ball, then the toe joint while the heel rises (the toe bone stays flat), all at the travel of the row's stride; between toe-off and heel strike the donor's own swing, bent so that place and speed meet at both ends.
feet(...) -> ankle (N,3), foot rotation, toe rotation, contact (N,) as 0 air, 1 heel, 2 flat, 3 toe."""
from motion import *
from scipy.interpolate import CubicHermiteSpline
def turn(yaw, pit): return Ro.from_euler('xz', np.stack([-np.radians(pit), np.broadcast_to(np.radians(yaw), np.shape(pit))], -1)).as_matrix()       # pit: toes up +
def feet(s, N, stride, strike, D, y0, x0, yaw, donor, pits, heel=.066, down=.2, rise=.5, swing=-62, liftk=1., keys=None, clear=0., sole=dict(L=.111, R=.112)):
    """strike: frame of the heel strike, D: frames on the ground, y0: ankle at the strike (forward negative), pits: pitch at strike and toe-off, down/rise: shares of D when the toes are down, when the heel starts to rise. donor: his ankle path (N,3), closed."""
    a, t = ix[f'B_{s}_Foot'], ix[f'B_{s}_Toe0']; n = N - 1; v = stride / n; z0 = sole[s]; TJ = Bp[t] - Bp[a]; H = np.array([0, heel, -z0]); M0 = turn(yaw, np.zeros(1))[0]; vv = np.array([0, v, 0])
    pit = lambda u: np.where(u < down * D, pits[0] * (1 - ss(0, down * D, u)), pits[1] * np.clip((u - rise * D) / (D - rise * D), 0, 1) ** 1.7)
    A0 = np.array([x0, 0, z0]); A0[1] = 0; hw = A0 + M0 @ H; tw = A0 + M0 @ TJ                                # planted places of heel and toe joint with the flat foot at the origin
    def stance(u):                                         # u: frames since the strike (array) -> ankle in the body's frame
        q = pit(u); M = turn(yaw, q); up = q > 0; return np.where(up[:, None], hw - np.einsum('nab,b->na', M, H), tw - np.einsum('nab,b->na', M, TJ)) + u[:, None] * vv, q
    off = y0 - stance(np.array([0.]))[0][0, 1]; e = 1e-3; g_ = lambda u: stance(np.atleast_1d(np.asarray(u, float)))[0] + [0, off, 0]
    f = np.arange(N, dtype=float); u = (f - strike) % n; on = u <= D; S = n - D; A = np.zeros((N, 3)); Q = np.zeros(N); T = np.zeros(N); A[on] = g_(u[on]); Q[on] = pit(u[on]); T[on] = np.maximum(Q[on], 0)
    dq = lambda x: (pit(np.array([x + e])) - pit(np.array([x - e])))[0] / (2 * e); w = (u - D) / S; m = ~on; cs = CubicSplineP(donor); td = strike + D; ts = strike + n
    p0, p1 = g_(D)[0], g_(0)[0]; v0 = (g_(D) - g_(D - e))[0] / e; v1 = (g_(e) - g_(0))[0] / e; d0, d1 = cs(td), cs(ts); w0, w1 = cs(td, 1), cs(ts, 1); k = np.array([1, 1, liftk]); o = CubicHermiteSpline([0, S], np.stack([p0 - d0 * k, p1 - d1 * k]), np.stack([v0 - w0 * k, v1 - w1 * k])); A[m] = cs((strike + u[m])) * k + o(u[m] - D)
    if keys:                                               # swing drawn by hand: (share of the swing, y, z); sideways stays the donor's
        kt = np.array([0] + [x[0] for x in keys] + [1.]) * S; from scipy.interpolate import CubicSpline; yz = CubicSpline(kt, np.array([p0[1:]] + [x[1:] for x in keys] + [p1[1:]]), bc_type=((1, v0[1:]), (1, v1[1:]))); A[m, 1:] = yz(u[m] - D)
    A[m, 2] += clear * ss(0, .16, w[m]) * (1 - ss(.30, .75, w[m]))          # toe tip off the ground as soon as it lets go
    qa, qb = pits[1], pits[0]; h = CubicHermiteSpline([0, .30 * S, .72 * S, S], [qa, swing, -14, qb], [dq(D - 2 * e), 0, -(swing - qb) / S * 1.25, 0]); Q[m] = h(u[m] - D); T[m] = Q[m] * ss(0, .45 * S, u[m] - D); T[m] = np.where(Q[m] > 0, Q[m], T[m])
    A[-1], Q[-1], T[-1] = A[0], Q[0], T[0]; c = np.where(~on, 0, np.where(u < down * D, 1, np.where(u <= rise * D, 2, 3))); return A, turn(yaw, Q) @ BR[a], turn(yaw, T) @ BR[t], c
class CubicSplineP:
    def __init__(self, y): from scipy.interpolate import CubicSpline; self.n = len(y) - 1; y = y.copy(); y[-1] = y[0]; self.c = CubicSpline(np.arange(len(y)), y, bc_type='periodic')
    def __call__(self, t, d=0): return self.c(np.asarray(t, float) % self.n, d)
def close(R, root):                                        # last frame = first frame: what the donor lacks is spread over the whole cycle
    n = len(R); u = np.linspace(0, 1, n); root = root + u[:, None] * (root[0] - root[-1])
    for j in range(NJ): q = Ro.from_matrix(R[:, j]); R[:, j] = (Ro.from_rotvec(u[:, None] * (q[0] * q[-1].inv()).as_rotvec()) * q).as_matrix()
    R[-1] = R[0]; return R, root
