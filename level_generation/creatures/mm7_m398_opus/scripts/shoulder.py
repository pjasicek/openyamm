"""The shoulder ball turns inside an unbroken armhole. solve(R, p, s): per frame the smallest shift of the shoulder joint (metres, world) that keeps the upper arm bone clear of the rolled rim and of the plate, smooth in time; room(R, p, s): what is
left between bone and rim (mm, below 0 = cuts in). As a program: shoulder.py [clip ...] prints room for every clip of work/clips.npz (gate: never under -1 mm)."""
import sys
import motion; from motion import *
import barrel, skel
from scipy.optimize import least_squares
U = skel.U; PN = np.array(PARTS)[part]; S1 = ix['B_Spine1']; RIM = {s: V[PN == 'Rim.arm.' + s].reshape(24, 6, 3).mean(1) / U for s in 'LR'}; TUBE = {s: np.linalg.norm(V[PN == 'Rim.arm.' + s].reshape(24, 6, 3) / U - RIM[s][:, None], axis=2).mean() for s in 'LR'}
FINE = {s: np.stack([np.interp(np.arange(0, 24, .25), np.arange(25), np.r_[RIM[s][:, a], RIM[s][:1, a]]) for a in range(3)], 1) for s in 'LR'}
T_ = np.array([0, .02, .04, .06, .09, .12, .15, .18, .21, .24]); 
def radius():
    """outer radius of the upper arm bone along itself, from the mesh (px)"""
    k = PN == 'Bone.humerus.L'; a, b = Bp[ix['B_L_UpperArm']], Bp[ix['B_L_Forearm']]; d = unit(b - a); q = V[k] - a; t = q @ d; r = np.linalg.norm(q - np.outer(t, d), axis=1); return np.array([np.percentile(r[np.abs(t - x) < .022], 70) for x in T_]) / U
RAD = radius()
def inhole(x, s):
    a = FINE[s][:, 1:]; b = np.roll(a, -1, 0); c = (a[None, :, 1] > x[:, None, 2]) != (b[None, :, 1] > x[:, None, 2]); t = a[None, :, 0] + (x[:, None, 2] - a[None, :, 1]) / np.where(np.abs(b[:, 1] - a[:, 1]) < 1e-9, 1e-9, b[:, 1] - a[:, 1])[None] * (b[None, :, 0] - a[None, :, 0]); return ((c & (x[:, None, 1] < t)).sum(1) % 2) == 1
def local(R, p, s): A = R[:, S1] @ BR[S1].T; f = lambda j: (np.einsum('nji,nj->ni', A, p[:, ix[f'B_{s}_{j}']] - p[:, S1]) + Bp[S1]) / U; return A, f('UpperArm'), f('Forearm')
def dist(o, e, s):
    d = unit(e - o); x = o + np.outer(T_ / U, d); q = np.linalg.norm(x[:, None] - FINE[s][None], axis=2).min(1) - RAD - TUBE[s]; b = barrel.body(x[:, 0], -x[:, 1], np.clip(x[:, 2] - skel.WAIST, -4, 45)); arm = np.where((T_ > .05) & (q > 1.5) & ~inhole(x, s), np.maximum(b - RAD, -9), 9)      # near the hole the rim decides, further out the plate
    return q, arm
def solve(R, p, s, gap=.25, most=4.6):
    A, o, e = local(R, p, s); n = len(R); D = np.zeros((n, 3)); w = np.array([1., 1., 1.]); out = 1 if s == 'L' else -1
    def one(i, c, k):
        def f(d): q, b = dist(o[i] + d, e[i], s); return np.r_[(d - c) * w * k, 6 * np.maximum(gap - q, 0), 4 * np.maximum(gap - b, 0), 5 * max(np.linalg.norm(d) - most, 0), 4 * max(-d[0] * out - .15, 0)]
        return least_squares(f, c + [.02 * out, 0, -.02], diff_step=1e-3, max_nfev=40).x
    for i in range(n): D[i] = one(i, D[i - 1] * .9 if i else np.zeros(3), .5)
    for sig in (1.6, 1.0): S = gaussian_filter1d(D, sig, axis=0, mode='nearest'); D = np.array([one(i, S[i], 1.) for i in range(n)])
    D = gaussian_filter1d(D, .6, axis=0, mode='nearest'); return np.einsum('nij,nj->ni', A, D * U), D
def room(R, p, s): _, o, e = local(R, p, s); return np.array([dist(a, b, s)[0].min() for a, b in zip(o, e)]) * U * 1000
if __name__ == '__main__':
    c = np.load(P / 'work/clips.npz'); bad = 0
    for k in sys.argv[1:] or sorted({x.split('|')[0] for x in c.files} - {'Death', 'Dead'}):
        for s in 'LR': r = room(c[k + '|R'], c[k + '|p'], s); bad += r.min() < -1; print(f"{'FAIL' if r.min() < -1 else 'ok  '} {k:9s} {s} bone to rim mm: least {r.min():6.1f} at f{r.argmin()}, frames under -1: {(r < -1).sum()} of {len(r)}")
    print('SHOULDER', 'FAIL' if bad else 'PASS')
