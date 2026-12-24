"""Step 6c: the spear in his hands. Bodies and legs come from legs.npz; the arms are solved on the spear's path (native frames: carried in the left hand, point down behind him, butt up in front;
the attack takes it round his right side into both hands and thrusts forward and down with the right foot stepping). python solve.py [clip,..] -> work/clips.npz"""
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
def carry(t, R, X, y, th, out=.115, loop=False, drop=.985):
    """Left hand low beside the hip, y: forward (+) swing of the hand in m, th: how far the point hangs below the horizontal (degrees)."""
    q = SD['L']; S = X[:, I('L_UpperArm')]; l = (q['l1'] + q['l2']) * drop; G = S + np.stack([np.full(len(t), out), -y - .02, -np.sqrt(np.maximum(l ** 2 - out ** 2 - y ** 2, .01)) - .045], 1); a = np.radians(th); D = np.stack([np.full(len(t), .10), np.cos(a), -np.sin(a)], 1); return G, nrm(D)
def relax(s, S, Rc, W, loop, off=.30):
    """Elbow swivel with the least twist in the shoulder, opened a little outwards."""
    ps = np.linspace(-np.pi, np.pi, 73)[:-1]; n = len(S); e = lambda x: np.broadcast_to(x[:, None], (n, 72, *x.shape[1:])); a = arm(s, e(S), e(Rc), e(W), np.broadcast_to(np.eye(3), (n, 72, 3, 3)), np.tile(ps, (n, 1)))[3]; p = np.unwrap(ps[np.abs(a['tu'] - (off if s == 'L' else -off)).argmin(1)]); m = 'wrap' if loop else 'nearest'; q = gaussian_filter1d(p[:-1] if loop else p, 2, mode=m); return np.r_[q, q[0]] if loop else q
def free_arm(t, R, X, amp, loop, base=(.125, -.030), lift=.0, add=None):
    """The empty right arm hangs and swings from the shoulder; amp (n) forward swing in m."""
    q = SD['R']; S = X[:, I('R_UpperArm')]; l = (q['l1'] + q['l2']) * (.965 - .10 * np.clip(np.abs(amp) / .3, 0, 1)); y = -amp + base[1]; W = S + np.stack([np.full(len(t), -base[0]), y, -np.sqrt(l ** 2 - base[0] ** 2 - y ** 2) + lift], 1)
    if add is not None: W = W + add; r = np.linalg.norm(W - S, axis=1, keepdims=True); W = S + (W - S) * np.minimum(1, (q['l1'] + q['l2']) * .975 / r)
    Rc = R[:, I('R_Clavicle')]; psi = relax('R', S, Rc, W, loop); Ru, Rf, E, a = arm('R', S, Rc, W, np.repeat(np.eye(3)[None], len(t), 0), psi); Rh = Rf @ rv(np.repeat((.55 * SD['R']['f'])[None], len(t), 0)); return W, Rh, psi, S, Rc
OUT, REP = {}, []
def finish(k, t, R, root, G, D, wr):
    X = fk(R, root); OUT.update({k + '|t': t, k + '|R': R, k + '|p': X, k + '|G': G, k + '|D': D, k + '|w': wr})
def right(R, X, F): W, Rh, psi, S, Rc = F; a = put('R', S, Rc, W, Rh, psi, R); fingers('R', R, 0.); return a
PIN = {}
def pin():
    if 'L' not in PIN: t, R, root = clip('stand'); X = fk(R, root); PIN['L'] = hold('L', *carry(t, R, X, .03 + 0 * t, 31. + 0 * t), R, X)['pin']
    return PIN['L']
def left(k, G, D, R, X, loop=False): a = hold('L', G, D, R, X, loop, pin=None if loop or k == 'stand' else pin()); fingers('L', R, 1.); REP.append((k, a, 'L'))
def gait(k, swing, th, dth, amp, drop=.985):
    t, R, root = clip(k); X = fk(R, root); s = X[:, I('L_Foot'), 1] - X[:, I('R_Foot'), 1]; s = np.r_[s[:-1], s[:1]]; s = gaussian_filter1d(s[:-1], 1.5, mode='wrap'); s = np.r_[s, s[0]]; s /= np.abs(s).max()        # +1: right foot in front, then the left arm is in front
    G, D = carry(t, R, X, swing[0] + swing[1] * s, th + dth * s, loop=True, drop=drop); left(k, G, D, R, X, True); REP.append((k, right(R, X, free_arm(t, R, X, amp[0] - amp[1] * s, True)), 'R')); finish(k, t, R, root, G, D, 0 * t)
