"""Last step of the robe, Jog and Death only: robe_last.py <out.npz>. Reads work/robe_in/first.npz (clips before the calm robe) and calm.npz (clips.py of today), writes calm.npz with new turns of the cloth joints in Jog, Death and Dead.
Jog: the first robe's swing, only its two slowest waves (the step and the double step), hung half way between the first and the calm robe's mean shape; then feet and floor corrections and the same low waves again, five times, so no correction can twitch.
Death: the finished, collision-free angles smoothed in time, not simulated again: locks all the way, robe until the fall is over (frame 14), front cloth in the fall and when he lands; both end frames stay."""
import contextlib, io, sys; import numpy as np; from scipy.ndimage import gaussian_filter1d; from scipy.spatial.transform import Rotation as Ro
with contextlib.redirect_stdout(io.StringIO()): import clips, cloth
P = clips.P if hasattr(clips, 'P') else cloth.P; G = vars(clips); NM, ix = list(G['NM']), G['ix']; HANG = [i for i, n in enumerate(NM) if n.startswith(cloth.HANG)]; PAR = [int(x) for x in G['g']['parent']]; base = lambda j: ix['B_Spine2' if NM[j].startswith('Lock') else 'B_Pelvis']; quiet = lambda: contextlib.redirect_stdout(io.StringIO())
FIRST, CALM = (dict(np.load(P / f'work/robe_in/{n}.npz')) for n in ('first', 'calm')); rel = lambda R, j: Ro.from_matrix(R[:, base(j)].transpose(0, 2, 1) @ R[:, j])
class Cl:
    """A finished clip whose cloth joints may turn; everything else stays."""
    def __init__(s, name, loop): s.R, s.p, s.loop, s.name = CALM[name + '|R'].copy(), CALM[name + '|p'], loop, name; s.n = len(s.R); s.t = np.arange(s.n) / 30; s.info = ''; s.off = {j: s.R[0, PAR[j]].T @ (s.p[0, j] - s.p[0, PAR[j]]) for j in HANG}
    def pos(s):
        q = s.p.copy()
        for j in sorted(HANG, key=lambda j: NM[j][-1]): q[:, j] = q[:, PAR[j]] + s.R[:, PAR[j]] @ s.off[j]
        return q
    def put(s, j, A): s.R[:, j] = s.R[:, base(j)] @ A.as_matrix()
def waves(A, gain):
    A = A[:-1]; M = A.mean(); f = np.fft.rfft((M.inv() * A).as_rotvec(), axis=0); w = np.zeros(len(f)); w[0] = 1; w[1:1 + len(gain)] = gain; v = np.fft.irfft(f * w[:, None], len(A), axis=0); return M * Ro.from_rotvec(np.r_[v, v[:1]])
def jog():
    c = Cl('Jog', True); one = np.ones(c.n); gain = lambda n: (1, 1) if n[0] == 'L' else (.85, .35) if n[0] == 'F' else (.8, .3) if n[:6] in ('Skirt2', 'Skirt7') else (1.25, .6)
    for j in HANG: a, b = rel(FIRST['Jog|R'], j), rel(CALM['Jog|R'], j); M, E = a[:-1].mean(), b[:-1].mean(); c.put(j, waves(M * Ro.from_rotvec((M.inv() * E).as_rotvec() * .5) * (M.inv() * a), gain(NM[j])))
    for _ in range(5):
        with quiet(): cloth.clear_mesh(c, G, 'Jog', one, 3); cloth.lie(c, G, .004, ('Skirt',), False, (3, 1.2), one)
        c.R[-1] = c.R[0]; [c.put(j, waves(rel(c.R, j), (1, 1))) for j in HANG]
    return c
def smooth(A, sg): q = A.as_quat(); s = np.sign((q[1:] * q[:-1]).sum(1)); s[s == 0] = 1; q[1:] *= np.cumprod(s)[:, None]; k = 30; return Ro.from_quat(gaussian_filter1d(np.r_[2 * q[0] - q[k:0:-1], q, 2 * q[-1] - q[-2:-k - 2:-1]], sg, axis=0)[k:-k])      # odd at both ends: the end poses stay
def death():
    c = Cl('Death', False); f = np.arange(c.n); down = cloth.ss(9, 14, f); own = dict(S=down, F=down * (1 - cloth.ss(30, 38, f)), L=0 * f)      # share of the angles as they were
    for j in HANG: a = rel(c.R, j); b = smooth(a, 2.); c.put(j, b * Ro.from_rotvec((b.inv() * a).as_rotvec() * own[NM[j][0]][:, None]))
    cloth.lie(c, G, -.0045, ('Front',), False, (3, 1.), cloth.ss(0, .10, c.t) * cloth.ss(2.4, 2.2, c.t)); last = CALM['Death|R'][-1]; assert np.abs(c.R[-1] - last).max() < 1e-6; c.R[-1] = last; return c
if __name__ == '__main__':
    out = dict(CALM)
    for c in (jog(), death()): assert np.array_equal(np.delete(c.R, HANG, 1), np.delete(CALM[c.name + '|R'], HANG, 1)); out[c.name + '|R'], out[c.name + '|p'] = c.R, c.pos()
    out['Death|p'][-1] = CALM['Death|p'][-1]; assert np.array_equal(out['Death|R'][-1], out['Dead|R'][0]); np.savez_compressed(sys.argv[1], **out); print('WROTE', sys.argv[1])
