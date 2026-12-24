"""The attack since 2026-12-24: a one-handed overarm lunge. The grip of the stand (blade on the little finger's side) becomes an overarm grip by itself when the hand rises from the hip to beside the ear:
raise, aim at the victim, draw back along the shaft, step, thrust along the same line, hold, pull back on it, sink into the stand. Body from the donor `ext/lunge` (mirrored), feet and spear path are own work;
numbers in lunge.json. python lunge.py [file, default clips] -> replaces the attack in work/<file>.npz (cloth.py attack afterwards)."""
import sys, json
import legs as LG, clips as C
from solve import *
A = json.loads((P / 'scripts/lunge.json').read_text()); FPS = 30.
def track(t, ks, sig=.7): return keys(t, [(f / FPS, v if isinstance(v, (list, tuple)) else (v,)) for f, v in ks], sig)
def yaw_all(R, a):
    q = rv(np.stack([0 * a, 0 * a, a], 1))[:, None]; return q @ R
def turn_from(R, X, j, q):
    for k in [j] + KIDS[j]: R[:, k] = q @ R[:, k]
    X[:] = fk(R, X[:, 0])
def body():
    """Hips, trunk and legs: donor re-timed, his side-on stance taken back, feet on own footprints."""
    n = A['frames']; T = n / FPS; C.REF['ext'] = 'ext/lungestand'; t, W, X = C.retarget('ext/' + A['donor'], True)[:3]; W, X, _ = C.calibrate('ext/' + A['donor'], True, W, X); LG.B.update({'attack|t': t, 'attack|R': W, 'attack|p': X})
    t, L, rt = LG.sample('attack', T, n + 1, warp=[(a / n, b / LG.B['attack|t'][-1]) for a, b in A['warp']]); R = LG.world(L); h = R[:, 0] @ [1., 0, 0]; y = np.unwrap(np.arctan2(h[:, 1], h[:, 0])); k = np.where(y > 0, A['side_on'], 1.); R = yaw_all(R, y * k - y); L = LG.local(R)
    R = LG.world(L); soften(R, ['Spine', 'Spine1', 'Spine2'], A['soften'], LG.stand_pose()[0][IX['B_Spine1']]); L = LG.local(R)      # part of his crouch taken out of the back
    L, rt = LG.smooth(L, rt, A['smooth'], False); L, rt = LG.ends(L, rt, t, *A['blend'])
    own = track(t, A['hips'], 1.); r0 = rt[0].copy(); rt = r0 + own                                 # the hips' way in the room: own keys, from the stand (x his left, y back, z up)
    R = LG.world(L); tr = np.radians(track(t, A['trunk'], 1.)); X = fk(R, rt)
    for j_, s_ in (('B_Spine', .34), ('B_Spine1', .33), ('B_Spine2', .33)): turn_from(R, X, IX[j_], rv(tr * s_))      # lean forward (x), to his side (y), turn (z)
    LG.put('attack', t, LG.local(R), rt, {'L': [(0, n, LG.FEET['L'])], 'R': [(0, A['step'][0], LG.FEET['R'], A['lift'][0]), (A['step'][1], A['step'][2], (*A['foot'][:2], np.radians(A['foot'][2])), A['lift'][1]), (A['step'][3], n, LG.FEET['R'])]}); return t, LG.OUT['attack|R'].copy(), LG.OUT['attack|p'][:, 0].copy()
def face(R, X, t):
    """The face looks at the victim: straight ahead and a little down; neck takes 45 percent of the turn."""
    nk, hd = IX['B_Neck'], IX['B_Head']; w = track(t, A['look'])[:, 0]; want = Ro.from_euler('x', A['face_down'], degrees=True).as_matrix(); goal = slerp(R[:, hd], np.repeat(want[None], len(t), 0), w); d = Ro.from_matrix(goal @ np.swapaxes(R[:, hd], 1, 2)).as_rotvec()
    turn_from(R, X, nk, rv(d * .45)); d = Ro.from_matrix(goal @ np.swapaxes(R[:, hd], 1, 2)).as_rotvec(); turn_from(R, X, hd, rv(d))