def standing(): t, R, root = clip('stand'); X = fk(R, root); G, D = carry(t, R, X, .03 + 0 * t, 31. + 0 * t); left('stand', G, D, R, X); REP.append(('stand', right(R, X, free_arm(t, R, X, 0 * t, False)), 'R')); finish('stand', t, R, root, G, D, 0 * t)
ATT = dict(t=[.18, .35, .53, .68, .86, .98, 1.16], G=[(.20, -.24, -.20), (.08, -.30, -.06), (.10, -.27, .02), (.13, -.22, .02), (.17, -.24, -.12), (.18, -.24, -.14), (.22, -.16, -.28)], D=[(-.25, .45, -.85), (-.75, .15, -.60), (-.96, -.25, -.06), (-.52, -.85, .06), (-.16, -.90, -.40), (-.14, -.88, -.45), (.10, .25, -.95)],
           s=[.30, .34, .34, .36, .40, .40, .36], sign=-1, on=(.12, .34), off=(1.0, 1.2), lean=.62)      # left hand from the chest joint, blade direction, right hand further down the shaft; one key per native frame
if (P / 'scripts/attack_keys.json').exists(): import json; ATT.update(json.loads((P / 'scripts/attack_keys.json').read_text()))
REACH = [(.22, .11, [-.050, -.070, .070]), [-.031, .004, .004]]        # the free right hand swings out past the thigh when it goes to the shaft and back: time, width, metres; metres
def attack(A=None, quick=False):
    A = A or ATT; t, R, root = clip('attack'); soften(R, ['Spine', 'Spine1', 'Spine2'], A['lean']); X = fk(R, root); ch = X[:, I('Spine2')]; G0, D0 = carry(t, R, X, .03 + 0 * t, 31. + 0 * t); r0 = (G0 - ch)
    G = ch + keys(t, [(0, r0[0]), (.035, r0[0]), *zip(A['t'], A['G']), (1.37, r0[-1]), (1.40, r0[-1])]); D = nrm(keys(t, [(0, D0[0]), (.035, D0[0]), *zip(A['t'], A['D']), (1.37, D0[-1]), (1.40, D0[-1])])); g = dict(n1=24, n2=24); w = keys(t, [(A['on'][0], (0,)), (A['on'][1], (1,)), (A['off'][0], (1,)), (A['off'][1], (0,))])[:, 0]; s = keys(t, [(q, (v,)) for q, v in zip(A['t'], A['s'])])[:, 0]
    gaze(R, X); shrug('R', R, X, w, 16., 5.); shrug('L', R, X, w, 8., -4.); al = hold('L', G, D, R, X, pin=pin(), **g)
    ar = hold('R', G + D * s[:, None], D, R, X, sign=A['sign'], w=w, free=free_arm(t, R, X, 0 * t, False, add=(np.exp(-((t - REACH[0][0]) / REACH[0][1]) ** 2) * (1 - np.exp(-(t / .07) ** 2)))[:, None] * REACH[0][2] + np.exp(-((t - 1.17) / .07) ** 2)[:, None] * REACH[1])[:3], bulge=A.get('bulge', [-.10, -.12, .03, -.06, -.12, 0.]), **g)
    if quick: return al, ar, w, t, G, D, R, X
    fingers('L', R, 1.); fingers('R', R, w); REP.append(('attack', al, 'L')); REP.append(('attack', ar, 'R')); finish('attack', t, R, root, G, D, w)
def oneshot(k, base_th=31., dy=0., dth=0., amp=None, up=(0, 0, 0)):
    t, R, root = clip(k); X = fk(R, root); b = np.sin(np.pi * np.clip(t / t[-1], 0, 1)) ** 2; G, D = carry(t, R, X, .03 + dy * b, base_th + dth * b); G += b[:, None] * np.array(up); left(k, G, D, R, X); F = free_arm(t, R, X, 0 * t, False, add=None if amp is None else amp(t, b))
    REP.append((k, right(R, X, F), 'R')); finish(k, t, R, root, G, D, 0 * t)
JOB = dict(stand=standing, walk=lambda: gait('walk', (.05, .10), 29., 6., (.02, .17)), run=lambda: gait('run', (.10, .10), 26., 5., (.10, .22), .93), sprint=lambda: gait('sprint', (.14, .09), 22., 5., (.08, .21), .90), attack=attack,
           hit=lambda: oneshot('hit', dy=.16, dth=22., up=(.02, -.06, .13), amp=lambda t, b: b[:, None] * [-.34, .12, .36]), fidget=lambda: oneshot('fidget', dy=.16, dth=40., up=(.0, -.08, .13), amp=lambda t, b: b[:, None] * [.20, -.22, .22]))
if __name__ == '__main__':
    want = sys.argv[1].split(',') if len(sys.argv) > 1 else list(JOB)
    if (P / 'work/clips.npz').exists(): OUT.update(dict(np.load(P / 'work/clips.npz')))
    for k in want: JOB[k]()
    [report(k, a, s) for k, a, s in REP]; save('clips', OUT)
