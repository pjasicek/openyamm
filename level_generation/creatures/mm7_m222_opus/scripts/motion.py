"""Shared by the clip steps: forward kinematics, the arm solver and the spear.
The spear's path is given (point G of the shaft at the left hand's grip, direction D towards the blade); a hand holds the shaft with the fist of grip.npz, so only two things are free per arm:
the hand's roll about the shaft and the swivel of the elbow. Both are searched on a grid for every frame (wrist deviation, flexion, forearm and shoulder twist, elbow against the ribs), the best
smooth path through the frames is taken by dynamic programming and low-passed. The grip itself stays exact on every frame. Twists go onto the twist joints."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as Ro
from mh import *
r_ = dict(np.load(P / 'work/rig.npz')); N = [str(n) for n in r_['joints']]; PA = r_['parent']; H, T = r_['head'], r_['tail']; IX = {n: i for i, n in enumerate(N)}; g_ = np.load(P / 'work/grip.npz'); MX = np.diag([-1., 1, 1])
KIDS = {i: [] for i in range(len(N))}
for j in range(len(N)):
    a = PA[j]
    while a >= 0: KIDS[a].append(j); a = PA[a]
nrm = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
rv = lambda v: Ro.from_rotvec(np.asarray(v).reshape(-1, 3)).as_matrix().reshape(*np.asarray(v).shape[:-1], 3, 3)
def save(name, d):
    """Written beside and renamed, so that a running reader keeps its old file."""
    import os; f = P / f'work/{name}.npz'; t = P / f'work/{name}_new.npz'; np.savez_compressed(t, **d); os.replace(t, f)
def slerp(A, B, w): a = Ro.from_matrix(A); return (a * Ro.from_rotvec((a.inv() * Ro.from_matrix(B)).as_rotvec() * np.asarray(w)[:, None])).as_matrix()
def fk(R, root):
    X = np.zeros((len(R), len(N), 3))
    for j in range(len(N)): X[:, j] = root if PA[j] < 0 else X[:, PA[j]] + np.einsum('nij,j->ni', R[:, PA[j]], H[j] - H[PA[j]])
    return X
def side(s):
    """Bind data of one arm; the right hand is the mirror of the left one."""
    m = np.eye(3) if s == 'L' else MX; j = lambda n: H[IX[f'B_{s}_{n}']]; S, E, Wr = j('UpperArm'), j('Forearm'), j('Hand'); u, f = nrm(E - S), nrm(Wr - E); h = nrm(np.cross(u, f)); return dict(u=u, f=f, h=h, l1=np.linalg.norm(E - S), l2=np.linalg.norm(Wr - E), C=m @ g_['C'], d=m @ g_['d'], w=Wr, pn=m @ g_['pn'], ax=m @ g_['ax'], al=m @ g_['al'], m=m)
SD = {s: side(s) for s in 'LR'}
def sword_axes(q): z = -q['d']; y = nrm(q['pn'] - z * (q['pn'] @ z)); return np.stack([np.cross(y, z), y, z], -1)      # the scimitar's axes in the right hand: x edge and knuckles, y out of the palm, z blade
SWORD = sword_axes(SD['R'])
def basis(a, b): c = np.cross(a, b); return np.stack([a, b, c], -1)
def twist_of(Q, ax): q = Ro.from_matrix(Q.reshape(-1, 3, 3)).as_quat(); return (2 * np.arctan2(q[:, :3] @ ax, q[:, 3]) + np.pi).reshape(Q.shape[:-2]) % (2 * np.pi) - np.pi
def frames(D):
    """A direction across the shaft carried along the path without turning about it."""
    X = np.zeros_like(D); x = np.array([1., 0, 0]) - D[0] * D[0, 0]; X[0] = nrm(x)
    for i in range(1, len(D)): X[i] = between(D[i - 1], D[i]) @ X[i - 1]; X[i] = nrm(X[i] - D[i] * (X[i] @ D[i]))
    return X
def arm(s, S, Rc, Wt, Rh, psi, ref=None):
    """Two-bone solution for shoulder S, clavicle Rc, wrist Wt, hand Rh and elbow swivel psi: turns of upper arm and forearm, and the joint angles."""
    q = SD[s]; w = Wt - S; d = np.linalg.norm(w, axis=-1); lim = (q['l1'] + q['l2']) * .995; D = np.clip(d, .12, lim); w = w / d[..., None]; dn = np.zeros_like(w); dn[..., 2] = -1; dn = dn if ref is None else ref.reshape(len(ref), *[1] * (w.ndim - 2), 3); e = nrm(dn - w * (dn * w).sum(-1, keepdims=True)); e2 = np.cross(w, e); e = e * np.cos(psi)[..., None] + e2 * np.sin(psi)[..., None]
    ca = np.clip((q['l1'] ** 2 + D ** 2 - q['l2'] ** 2) / (2 * q['l1'] * D), -1, 1); sa = np.sqrt(1 - ca ** 2); u = w * ca[..., None] + e * sa[..., None]; E = S + u * q['l1']; f = nrm(S + w * D[..., None] - E); h = nrm(np.cross(u, f)); Ru = basis(u, h) @ basis(q['u'], q['h']).T; Rf = basis(f, h) @ basis(q['f'], q['h']).T
    tu = twist_of(np.swapaxes(Rc, -1, -2) @ Ru, q['u']); Q = np.swapaxes(Rf, -1, -2) @ Rh; tw = twist_of(Q, q['f']); sw = Ro.from_matrix((rv(-tw[..., None] * q['f']) @ Q).reshape(-1, 3, 3)).as_rotvec().reshape(*tw.shape, 3); return Ru, Rf, E, dict(short=d - D, tu=tu, tw=tw, dev=sw @ q['pn'], flex=sw @ q['ax'] * (1 if s == 'L' else 1), bend=np.arccos(np.clip((u * f).sum(-1), -1, 1)))
def carried(w):
    """Where the elbow's swivel counts from, carried along the arm's path w (n,3) without turning about it: 'down' alone turns over when an arm goes straight up. First and last frame: down."""
    r = np.zeros_like(w); r[0, 2] = -1; w = nrm(w); pr = lambda v, a: nrm(v - a * (v @ a))
    for i in range(1, len(w)): r[i] = between(w[i - 1], w[i]) @ r[i - 1]
    a, b = pr(r[-1], w[-1]), pr(np.array([0, 0, -1.]), w[-1]); h = np.arctan2(np.cross(a, b) @ w[-1], a @ b); u = ss(0, 1, np.linspace(0, 1, len(w))); r = np.einsum('nij,nj->ni', rv(w * (h * u)[:, None]), r); return r + (np.array([0, 0, -1.]) - r[-1]) * ss(len(w) - 9, len(w) - 1, np.arange(len(w)))[:, None]
def cost(a, E, S, chest, up, s):
    o = 1 if s == 'L' else -1; g = np.degrees; c = (g(a['dev']) / 16) ** 2 + (g(a['flex']) / 34) ** 2 + (g(a['tw']) / 55) ** 2 + (g(a['tu']) / 60) ** 2; c += (np.maximum(np.abs(g(a['dev'])) - 20, 0) / 4) ** 2 + (np.maximum(np.abs(g(a['flex'])) - 45, 0) / 6) ** 2 + (np.maximum(np.abs(g(a['tw'])) - 80, 0) / 8) ** 2 + (np.maximum(np.abs(g(a['tu'])) - 75, 0) / 8) ** 2
    r = E - chest; a_ = r - up * (r * up).sum(-1, keepdims=True); c += (np.maximum(.205 - np.linalg.norm(a_, axis=-1), 0) / .02) ** 2 + (np.maximum(E[..., 2] - S[..., 2] + .04, 0) / .06) ** 2 + (np.maximum(.13 - o * (E - chest)[..., 0], 0) / .05) ** 2; return c
def hold(s, G, D, R, X, loop=False, sign=1, w=None, free=None, n1=24, n2=24, sig=1.3, pin=None, bulge=None, edge=None, avoid=None, over=False):
    """Hand s on the shaft at G along D. R, X are changed in place. sign -1: the hand holds it the other way round. w: 0 free .. 1 on the shaft, free = (wrist, hand turn) of the free arm."""
    q = SD[s]; n = len(G); D = nrm(D) * sign; Xr = frames(D); B0 = basis(q['d'], nrm(q['pn'] - q['d'] * (q['pn'] @ q['d']))); c, u = IX[f'B_{s}_Clavicle'], IX[f'B_{s}_UpperArm']
    def hand(phi, i=slice(None)): x = Xr[i][:, None] * np.cos(phi)[..., None] + np.cross(D[i], Xr[i])[:, None] * np.sin(phi)[..., None]; DD = np.broadcast_to(D[i][:, None], x.shape); return basis(DD, x) @ B0.T
    S, Rc = X[:, u].copy(), R[:, c].copy(); ref = carried(G - S) if over else None      # over: the arm goes overhead
    ch = X[:, IX['B_Spine2']]; up = nrm(X[:, IX['B_Neck']] - X[:, IX['B_Spine1']])
    p1, p2 = np.linspace(0, 2 * np.pi, n1, endpoint=False), np.linspace(-np.pi, np.pi, n2, endpoint=False); A, Bb = [x.ravel() for x in np.meshgrid(p1, p2, indexing='ij')]; ph, ps = np.tile(A, (n, 1)), np.tile(Bb, (n, 1)); Rh = hand(ph); Wt = G[:, None] + Rh @ (q['w'] - q['C']); K = len(A); e = lambda x: np.broadcast_to(x[:, None], (n, K, *x.shape[1:])); _, _, E, a = arm(s, e(S), e(Rc), Wt, Rh, ps, ref); J = cost(a, E, e(S), e(ch), e(up), s) + (a['short'] / .01) ** 2
    if edge is not None:                                   # where the cutting edge looks (n,3) and how strictly (n)
        es = Rh @ SWORD[:, 0]; J += ((np.degrees(np.arccos(np.clip((es * edge[0][:, None]).sum(-1), -1, 1))) / 14) ** 2) * edge[1][:, None]
    if avoid is not None:                                  # keep forearm and elbow off a ball: (middle (n,3), distance wanted, metres of a unit of cost)
        c_ = e(avoid[0]); f_ = Wt - E; u_ = np.clip(((c_ - E) * f_).sum(-1) / (f_ * f_).sum(-1), 0, 1)[..., None]; J += (np.maximum(avoid[1] - np.linalg.norm(c_ - E - u_ * f_, axis=-1), 0) / avoid[2]) ** 2
    if pin:                                                # first and last frame: the arm of the standing pose (direction across the shaft, elbow swivel)
        px = lambda f: np.arctan2(np.cross(D[f], Xr[f]) @ pin[0], Xr[f] @ pin[0]); wr = lambda x: (x + np.pi) % (2 * np.pi) - np.pi
        for f in (0, n - 1): J[f] += (np.degrees(wr(A - px(f))) / 6) ** 2 + (np.degrees(wr(Bb - pin[1])) / 6) ** 2
    J = J.reshape(n, n1, n2); W = np.array([(i, j) for i in range(-2, 3) for j in range(-2, 3)]); m = 3 if loop else 1; JJ = np.concatenate([J[:-1]] * 2 + [J]) if loop else J; acc = JJ[0]; bp = []
    for t in range(1, len(JJ)): z = np.stack([np.roll(acc, (i, j), (0, 1)) + .9 * (i * i + j * j) for i, j in W]); k = z.argmin(0); bp.append(k); acc = z.min(0) + JJ[t]
    i, j = np.unravel_index(acc.argmin(), acc.shape); path = [(i, j)]; un = [np.array([i, j])]
    for k in bp[::-1]: di, dj = W[k[path[-1]]]; un.append(un[-1] - [di, dj]); path.append((int((path[-1][0] - di) % n1), int((path[-1][1] - dj) % n2)))
    a = np.array(un[::-1], float); a = np.stack([a[:, 0] * 2 * np.pi / n1, a[:, 1] * 2 * np.pi / n2 - np.pi], 1); a = gaussian_filter1d(a, sig * 1.6, axis=0, mode='nearest'); a = a[n - 1:2 * n - 1] if loop else a
    if loop: a -= np.linspace(-.5, .5, n)[:, None] * (a[-1] - a[0])
    if pin:
        for f, w_ in ((0, 1 - ss(0, 7, np.arange(n))), (n - 1, ss(n - 8, n - 1, np.arange(n)))): a += w_[:, None] * np.array([wr(px(f) - a[f, 0]), wr(pin[1] - a[f, 1])])
    Rh = hand(a[:, :1])[:, 0]; Wt = G + np.einsum('nij,j->ni', Rh, q['w'] - q['C'])
    if w is not None: Wf, Rfr, pf = free; Wt = Wf * (1 - w)[:, None] + Wt * w[:, None]; b_ = (4 * w * (1 - w))[:, None]; Wt = Wt + (0 if bulge is None else b_ * np.where(np.arange(n)[:, None] < n // 2, np.array(bulge[:3]), np.array(bulge[3:]))); Rh = slerp(Rfr, Rh, w); a[:, 1] = pf + ((a[:, 1] - pf + np.pi) % (2 * np.pi) - np.pi) * w
    o = put(s, S, Rc, Wt, Rh, a[:, 1], R, ref); o['pin'] = ((Rh @ B0)[0, :, 1], a[0, 1]); o['W'] = Wt; o['Rh'] = Rh; return o
def put(s, S, Rc, Wt, Rh, psi, R, ref=None):
    q = SD[s]; ix = lambda k: IX[f'B_{s}_{k}']; Ru, Rf, E, a = arm(s, S, Rc, Wt, Rh, psi, ref); R[:, ix('UpperArm')] = Ru @ rv(-.65 * a['tu'][:, None] * q['u']); R[:, ix('UpperArmTwist')] = Ru @ rv(-.18 * a['tu'][:, None] * q['u']); R[:, ix('Forearm')] = Rf @ rv(.22 * a['tw'][:, None] * q['f']); R[:, ix('ForearmTwist')] = Rf @ rv(.72 * a['tw'][:, None] * q['f']); R[:, ix('Hand')] = Rh; a['E'] = E; return a
def swivel(s, S, E, Wt): w = nrm(Wt - S); dn = np.zeros_like(w); dn[:, 2] = -1; e = nrm(dn - w * (dn * w).sum(-1, keepdims=True)); e2 = np.cross(w, e); k = E - S; return np.unwrap(np.arctan2((k * e2).sum(1), (k * e).sum(1)))
FJ = [str(x) for x in g_['joints']]
def shrug(s, R, X, w, fwd=18., up=9.):
    """Shoulder blade and collar bone go with an arm that reaches forward: w 0..1 a frame. Changes R and X."""
    j = IX[f'B_{s}_Clavicle']; o = 1 if s == 'L' else -1; ch = R[:, IX['B_Spine2']]; q = ch @ rv(np.stack([0 * w, -o * np.radians(up) * w, -o * np.radians(fwd) * w], 1)) @ np.swapaxes(ch, 1, 2)
    for k in [j] + KIDS[j]: R[:, k] = q @ R[:, k]
    X[:] = fk(R, X[:, 0])
def gaze(R, X, down=6., share=.45):
    """He keeps his eyes on the target: where neck and trunk would turn the face further down than `down` degrees, neck (share) and head (rest) lift it back. Changes R and X."""
    hd, nk = IX['B_Head'], IX['B_Neck']; f = R[:, hd] @ np.array([0, -1., 0]); e = np.degrees(np.arcsin(np.clip(-f[:, 2], -1, 1))); w = np.maximum(gaussian_filter1d(np.maximum(e - down, 0), 1.5, mode='nearest'), 0); ax = nrm(np.cross(f, [0, 0, 1.])); w = np.radians(w)[:, None]
    for j, k in ((nk, share), (hd, 1 - share)):
        q = rv(ax * w * k)
        for i in [j] + KIDS[j]: R[:, i] = q @ R[:, i]
    X[:] = fk(R, X[:, 0])
def fingers(s, R, w):
    """w: 0 loose .. 1 the fist round the shaft (n)."""
    m = SD[s]['m']; w = np.broadcast_to(w, len(R)).astype(float)
    for k, n in enumerate(FJ):
        L, F_ = m @ g_['loose'][k] @ m, m @ g_['fist' if s == 'R' else 'empty'][k] @ m; j = IX[n.replace('_L_', f'_{s}_')]; o = np.repeat(L[None], len(R), 0); f = np.repeat(F_[None], len(R), 0); R[:, j] = R[:, PA[j]] @ slerp(o, f, w)
def loose(R, names=('B_Tasset', 'B_Hair', 'B_Scabbard', 'B_Plate')):
    """Joints that no donor moves (tassets, hair, scabbard, shoulder plate) follow their parents."""
    for j, n in enumerate(N):
        if n.startswith(names): R[:, j] = R[:, PA[j]]
def report(name, a, s):
    d = np.degrees; print(f'{name:7s} {s}: wrist sideways {np.abs(d(a["dev"])).max():3.0f} at frame {np.abs(a["dev"]).argmax():2d}, bent {np.abs(d(a["flex"])).max():3.0f}, forearm twist {np.abs(d(a["tw"])).max():3.0f}, shoulder twist {np.abs(d(a["tu"])).max():3.0f}, elbow {180 - d(a["bend"]).max():3.0f}..{180 - d(a["bend"]).min():3.0f}, out of reach mm {1000 * max(a["short"].max(), 0):.0f}')
