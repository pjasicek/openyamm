"""Step 6c2: the attack (second version, 2026-12-25; the user rejected the first one: no energy). The body is keyed on her standing pose, its order and measures taken from a donor's two-armed overhead
slam (arms wide, up, back arched, a deep bow) and from the native frames: the right foot lands, the hips drop and turn, the chest folds, then shoulder, elbow and blade, each a frame or two later.
The arms ride on the chest: their keys are places in the chest's own axes. Feet by plant.py, arms by solve.py. Table in attack_keys.json. python attack.py [table.json] -> clip 'attack' in work/clips.npz"""
import json, sys
import legs, solve
from legs import PL, FEET, KNEE, world
from solve import *
PI_ = PchipInterpolator; FPS = 30.
def curve(ks, n, sig, ends=True):
    """Keys (frame, value or vector): monotone cubic, a little low-passed, first and last value exact."""
    a = np.array([k[0] for k in ks], float); v = np.array([np.atleast_1d(k[1]) for k in ks], float); q = PI_(a, v)(np.arange(n)); m = 8; q = np.concatenate([2 * q[:1] - q[m:0:-1], q, 2 * q[-1:] - q[-2:-m - 2:-1]]); return gaussian_filter1d(q, sig, axis=0)[m:-m]
turn = lambda y, p, r=0.: Ro.from_euler('ZXY', np.stack(np.broadcast_arrays(y, p, r), -1), degrees=True).as_matrix()      # to her left, forward, sideways
def body(A):
    n = A['n']; t = np.arange(n) / FPS; q = curve([(k[0], k[1:]) for k in A['body']], n, A['sig_body']); _, L, r0 = legs.S_; L, r0 = L[0], r0[0]; R0 = world(L[None])[0]; R = np.zeros((n, len(N), 3, 3)); hip = turn(q[:, 2], q[:, 3], q[:, 6]); f = A['spine']
    root = np.repeat(r0[None], n, 0); root[:, 1] -= q[:, 0]; root[:, 2] += q[:, 1]; R[:, 0] = hip @ R0[0]; D = {}
    for j in range(1, len(N)):
        nm = N[j][2:]
        if nm in f: w = f[nm]; D[nm] = turn(q[:, 2] + (q[:, 4] - q[:, 2]) * w, q[:, 3] + (q[:, 5] - q[:, 3]) * w, q[:, 6] * (1 - w) + q[:, 7] * w); R[:, j] = D[nm] @ R0[j]
        elif nm == 'Neck': R[:, j] = turn(q[:, 4] * .5, q[:, 5] * .55 + curve([(x, (b,)) for x, b in A['neck']], n, 1.)[:, 0], q[:, 7] * .5) @ R0[j]      # neck: the head goes forward out of the arms' way
        elif nm == 'Head': R[:, j] = turn(q[:, 4] * .12, np.interp(q[:, 5], [-20, 0, 60], [-3, 0, 24])) @ R0[j]
        else: R[:, j] = R[:, PA[j]] @ L[j]
    s = A['step']; plan = {'L': [(0, n - 1, FEET['L'])], 'R': [(0, s['up'], FEET['R'], s['h']), (s['down'], s['back'][0], (*s['at'][:2], np.radians(s['at'][2])), s['h2']), (s['back'][1], n - 1, FEET['R'])]}
    R, root = PL.apply('attack', R, root, plan, knee=KNEE); return t, R, root, D['Spine2'], q
def blade(q):
    """Directions of blade and edge from (angle in the plane of the cut: 0 straight ahead, 90 up, 180 behind her, side part)."""
    a, x = np.radians(q[:, 0]), np.clip(q[:, 1], -.99, .99); k = np.sqrt(1 - x * x); D = np.stack([x, -k * np.cos(a), k * np.sin(a)], 1); E = np.stack([0 * a, -np.sin(a), -np.cos(a)], 1); return D, E
def place(ks, S, C, hd, n, sig):
    """Hand from its shoulder: keys in the chest's axes, with a trailing 'w' in the world's, with 'h' from the joint of the head in the world's; the path is interpolated in the chest's axes."""
    def key(k): f, v = k[0], np.array(k[1:4], float); return (f, C[f].T @ (v if k[-1] == 'w' else hd[f] + v - S[f]) if isinstance(k[-1], str) else v)
    return np.einsum('nab,nb->na', C, curve([key(k) for k in ks], n, sig)) + S
