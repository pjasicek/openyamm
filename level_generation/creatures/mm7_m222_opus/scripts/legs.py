"""Step 6b2: legs. Resamples the donor clips to their final seconds, brings every one-shot out of and back into the standing pose, and plants the feet on real footprints (plant.py):
no sliding, no foot in the floor, stance as on the sprite. work/base_clips.npz -> work/legs.npz. The arms come afterwards (solve.py)."""
from motion import *
import plant
B = dict(np.load(P / 'work/base_clips.npz'))
class Pl(plant.Planter):
    def __init__(s):
        W = r_['W']; s.N = N; s.ix = IX; s.Bp, s.par = H, PA; s.BR = np.repeat(np.eye(3)[None], len(N), 0); s.fk = fk; s.log = {}; s.V, s.W = r_['V'], W; s.sole = {k: (W[:, IX[f'B_{k}_Foot']] + W[:, IX[f'B_{k}_Toe0']] > .9) & (s.V[:, 2] < .05) for k in 'LR'}; s.heel = max(s.V[s.sole['L'], 1].max() - .012, .03)
    def hinge(s, R, k): return R[:, s.ix[f'B_{k}_Thigh']][:, :, 0]
PL = Pl(); print('heel at', round(PL.heel, 3), 'ball at', H[IX['B_L_Toe0']].round(3))
def local(R): L = R.copy(); [L.__setitem__((slice(None), j), np.einsum('nji,njk->nik', R[:, PA[j]], R[:, j])) for j in range(1, len(N))]; return L
def world(L): R = L.copy(); [R.__setitem__((slice(None), j), R[:, PA[j]] @ L[:, j]) for j in range(1, len(N))]; return R
def sample(k, T, n, loop=False, warp=None):
    """n frames over T seconds; warp: (new share of time, donor share) pairs."""
    t, R, root = B[k + '|t'], B[k + '|R'], B[k + '|p'][:, 0]; u = np.linspace(0, 1, n); u = np.interp(u, *np.array(warp).T) if warp else u; q = u * t[-1]; from scipy.spatial.transform import Slerp; L = local(R); O = np.stack([Slerp(t, Ro.from_matrix(L[:, j]))(np.clip(q, t[0], t[-1])).as_matrix() for j in range(len(N))], 1); rt = np.stack([np.interp(q, t, root[:, a]) for a in range(3)], 1)
    if loop: O[-1], rt[-1] = O[0], rt[0]
    return np.linspace(0, T, n), O, rt
FEET = {'L': (.120, -.150, np.radians(10)), 'R': (-.128, .110, np.radians(-14))}      # standing footprints: ball of the foot (x, y) and direction; as on the sprite the left foot in front, so the attack steps through with the right
def smooth(L, rt, sig, loop):
    if not sig: return L, rt
    m = 'wrap' if loop else 'nearest'; q = Ro.from_matrix(L.reshape(-1, 3, 3)).as_quat().reshape(*L.shape[:2], 4); q *= np.sign((q * q[:1]).sum(-1, keepdims=True)); q = gaussian_filter1d(q[:-1] if loop else q, sig, axis=0, mode=m); r = gaussian_filter1d(rt[:-1] if loop else rt, sig, axis=0, mode=m)
    if loop: q, r = np.concatenate([q, q[:1]]), np.concatenate([r, r[:1]])
    return Ro.from_quat(q.reshape(-1, 4)).as_matrix().reshape(*q.shape[:2], 3, 3), r
OUT = {}
KNEE = dict(L=-3., R=-3.)                                   # on standing feet the knees point where the feet point, a little further in
def put(k, t, L, rt, plan, **kw):
    R, rt = PL.apply(k, world(L), rt, plan, **kw); OUT.update({k + '|t': t, k + '|R': R, k + '|p': fk(R, rt)})
def stand_pose(): return S_[1][0], S_[2][0]
def ends(L, rt, t, a, b):
    """Out of and back into the standing pose within a and b seconds."""
    L0, r0 = stand_pose(); T = t[-1]; w = ss(0, a, t) * ss(0, b, T - t); return np.stack([slerp(np.repeat(L0[j][None], len(t), 0), L[:, j], w) for j in range(len(N))], 1), r0 + (rt - r0) * w[:, None]
