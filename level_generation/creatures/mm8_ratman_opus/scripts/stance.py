"""His stand, read from the sprite: one pose (rotations and hip place) that every clip starts and ends in."""
from motion import *
import plant
FEET = plant.Planter(g, fk); f3 = lambda x, fw, z: np.array([x, -fw, z], float); HR, SWD, HD, CH = (ix[x] for x in ('B_R_Hand', 'Sword', 'B_Head', 'B_Spine2')); K_SW = BR[HR].T @ BR[SWD]
ein = lambda R, v: np.einsum('nij,nj->ni' if np.ndim(v) > 1 else 'nij,j->ni', R, v); rx, ry, rz = (lambda a, k=k: rv(np.atleast_1d(np.radians(a))[:, None] * np.eye(3)[k][None]) for k in range(3))
# feet: ball of the foot (x, y) and the way it points (degrees, + = to his left)
FOOT = {'L': (.190, -.212, 25.), 'R': (-.262, .078, -33.)}
ROOT = f3(-.040, -.118, .893)
def rest(n=1): R = np.repeat(BR[None], n, 0).copy(); return R, np.repeat(ROOT[None], n, 0).copy()
def spin(R, n, x=0., y=0., z=0.):
    """turns joint n and all it carries: x + = bends forward/down, y + = his right side up, z + = towards his left (degrees, about the room's axes)"""
    Q = rz(z) @ ry(y) @ rx(x); turn(R, n, np.broadcast_to(Q, (len(R), 3, 3)) if len(Q) == 1 else Q)
def grip_dir(R, e, b, lo=-38., hi=30.):
    """the hand: forearm direction e (n,3), blade direction b (n,3) -> hand rotation whose blade points along b as far as the wrist gives; the edge leads by `roll` in blade()"""
def blade(R, b, edge, limit=42.):
    """Hand and sword from the wanted blade direction b (n,3) and the way the edge looks (n,3). The wrist gives at most `limit` degrees between forearm and hand; what is missing is taken from the blade."""
    n = len(R); b = unit(np.broadcast_to(b, (n, 3))); e = np.broadcast_to(edge, (n, 3)); e = unit(e - (e * b).sum(1)[:, None] * b); S = np.stack([e, b, np.cross(e, b)], -1); H_ = S @ K_SW.T; f = R[:, ix['B_R_Forearm']]
    x0, x1 = -f[:, :, 0], -H_[:, :, 0]; c = np.cross(x1, x0); s = np.linalg.norm(c, axis=1); a = np.arctan2(s, (x0 * x1).sum(1)); over = np.maximum(a - math.radians(limit), 0); H_ = rv(c / np.maximum(s, 1e-9)[:, None] * over[:, None]) @ H_; R[:, HR] = H_
    for i in KIDS[HR]: R[:, i] = R[:, par[i]] @ BR[par[i]].T @ BR[i]
    return np.degrees(a)
def arm(R, root, s, wrist, pole, k=1.):
    p = fk(R, root); n = len(R); o = p[:, ix[f'B_{s}_UpperArm']]; w = np.broadcast_to(wrist, (n, 3)); two(R, p, s, 'arm', w, np.broadcast_to(pole, (n, 3)) + 0.)
def lefthand(R, F_, palm):
    """free hand: along the fingers F_, palm towards `palm`"""
    n = len(R); F_ = unit(np.broadcast_to(F_, (n, 3))); N = np.broadcast_to(palm, (n, 3)); N = unit(N - (N * F_).sum(1)[:, None] * F_); A = np.cross(N, F_); A = A * np.sign((A * 1).sum()) if False else A; G = g['handL']; F0, A0, N0 = G[1], G[2], G[3]; s = np.sign(np.cross(N0, F0) @ A0); M0 = np.stack([F0, s * np.cross(N0, F0), N0], -1); M = np.stack([F_, s * A, N], -1); R[:, ix['B_L_Hand']] = M @ M0.T @ BR[ix['B_L_Hand']]
    for i in KIDS[ix['B_L_Hand']]: R[:, i] = R[:, par[i]] @ BR[par[i]].T @ BR[i]
TP = [f3(*q) for q in ((-.035, -.225, .915), (-.028, -.325, .845), (.000, -.395, .745), (.055, -.440, .655), (.135, -.462, .592), (.225, -.468, .566), (.308, -.478, .580), (.360, -.515, .640), (.398, -.545, .700))]      # the tail in the sprite: down behind him, over to his left, a kink before the tip
def round_(T, s=1.2):                                      # the same tail in one round curve: the sprite's kink before the tip read as a straight piece with a corner
    d = np.diff(np.array(T), axis=0); l = np.linalg.norm(d, axis=1)[:, None]; u = np.stack([np.convolve(np.pad(x, 4, mode='edge'), (lambda k: k / k.sum())(np.exp(-np.arange(-4, 5) ** 2 / (2 * s * s))), 'valid') for x in (d / l).T], 1); return np.vstack([np.array(T)[:1], np.array(T)[0] + np.cumsum(unit(u) * l, 0)])
TP = round_(TP)
def tail(R, pts=TP):
    q = R[:, 0] @ BR[0].T; d = unit(np.diff(np.array(pts), axis=0))
    for i in range(8):
        j = ix[f'Tail{i}']; a = -BR[j][:, 0]; m = minrot(a, d[i]); R[:, j] = m @ BR[j]
def stand():
    R, root = rest(); spin(R, 'B_Pelvis', x=0., z=4.); spin(R, 'B_Spine', z=-3); spin(R, 'B_Spine2', z=-5., x=0.); spin(R, 'B_Neck', x=-2, z=3.); spin(R, 'B_Head', x=-1., z=1.)
    for s in 'LR':
        x, y, a = FOOT[s]; A, QF, QT = FEET.stand(s, np.zeros(1), np.radians([a]), np.array([[x, y]])); R, over = FEET.ik(R, root, s, A, QF, QT, side=np.radians([a * .75]))
    spin(R, 'B_L_Clavicle', y=3.); spin(R, 'B_R_Clavicle', y=-2., z=14.)
    arm(R, root, 'R', f3(-.235, .560, .985), f3(-.40, -.45, -.80)); w = blade(R, unit([[.625, -.200, .755]]), np.array([.55, -.75, -.4]))
    arm(R, root, 'L', f3(.488, .165, 1.020), f3(.25, -.75, -.25)); lefthand(R, f3(.30, .42, -.86), f3(-.72, -.5, -.42)); tail(R); return R, root, w
if __name__ == '__main__':
    R, root, w = stand(); p = fk(R, root); print('wrist', w.round(1))
    for n in ('B_R_UpperArm', 'B_R_Forearm', 'B_R_Hand', 'B_L_UpperArm', 'B_L_Forearm', 'B_L_Hand', 'B_R_Thigh', 'B_R_Calf', 'B_R_Foot', 'B_L_Thigh', 'B_L_Calf', 'B_L_Foot', 'B_Head', 'Sword'): q = p[0, ix[n]]; print(f'{n:14s} x {q[0]:.3f} f {-q[1]:.3f} z {q[2]:.3f}')