def path(t, G0, D0):
    """The spear: point G of the shaft in the left hand and direction D, in the room. Between `line` frames G runs on one straight line."""
    n = len(t) - 1; a, b = np.array(A['load']), np.array(A['reach']); G = [(0, G0[0]), (1, G0[0]), *[(f, v) for f, v in A['up']], *[(f, a + (b - a) * u) for f, u in A['drive']], *[(f, v) for f, v in A['down']], (n - 1, G0[-1]), (n, G0[-1])]
    ang = lambda side, down: np.array([np.sin(np.radians(side)) * np.cos(np.radians(down)), -np.cos(np.radians(side)) * np.cos(np.radians(down)), -np.sin(np.radians(down))]); D = [(0, D0[0]), (1, D0[0]), *[(f, ang(*v)) for f, v in A['dir']], (n - 1, D0[-1]), (n, D0[-1])]
    return keys(t, [(f / FPS, tuple(v)) for f, v in G], A['spear_smooth']), nrm(keys(t, [(f / FPS, tuple(v)) for f, v in D], A['spear_smooth']))
def other(t, R, X):
    """The empty right arm: from the stand forward as a balance in the load, back and bent as a counterweight in the blow. Keys: hand from the shoulder (x his left, y back, z up) and the side to which the elbow points (same axes)."""
    W, Rh, psi, S, Rc = free_arm(t, R, X, 0 * t, False); w = track(t, A['right_on'], 1.)[:, 0]; k = track(t, A['right'], 1.); q = SD['R']; off = k[:, :3]; l = np.linalg.norm(off, axis=1, keepdims=True); off = off * np.minimum(1, (q['l1'] + q['l2']) * .97 / l); W = W * (1 - w)[:, None] + (S + off) * w[:, None]; e_ = nrm(W - S); dn = np.array([0, 0, -1.]) - e_ * -e_[:, 2:]; dn = nrm(dn); po = k[:, 3:]; p1 = np.arctan2((np.cross(e_, dn) * po).sum(1), (dn * po).sum(1)); psi = psi + ((np.unwrap(p1) - psi + np.pi) % (2 * np.pi) - np.pi) * w
    Rf = arm('R', S, Rc, W, np.repeat(np.eye(3)[None], len(t), 0), psi)[1]; return right(R, X, (W, Rf @ rv(np.repeat((.55 * q['f'])[None], len(t), 0)), psi, S, Rc))
def attack(verbose=True, **g):
    g = g or dict(n1=36, n2=36); t, R, root = body(); X = fk(R, root); face(R, X, t); G0, D0 = carry(t, R, X, .03 + 0 * t, 31. + 0 * t); G, D = path(t, G0, D0)
    s = track(t, A['shoulder']); [turn_from(R, X, IX['B_L_Clavicle'], (lambda ch: ch @ rv(np.stack([0 * t, -np.radians(s[:, 1]), -np.radians(s[:, 0])], 1)) @ np.swapaxes(ch, 1, 2))(R[:, IX['B_Spine2']]))]
    al = hold('L', G, D, R, X, pin=pin(), **g); fingers('L', R, 1.); ar = other(t, R, X); REP.append(('attack', al, 'L')); REP.append(('attack', ar, 'R')); finish('attack', t, R, root, G, D, 0 * t); return t, G, D, R, fk(R, root), al, ar
if __name__ == '__main__':
    f = sys.argv[1] if len(sys.argv) > 1 else 'clips'; OUT.update(dict(np.load(P / f'work/{f}.npz'))); attack(); [report(k, a, s) for k, a, s in REP]; save(f, OUT); np.savez(P / 'work/tmp/arms.npz', **{s + k_: a[k_] for _, a, s in REP for k_ in ('dev', 'flex', 'tw', 'tu', 'short', 'bend')})