def flat_feet(L):
    """The donor stands flat in his first frame, so there the foot is level here too (another rig has another rest angle at the ankle)."""
    R = world(L)
    for s in 'LR':
        i, j = IX[f'B_{s}_Foot'], IX[f'B_{s}_Toe0']; q = R[0, i]; f = q @ [0, -1., 0]; yaw = np.arctan2(f[0], -f[1]); fix = q.T @ rv(np.array([[0, 0, yaw]]))[0]; R[:, i] = R[:, i] @ fix; R[:, j] = R[:, i]
    return local(R)
def one(k, T, n, a, b, plan=None, warp=None, sig=.6, sink=0.):
    t, L, rt = sample(k, T, n, warp=warp); L = flat_feet(L) if k == 'attack' else L; L, rt = smooth(L, rt, sig, False); L, rt = ends(L, rt, t, a, b); rt[:, 2] -= sink * np.sin(np.pi * t / T) ** 2; put(k, t, L, rt, plan or {s: [(0, n - 1, FEET[s])] for s in 'LR'}, knee=KNEE); return t
S_ = sample('stand', 3.0, 91); L_, r_t = smooth(S_[1], S_[2], 1.5, False); br = np.sin(2 * np.pi * S_[0] / 3.0)      # the donor hardly breathes: chest and shoulders rise by a degree or so
L0 = np.repeat(L_[:1], 91, 0); rot0 = lambda a: rv(np.outer(np.radians(a) * br, [1., 0, 0]))
for n_, a_ in (('Spine1', .7), ('Spine2', 1.0), ('Neck', -1.1)): L0[:, IX['B_' + n_]] = L0[:, IX['B_' + n_]] @ rot0(-a_)
r0 = np.repeat(r_t[:1], 91, 0); r0[:, 0] = np.mean([FEET['L'][0], FEET['R'][0]]); r0[:, 1] = np.mean([FEET['L'][1], FEET['R'][1]]) + .075; r0[:, 2] += .026 + .003 * br - .003; S_ = (S_[0], L0, r0); put('stand', S_[0], L0, r0.copy(), {s: [(0, 90, FEET[s])] for s in 'LR'}, knee=KNEE)
def keep(x, share):
    """x over one loop (last frame = first): its mean plus the given share of each harmonic, so the loop closes and nothing jerks."""
    f = np.fft.rfft(x[:-1], axis=0); q = np.zeros(len(f)); q[0] = 1; q[1:1 + len(share)] = share; y = np.fft.irfft(f * q.reshape(-1, *[1] * (x.ndim - 1)), len(x) - 1, axis=0); return np.concatenate([y, y[:1]])
def calm(L, rt, trunk, head, swing, up, side, sway=0.):
    """A steady head and chest (opus_wave/HEAD_BOB.md): of every trunk joint's turn away from its mean only the shares (nod, tilt, turn) stay, of the spine's sideways swing `swing`, of the pelvis' travel up and side."""
    R = world(L); L = L.copy(); chain = ['B_Spine', 'B_Spine1', 'B_Spine2', 'B_Neck', 'B_Head']
    for a, n in enumerate(chain):
        j = IX[n]; M = Ro.from_matrix(R[:-1, j]).mean(); v = (Ro.from_matrix(R[:, j]) * M.inv()).as_rotvec(); m = M.as_matrix(); e0 = Ro.from_matrix(m).as_rotvec(); W_ = (Ro.from_rotvec(keep(v, (1,) * 4) * (head if a > 2 else trunk)) * M).as_matrix()
        if a < 4:                                          # the bone keeps only a share of its sideways swing, and no lean to one side
            ax = nrm(H[IX[chain[a + 1]]] - H[j]); d = np.einsum('nij,j->ni', W_, ax); x = keep(d[:, 0] - d[:-1, 0].mean(), (swing,) * 4); e = d.copy(); e[:, 1:] *= np.sqrt((1 - x ** 2) / (1 - d[:, 0] ** 2))[:, None]; e[:, 0] = x; W_ = np.array([between(p, q) for p, q in zip(d, e)]) @ W_
        R[:, j] = W_
    Lw = local(R); [L.__setitem__((slice(None), IX[n]), Lw[:, IX[n]]) for n in chain]; rt = rt.copy()
    for a, sh in ((0, side), (2, up)): rt[:, a] = keep(rt[:, a], sh)
    rt[:, 0] += sway * np.cos(2 * np.pi * (np.linspace(0, 1, len(rt)) - .575))      # the hips go over the standing leg
    return L, rt
