"""Step 6c: the scimitar in her right hand and the free left arm. Bodies and legs come from legs.npz; the right arm is solved on the sword's path (middle of the grip G, blade direction D, where the
edge looks E), the left one on the path of its wrist. Native frames: carried low beside the hip with the blade across the front; the attack spreads both arms, takes the sword overhead while the right
knee comes up, and cuts straight down in front of her as the right foot lands. python solve.py [clip,..] -> work/clips.npz"""
import sys
from scipy.interpolate import PchipInterpolator
from motion import *
c = dict(np.load(P / 'work/legs.npz')); I = lambda n: IX['B_' + n]
def keys(t, ks, sig=1.2):
    o = PchipInterpolator([k[0] for k in ks], np.array([k[1] for k in ks], float))(np.clip(t, ks[0][0], ks[-1][0])); n = 8; q = np.concatenate([2 * o[:1] - o[n:0:-1], o, 2 * o[-1:] - o[-2:-n - 2:-1]]); return gaussian_filter1d(q, sig, axis=0)[n:-n]      # turned over at the ends, so that the first and last pose stay exact
def clip(k): return c[k + '|t'].copy(), c[k + '|R'].copy(), c[k + '|p'][:, 0].copy()
def soften(R, js, w, to=None):
    """Turns of joints js taken back towards their first frame (or upright bind) by w, everything above rides on."""
    L = {j: np.einsum('nji,njk->nik', R[:, PA[j]], R[:, j]) for j in range(1, len(N))}
    for n in js: j = I(n); a = np.repeat((L[j][:1] if to is None else to[None]), len(R), 0); L[j] = slerp(L[j], a, np.full(len(R), w))
    for j in range(1, len(N)): R[:, j] = R[:, PA[j]] @ L[j]
G0, D0, E0 = np.array([-.135, -.075, -.470]), np.array([.87, -.42, .20]), np.array([.20, -.30, -.9])      # carried: middle of the grip from the right shoulder, blade, edge
W0 = np.array([.105, -.055, -.405])                        # the left wrist from its shoulder
FIST = 1.0                                                 # how far the empty hand is closed
def relax(s, S, Rc, W, loop, off=.30):
    """Elbow swivel with the least twist in the shoulder, opened a little outwards."""
    ps = np.linspace(-np.pi, np.pi, 73)[:-1]; n = len(S); e = lambda x: np.broadcast_to(x[:, None], (n, 72, *x.shape[1:])); a = arm(s, e(S), e(Rc), e(W), np.broadcast_to(np.eye(3), (n, 72, 3, 3)), np.tile(ps, (n, 1)))[3]; p = np.unwrap(ps[np.abs(a['tu'] - (off if s == 'L' else -off)).argmin(1)]); m = 'wrap' if loop else 'nearest'; q = gaussian_filter1d(p[:-1] if loop else p, 2, mode=m); return np.r_[q, q[0]] if loop else q
def left(k, t, R, X, dW, loop=False, w=FIST, roll=.45, tuck=1.):
    """The free arm: wrist path from the shoulder (n,3), the elbow swivels with the least twist, the hand lies in line with the forearm."""
    q = SD['L']; S = X[:, I('L_UpperArm')]; r = np.linalg.norm(dW, axis=1, keepdims=True); dW = dW * np.minimum(1, (q['l1'] + q['l2']) * .975 / r); W = S + dW; Rc = R[:, I('L_Clavicle')]; psi = relax('L', S, Rc, W, loop) * tuck; Rf = arm('L', S, Rc, W, np.repeat(np.eye(3)[None], len(t), 0), psi)[1]; Rh = Rf @ rv(np.repeat((-roll * q['f'])[None], len(t), 0)); a = put('L', S, Rc, W, Rh, psi, R); fingers('L', R, w); REP.append((k, a, 'L')); return a
OUT, REP, PIN = {}, [], {}
def finish(k, t, R, root, G, D): loose(R); X = fk(R, root); OUT.update({k + '|t': t, k + '|R': R, k + '|p': X, k + '|G': G, k + '|D': D})
def settle(R, n=6):
    """The free arm leaves and reaches the standing pose exactly."""
    L = lambda Q: {j: np.einsum('nji,njk->nik', Q[:, PA[j]], Q[:, j]) for j in js}; js = [IX['B_L_UpperArm']] + KIDS[IX['B_L_UpperArm']]; js = sorted(js); a, b = L(R), L(OUT['stand|R'][:1]); f = np.arange(len(R)); w = np.maximum(1 - ss(0, n, f), ss(len(R) - 1 - n, len(R) - 1, f))
    for j in js: R[:, j] = R[:, PA[j]] @ slerp(a[j], np.repeat(b[j], len(R), 0), w)