def attack2(A, quick=False):
    t, R, root, C, q = body(A); n = len(t); X = fk(R, root); up = lambda k: curve([(a, (b,)) for a, b in A[k]], n, 1.)[:, 0]
    shrug('R', R, X, up('shrug_R'), *A['shrug']); shrug('L', R, X, up('shrug_L'), *A['shrug']); SR, SL, HD = (X[:, I(k)] for k in ('R_UpperArm', 'L_UpperArm', 'Head'))
    G = place([(0, *G0, 'w'), *A['hand'], (n - 1, *G0, 'w')], SR, C, HD, n, A['sig_arm']); a0 = [np.degrees(np.arctan2(D0[2], -D0[1])), D0[0]]; D, E = blade(curve([(0, a0), *[(k[0], k[1:3]) for k in A['blade']], (n - 1, a0)], n, A['sig_blade']))
    we = curve([(a, (b,)) for a, b in A['edge']], n, 1.)[:, 0]; w0 = np.maximum(1 - ss(0, 5, np.arange(n)), ss(n - 7, n - 1, np.arange(n)))[:, None]; E = nrm(E * (1 - w0) + nrm(E0) * w0)
    head = X[:, I('Head')] + np.einsum('nab,b->na', R[:, I('Head')], [0, .01, .09]); a = right('attack', G, D, E, R, X, w=we, avoid=(head, *A['clear_R']), over=True)
    # the left hand is led as if it held a bar of its own: mirrored wide, then on the pommel right behind the other hand, pulling the cut down with it
    q_ = SD['L']; Rh0, x0 = OUT['stand|R'][0, I('L_Hand')], OUT['stand|p'][0]; g0 = x0[I('L_Hand')] + Rh0 @ (q_['C'] - q_['w']) - x0[I('L_UpperArm')]; d0 = -Rh0 @ q_['d']; b0 = [np.degrees(np.arctan2(d0[2], -d0[1])), d0[0]]; g = up('grip')[:, None]; j = np.clip(up('join'), 0, 1)[:, None]
    qr = curve([(0, a0), *[(k[0], k[1:3]) for k in A['blade']], (n - 1, a0)], n, A['sig_blade']); DL = blade(np.array(b0) * (1 - g) + qr * g)[0]; GL = place([(0, *g0, 'w'), *A['left'], (n - 1, *g0, 'w')], SL, C, HD, n, A['sig_arm']) * (1 - j) + (G - D * A['behind']) * j
    e0 = OUT['stand|p'][:1]; psi0 = swivel('L', e0[:, I('L_UpperArm')], e0[:, I('L_Forearm')], e0[:, I('L_Hand')])[0]; B_ = basis(q_['d'], nrm(q_['pn'] - q_['d'] * (q_['pn'] @ q_['d']))); al = hold('L', GL, DL, R, X, sign=-1, pin=((Rh0 @ B_)[:, 1], psi0), sig=A.get('sig_left', 1.3), avoid=(head, *A['clear_L']), over=True); REP.append(('attack', al, 'L'))
    fist = curve([(x, (b,)) for x, b in A['fist']], n, 1.)[:, 0]; fingers('L', R, fist)
    for k, nm in enumerate(FJ): k_ = IX[nm]; R[:, k_] = slerp(R[:, k_], R[:, PA[k_]] @ g_['fist'][k], j[:, 0] * A['close'])
    finish('attack', t, R, root, G, D); return a
def table(X, R, t, G, D):
    tip = G + D * .627; v = lambda x: np.r_[0, np.linalg.norm(np.diff(x, axis=0), axis=1)] * FPS; w = lambda M: np.r_[0, np.degrees(np.arccos(np.clip((np.einsum('nab,nab->n', M[1:], M[:-1]) - 1) / 2, -1, 1)))] * FPS; o = lambda n_: X[:, I(n_)]; q = np.degrees(np.arctan2(-(o('Neck') - o('Spine1'))[:, 1], (o('Neck') - o('Spine1'))[:, 2])); bl = np.r_[0, np.degrees(np.arccos(np.clip((D[1:] * D[:-1]).sum(1), -1, 1)))] * FPS
    for f in range(len(t)): print(f'{f:2d} {t[f]:.2f} tip {tip[f].round(2)} {v(tip)[f]:5.1f} | hand {G[f].round(2)} {v(G)[f]:4.1f} | lean {q[f]:4.0f} | hips {w(R[:, I("Pelvis")])[f]:4.0f} chest {w(R[:, I("Spine2")])[f]:4.0f} arm {w(R[:, I("R_UpperArm")])[f]:4.0f} fore {w(R[:, I("R_Forearm")])[f]:4.0f} blade {bl[f]:4.0f} | headtop {o("Head")[f, 2] + .215:.2f} pelvis {-o("Pelvis")[f, 1]:.2f} {o("Pelvis")[f, 2]:.2f} hips {(-o("Pelvis")[f, 1] * 0 + -o("R_Calf")[f, 1]):.2f} {o("R_Calf")[f, 2]:.2f} | elbR {o("R_Forearm")[f].round(2)} handL {o("L_Hand")[f].round(2)}')
if __name__ == '__main__':
    A = json.loads(open(sys.argv[1] if len(sys.argv) > 1 else P / 'scripts/attack_keys.json').read()); out = sys.argv[2] if len(sys.argv) > 2 else 'clips'
    OUT.update(dict(np.load(P / 'work/clips.npz'))); attack2(A); [report(k, a, s) for k, a, s in REP]; print({k: v for k, v in PL.log.items() if k[0] == 'attack'}); table(OUT['attack|p'], OUT['attack|R'], OUT['attack|t'], OUT['attack|G'], OUT['attack|D']); save(out, OUT)