CALM = dict(walk=dict(trunk=(.6, .3, .8), head=(.35, .2, .35), swing=.65, up=(.4, .42, .3), side=(.5, .4, .2), sway=.010), run=dict(trunk=(.6, .3, .8), head=(.4, .2, .35), swing=.30, up=(.4, 1, .4), side=(.5, .4, .2)))
def gait(k, T, n, stride, plan, x, sig=.8, yaw=(6, -6), lift=0., bob=1.):
    t, L, rt = sample(k, T, n, loop=True); L, rt = smooth(L, rt, sig, True); rt[:, 2] = rt[:-1, 2].mean() + bob * (rt[:, 2] - rt[:-1, 2].mean()) + lift; L, rt = calm(L, rt, **CALM[k]) if k in CALM else (L, rt); sp = stride / (n - 1); pl = {}
    for i, s in enumerate('LR'): a, b, y0 = plan[s]; pl[s] = [(round(a * (n - 1)), round(b * (n - 1)), ((x, -x)[i], y0, np.radians(yaw[i])))]
    put(k, t, L, rt, pl, speed=sp); print(k, 'cycle', T, 'stride', stride, 'm, speed', round(stride / T, 2), 'm/s; on the ground', [round((b - a) , 2) for a, b, _ in plan.values()])
def drive(t, rt, ks):
    """The attack's own way of the hips: (seconds, forward, up) against the standing pose."""
    from scipy.interpolate import PchipInterpolator as PI
    a = np.array(ks, float); q = PI(a[:, 0], a[:, 1:])(np.clip(t, 0, a[-1, 0])); q = gaussian_filter1d(q, 1.0, axis=0, mode='nearest'); o = np.repeat(stand_pose()[1][None], len(t), 0); o[:, 1] -= q[:, 0]; o[:, 2] += q[:, 1]; return o
AT = dict(T=1.5, n=46, up=7, down=21, back=(30, 42), step=(-.105, -.56), h=.27, warp=[(0, 0), (.20, .20), (.34, .34), (.51, .47), (.63, .58), (1, 1)], hips=[(0, 0, 0), (.22, -.03, -.015), (.45, .02, .0), (.62, .15, -.02), (.77, .30, -.10), (.95, .34, -.17), (1.12, .24, -.12), (1.40, .0, .0), (1.5, 0, 0)])
if __name__ == '__main__':
    # A walks at 2.3 m/s, B and C at 2.5 to 2.7; the chase is about twice as fast: strides to suit
    gait('walk', .74, 25, 1.62, {'L': (.77, 1.31, -.42), 'R': (.27, .81, -.42)}, .070, bob=.8, lift=-.012)
    gait('run', .62, 22, 3.00, {'L': (.33, .54, -.33), 'R': (.83, 1.04, -.33)}, .058, sig=1.0, lift=.010, bob=.45)
    gait('sprint', .56, 21, 3.70, {'L': (.35, .50, -.28), 'R': (.85, 1.00, -.28)}, .055, sig=1.7, lift=0., bob=.45)
    one('hit', .80, 25, .10, .35); one('fidget', 3.2, 97, .3, .6)
    n = AT['n']; t, L, rt = sample('attack', AT['T'], n, warp=AT['warp']); L = flat_feet(L); L, rt = smooth(L, rt, .8, False); L, rt = ends(L, rt, t, .12, .35); rt = drive(t, rt, AT['hips'])
    put('attack', t, L, rt, {'L': [(0, n - 1, FEET['L'])], 'R': [(0, AT['up'], FEET['R'], AT['h']), (AT['down'], AT['back'][0], (*AT['step'], np.radians(-6)), .08), (AT['back'][1], n - 1, FEET['R'])]}, knee=KNEE)
    t, L, rt = sample('death', 1.6, 49); w = ss(0, .20, t); L0_, r0_ = local(OUT['stand|R'][:1])[0], OUT['stand|p'][0, 0]; L = np.stack([slerp(np.repeat(L0_[j][None], 49, 0), L[:, j], w) for j in range(len(N))], 1); rt = r0_ + (rt - r0_) * w[:, None]; R = world(L); OUT.update({'death|t': t, 'death|R': R, 'death|p': fk(R, rt)})
    print({k: v for k, v in PL.log.items() if 'mm' in str(k)}); save('legs', OUT)