def right(k, G, D, E, R, X, loop=False, w=1., **kw):
    D = nrm(D); E = nrm(E - D * (E * D).sum(1, keepdims=True)); a = hold('R', G, D, R, X, loop, sign=-1, pin=None if loop or k == 'stand' else pin(), edge=(E, np.broadcast_to(np.asarray(w, float), len(G))), **kw); fingers('R', R, 1.); REP.append((k, a, 'R')); a['E_'] = E; return a
def rest_path(t, X): o = lambda v: np.repeat(np.asarray(v)[None], len(t), 0); return X[:, I('R_UpperArm')] + G0, o(D0), o(E0)
def pin():
    if 'R' not in PIN: t, R, root = clip('stand'); X = fk(R, root); PIN['R'] = right('stand', *rest_path(t, X), R, X)['pin']; REP.pop()
    return PIN['R']
def standing(): t, R, root = clip('stand'); X = fk(R, root); G, D, E = rest_path(t, X); right('stand', G, D, E, R, X); left('stand', t, R, X, np.repeat(W0[None], len(t), 0)); finish('stand', t, R, root, G, D)
def gait(k, g, d, e, ds, amp, wl, bend=0., back=1., tuck=1.):
    """g: hand from the shoulder, swinging by ds with the left foot; amp: the left arm's swing about wl; the arms go against the legs, back: how much of the swing it
    makes behind her (the scabbard's end is there)."""
    t, R, root = clip(k); X = fk(R, root); s = X[:, I('L_Foot'), 1] - X[:, I('R_Foot'), 1]; s = gaussian_filter1d(s[:-1], 1.5, mode='wrap'); s = np.r_[s, s[0]]; s /= np.abs(s).max()      # +1: right foot in front, then the left arm is in front
    o = lambda v: np.repeat(np.asarray(v, float)[None], len(t), 0); u = s[:, None]; G = X[:, I('R_UpperArm')] + o(g) + (-u) * np.array(ds); D = o(d) + (-u) * np.array([.0, -.02, .10]); right(k, G, D, o(e), R, X, True)
    dW = o(wl) + np.where(u > 0, u, back * u) * np.array([-.035, -amp, .0]); dW[:, 2] += (amp * .30 + bend) * np.maximum(u[:, 0] * .5 + .5, 0) ** 2 + .03 * np.maximum(-u[:, 0], 0) ** 2; left(k, t, R, X, dW, True, tuck=tuck); finish(k, t, R, root, G, D)
ATT = dict(t=[.15, .30, .47, .64, .77, .87, .99, 1.20],    # middle of the grip from the chest joint, blade, edge, left wrist from its shoulder
           G=[(-.42, -.10, -.26), (-.40, -.10, .16), (-.15, -.08, .47), (-.10, -.33, .38), (-.055, -.47, .06), (-.02, -.44, -.22), (-.02, -.33, -.38), (-.22, -.24, -.38)],
           D=[(.10, -.92, .30), (-.05, -.10, 1.), (.12, .93, .30), (.04, .05, 1.), (.02, -.78, .62), (.04, -.99, .02), (.10, -.97, -.12), (.55, -.80, .05)],
           E=[(-.3, -.4, -.9), (-.3, -.95, .0), (.0, -.25, .97), (.0, -1., .05), (.0, -.62, -.78), (.0, .15, -1.), (.0, .5, -.85), (.05, -.1, -1.)],
           L=[(.32, -.08, -.26), (.38, -.12, .10), (.20, -.30, .22), (.20, -.34, .02), (.27, -.08, -.28), (.28, .10, -.30), (.24, .10, -.33), (.15, -.02, -.39)], lean=.25, w=[0., .3, .6, 1., 1., 1., .6, .3])
