"""What rides on the moving arms: elbow plates and the two shoulder plates (from ../mm8_m656_opus, without its skirt and scabbard)."""
from motion import *
fr = lambda R, j: R[:, j] @ BR[j].T
def smooth_t(x, sig, loop, up=0):
    """x (n,...): optional widening of peaks, then a low pass; a loop's last frame equals its first."""
    from scipy.ndimage import maximum_filter1d
    y = x[:-1] if loop else x; m = 'wrap' if loop else 'nearest'
    if up: y = maximum_filter1d(y, up, axis=0, mode=m)
    y = gaussian_filter1d(y, sig, axis=0, mode=m); return np.concatenate([y, y[:1]]) if loop else y
def elbows(R):
    for s in 'LR': i = ix[f'B_{s}_Elbow']; R[:, i] = slerpR(fr(R, ix[f'B_{s}_UpperArm']), fr(R, ix[f'B_{s}_Forearm']), np.full(len(R), .5)) @ BR[i]
PAUL = dict(L=(1.03, .03), R=(.96, .35))                     # share of the arm's lift, and the lift (radians) from which the plate begins to follow
def plates(R, loop):
    """The shoulder plate takes a share of the arm's lift, none of its roll; less inwards, where the head is."""
    for s, k in (('L', 1), ('R', -1)):
        u = ix[f'B_{s}_UpperArm']; q = fr(R, ix[f'B_{s}_Clavicle']); a = np.einsum('nji,nj->ni', q, -R[:, u][:, :, 0]); d0 = -BR[u][:, 0]; w = np.array([Ro.from_matrix(minrot(d0, x)).as_rotvec() for x in a]); l = np.linalg.norm(w, axis=1, keepdims=True); sh, l0 = PAUL[s]; e = .10 * np.logaddexp(0, (l - l0) / .10); q_ = 2.4 if s == 'L' else .80; w = w / np.maximum(l, 1e-9) * sh * q_ * np.tanh(e / q_)
        w[:, 1] = np.where(-w[:, 1] * k > 0, w[:, 1] * (1. if s == 'L' else .55), w[:, 1]); R[:, ix[f'B_{s}_Pauldron']] = q @ rv(smooth_t(w, .8, loop)) @ BR[ix[f'B_{s}_Pauldron']]