if (P / 'scripts/attack_keys.json').exists(): import json; ATT.update(json.loads((P / 'scripts/attack_keys.json').read_text()))
def attack(A=None, quick=False):
    A = A or ATT; t, R, root = clip('attack'); T = t[-1]; soften(R, ['Spine', 'Spine1', 'Spine2'], A['lean']); X = fk(R, root); gaze(R, X, 10.); ch = X[:, I('Spine2')]; Ga, Da, Ea = rest_path(t, X); g0 = Ga - ch
    k = lambda v, a, b: keys(t, [(0, a), (.03, a), *zip(A['t'], v), (T - .03, b), (T, b)]); G = ch + k(A['G'], g0[0], g0[-1]); D = nrm(k(A['D'], D0, D0)); E = k(A['E'], E0, E0); we = keys(t, [(0, (1,)), *[(a, (b,)) for a, b in zip(A['t'], A['w'])], (T, (1,))])[:, 0]
    up = keys(t, [(0, (0,)), (.15, (.2,)), (.32, (.6,)), (.47, (1,)), (.64, (.8,)), (.80, (.35,)), (1.0, (.3,)), (T, (0,))])[:, 0]; shrug('R', R, X, up, 4., 20.); ul = keys(t, [(0, (0,)), (.30, (.6,)), (.47, (.5,)), (.70, (0,)), (T, (0,))])[:, 0]; shrug('L', R, X, ul, 4., 14.)
    al = right('attack', G, D, E, R, X, w=we * .8 + .2)
    if quick: return al, t, G, D, R, X
    left('attack', t, R, X, k(A['L'], W0, W0), tuck=1 - .5 * ss(.1, .3, t) * ss(1.45, 1.1, t), w=keys(t, [(0, (FIST,)), (.3, (.9,)), (.77, (1.,)), (T, (FIST,))])[:, 0]); settle(R); finish('attack', t, R, root, G, D)
def oneshot(k, ks, shr=None):
    """ks: (seconds, change of the hand, blade, edge, change of the left wrist)."""
    t, R, root = clip(k); X = fk(R, root); T = t[-1]; Ga, Da, Ea = rest_path(t, X); z = (0, 0, 0); q = lambda i, a: keys(t, [(0, a), (.03, a), *[(x[0], x[i]) for x in ks], (T - .03, a), (T, a)])
    G = Ga + q(1, z); D = nrm(q(2, D0)); right(k, G, D, q(3, E0), R, X); left(k, t, R, X, W0 + q(4, z)); settle(R); finish(k, t, R, root, G, D)
JOB = dict(stand=standing, walk=lambda: gait('walk', (-.125, -.085, -.462), (.42, -.90, .22), (.1, -.2, -1.), (.0, -.05, .008), .17, (.145, -.070, -.420), back=.7), run=lambda: gait('run', (-.130, -.150, -.395), (.35, -.86, .42), (.1, -.35, -1.), (.0, -.07, .02), .18, (.10, -.24, -.22), .06, .8, .55), sprint=lambda: gait('sprint', (-.130, -.150, -.385), (.32, -.86, .45), (.1, -.35, -1.), (.0, -.08, .02), .18, (.10, -.24, -.28), .07, .8, .55), attack=attack,
           hit=lambda: oneshot('hit', [(.16, (-.10, -.02, .13), (.35, -.70, .62), (.3, -.8, -.6), (.14, -.06, .12)), (.32, (-.12, -.02, .16), (.25, -.65, .72), (.3, -.8, -.6), (.15, -.05, .10))]),
           fidget=lambda: oneshot('fidget', [(.55, (-.02, -.05, .02), (.30, -.88, .38), (.1, -.4, -1.), (.0, -.06, .02)), (1.05, (-.02, -.12, .13), (-.05, -.36, .93), (.1, -.93, -.36), (-.03, -.12, .10)), (1.75, (-.01, -.13, .15), (-.02, -.30, .95), (.95, -.25, .0), (-.04, -.13, .12)), (2.35, (-.02, -.08, .06), (.35, -.82, .45), (.2, -.5, -.9), (.0, -.05, .03))]))
if __name__ == '__main__':
    want = sys.argv[1].split(',') if len(sys.argv) > 1 else list(JOB)
    if (P / 'work/clips.npz').exists(): OUT.update(dict(np.load(P / 'work/clips.npz')))
    for k in want: JOB[k]()
    [report(k, a, s) for k, a, s in REP]; save('clips', OUT)
