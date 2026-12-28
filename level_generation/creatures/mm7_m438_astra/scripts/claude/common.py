"""Shared helpers of the Claude round. Bind space, millimetres, z up, front is -y, his right is -x."""
import sys, json, numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[2]; W = P / 'work'; N = W / 'c'; N.mkdir(exist_ok=True)
sys.path.insert(0, str(P / 'scripts')); sys.path.insert(0, str(P.parent / 'opus_wave/motion_trace'))
from fk import G
C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]])          # v_glb = v @ C
BIND = dict(np.load(W / 'astra/bind.npz')); NAMES = list(BIND['names']); OLD = G('', W / 'before_claude/mm7_m438.glb')
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def bell(x, c, w): return np.exp(-((np.asarray(x, float) - c) / w) ** 2)
def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def noise(p, freq, seed=1, octaves=3):
    """Smooth value noise, about -1..1, p in mm, freq in cycles per mm (scalar or per axis)."""
    r = np.random.default_rng(seed); g = r.uniform(-1, 1, (32, 32, 32)); out = 0; a = 1; tot = 0; q = np.asarray(p, float) * freq + 100
    for o in range(octaves):
        i = np.floor(q).astype(int); f = q - i; f = f * f * (3 - 2 * f); s = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    s = s + g[(i[:, 0] + dx) % 32, (i[:, 1] + dy) % 32, (i[:, 2] + dz) % 32] * (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
        out = out + a * s; tot += a; a *= .5; q = q * 2.03 + 7.1
    return out / tot * 1.6
def pose_matrices(clip, frame):
    """Per joint 4x4 that takes a bind-space point in mm (z up) to the posed one."""
    sk = OLD.j['skins'][0]; ib = OLD.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); _, m = OLD.world(clip)
    A = np.stack([m[OLD.n[i]['name']][frame] for i in sk['joints']]) @ ib; S = np.diag([1000, 1000, 1000, 1.])
    H = np.eye(4); H[:3, :3] = C
    return S @ H @ A @ H.T @ np.linalg.inv(S)
def skin(v, Wt, M, inverse=False):
    """Wt: dense points x joints. inverse=True takes the posed point back to the bind pose."""
    A = np.einsum('ij,jkl->ikl', Wt, M)
    if inverse: A = np.linalg.inv(A)
    return (A[:, :3, :3] @ v[:, :, None])[:, :, 0] + A[:, :3, 3]
def dense(d, n):
    w = np.zeros((n, len(NAMES)))
    for k, x in d.items(): w[:, NAMES.index(k)] = x
    return w
def spine_share(z):
    """The waistband, the rope and the upper knot follow the skin of the waist under them (mean weights of the trunk by height), or they stand off the back like a hoop when he bends."""
    return np.interp(z, [945, 975, 1005, 1035, 1055], [0, .12, .27, .67, .86])
def leg_weights(v):
    """Trousers: soft bands at knee and hip, and left/right blended across the crotch instead of a jump at x = 0."""
    x, y, z = v.T; calf = 1 - ss(436, 570, z); pel = ss(765, 942, z); th = np.clip(1 - calf - pel, 0, 1); w = 2 + 34 * ss(765, 815, z); L = ss(-w, w, x)
    sp_ = spine_share(z); ft = .65 * ss(128, 78, z) * ss(.15, -.6, y / np.maximum(np.hypot(np.abs(x) - 88, y), 1)) * L          # the front of the left hem lies on the instep
    return dense({'L_Calf': calf * L - ft, 'L_Foot': ft, 'R_Calf': calf * (1 - L), 'L_Thigh': th * L, 'R_Thigh': th * (1 - L), 'Pelvis': pel * (1 - sp_), 'Spine': pel * sp_}, len(v))
def four(Wt):
    j = np.argsort(-Wt, 1)[:, :4]; w = np.take_along_axis(Wt, j, 1); w[w < 1e-4] = 0; return j, w / w.sum(1, keepdims=True)
def vnormals(v, f):
    n = np.zeros_like(v); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    for k in range(3): np.add.at(n, f[:, k], fn)
    return unit(n)

# ---------------------------------------------------------------- limb thickness, after the sprite (thickness.py)
JP = lambda *n: BIND['p'][[NAMES.index(x) for x in n]] * 1000
def radial(v, line, keys):
    """Points moved away from a polyline: factor by the way along it (0 .. 1 per bone, linear past the ends)."""
    best = np.full(len(v), 1e9); T_ = np.zeros(len(v)); C_ = np.zeros_like(v)
    for i, (a, b) in enumerate(zip(line[:-1], line[1:])):
        u = b - a; t = ((v - a) @ u) / (u @ u); t = np.clip(t, -9 if i == 0 else 0, 9 if i == len(line) - 2 else 1); c = a + t[:, None] * u; d = np.linalg.norm(v - c, axis=1); k = d < best; best[k] = d[k]; T_[k] = i + t[k]; C_[k] = c[k]
    x, y = np.array(keys, float).T; g = np.interp(T_, x, y); return v + (v - C_) * g[:, None]
def curve(z, a, b): from scipy.interpolate import PchipInterpolator as Q; return Q(a, b)(np.clip(z, a[0], a[-1]))          # no kink in the slope: straight pieces show as a line across the chest
def chest(v):
    """Rib cage forward (side view of the sprite), nothing at the shoulder joints; seat and upper back of the thighs fuller."""
    x, y, z = v.T; h = ss(-70, 70, y); f = curve(z, [1130, 1200, 1270, 1340, 1385, 1430, 1475], [2, 14, 36, 56, 60, 38, 0]); b = curve(z, [1040, 1110, 1180, 1300, 1380, 1440, 1480], [0, 12, 21, 24, 17, 7, 0]); v = v.copy(); v[:, 1] -= (f * (1 - h) + b * h) * ss(172, 92, np.abs(x)); return cap(v)
def cap(v):
    """Shoulder caps narrower and sloping, after the front view of the sprite."""
    v = v.copy(); x, y, z = v.T; a = np.abs(x); k = ss(1275, 1350, z); v[:, 0] = x - np.sign(x) * 17 * ss(158, 232, a) * k; v[:, 2] = z - 9 * ss(112, 190, a) * ss(1425, 1480, z); return v
ARM_L = 294.1
def arm_axis(v, s='R'):
    """Way along the upper arm (mm from the shoulder joint), offset across it in the front view, offset in depth."""
    a, b = JP(s + '_UpperArm', s + '_Forearm'); u = unit(b - a); n = np.array([-u[2], 0, u[0]]); q = np.asarray(v, float) - a; return q @ u, q @ n, q[:, 1], n
def right_arm(v):
    """The stump arm is round: broader from the front, flatter from the side (sprite: 61 and 52 thousandths above the elbow)."""
    l, a, d, n = arm_axis(v); t = l / ARM_L; ga = np.interp(t, [-.2, 0, .25, .6, 1, 1.6], [0, .08, .14, .34, .46, .40]); gd = np.interp(t, [-.2, 0, .25, .6, 1, 1.6], [0, .08, .0, -.15, -.20, -.18]); return v + (a * ga)[:, None] * n + (d * gd)[:, None] * [0, 1, 0]
def arm_cut(v):
    """Skin of the stump ends in a ragged line just above the elbow (> 0: skin stays)."""
    l, a, d, _ = arm_axis(v); an_ = np.arctan2(d, a); c = np.c_[np.cos(an_) * 45, np.sin(an_) * 45, 0 * an_]; return ARM_L - 6 + np.minimum(17 * noise(c, 1 / 34, 601, 2) + 6 * noise(c, 1 / 9, 602, 2), 4) - l
def seat(v):
    x, y, z = v.T; a = np.where(z > 890, bell(z, 890, 88), bell(z, 890, 150)); v = v.copy(); v[:, 1] += 24 * a * ss(-15, 70, y) * (.55 + .45 * bell(np.abs(x), 78, 48)); return v
def warp(v, part):
    """One bind-space change for game mesh and detailed mesh. part: arm, body, leg, knee."""
    v = np.array(v, float); x, y, z = v.T
    if part == 'arm':
        k = z < 1423
        m = v[:, 0] < 0; v[m] = right_arm(v[m])
        for s in 'L': m = v[:, 0] > 0; v[m] = radial(v[m], JP(s + '_UpperArm', s + '_Forearm', s + '_Hand'), [(0, 0), (.3, .10), (.7, .15), (1, .17), (1.5, .16), (1.75, .38), (1.90, .86), (2.0, .76), (2.10, .30), (2.2, 0)])
        return chest(v)
    if part == 'body':
        g = curve(z, [860, 960, 1050, 1110, 1200, 1290], [.04, .06, .09, .13, .10, 0]) + .365 * ss(1476, 1506, z) * ss(1572, 1540, z) * ss(-34, -8, y) * ss(112, 88, np.abs(x)); v[:, 0] = x * (1 + g); return seat(chest(v))
    sd = np.where(x > 0, 1, -1); out = v.copy()
    for s, q in (('L', 1), ('R', -1)):
        m = sd == q; keys = [(0, .05), (.35, .11), (.6, .11), (.9, .12), (1.25, .24), (1.6, .43), (1.85, .54), (2, .54)] if (s, part) == ('L', 'leg') else [(0, .05), (.35, .11), (.6, .11), (.85, .12), (1.2, .14), (2, .1)] if part == 'leg' else [(.6, .10), (.85, .13), (1.05, .05), (1.25, 0), (2, 0)]
        out[m] = radial(v[m], JP(s + '_Thigh', s + '_Calf', s + '_Foot'), keys)
    k = ss(6, 40, np.abs(x)) if part == 'leg' else np.ones(len(v)); out = v + (out - v) * k[:, None]; out[:, 2] = z; return seat(out) if part == 'leg' else out
def jaw(v):
    """Lower face after the enlarged sprite (after warp 'body'): 13 % wider at mouth and jaw corners, mouth and chin 14 mm further forward, ear lobes lower."""
    v = np.array(v, float); x, y, z = v.T; m = ss(1512, 1545, z) * ss(1622, 1580, z); wide = 1 + .14 * m * ss(34, -12, y); fwd = 15 * ss(1505, 1532, z) * ss(1622, 1572, z) * ss(-20, -84, y); lobe = 10 * ss(72, 92, np.abs(x)) * ss(1640, 1585, z) * ss(-52, -34, y) * ss(20, 8, y); return np.c_[x * wide, y - fwd, z - lobe]
def warp_normals(v, n, part, e=.5):
    J_ = np.stack([(warp(v + e * d, part) - warp(v - e * d, part)) / (2 * e) for d in np.eye(3)], 2); return unit(np.linalg.solve(J_.transpose(0, 2, 1), np.asarray(n, float)[:, :, None])[:, :, 0])

def club_warp(v):
    """The torn forearm: his own right one (mirrored, so the triangles have to be turned round), the hand close to the fist that holds it, even thickness like the sprite, 46 cm long instead of 54."""
    v = np.array(v, float); y = v[:, 1]; k = np.interp(-y, [32, 44, 54, 70, 90, 110, 130, 150, 190, 215, 330], [1, 1.12, 1.32, 1.36, 1.27, 1.19, 1.09, 1.01, .93, .92, .90]) * np.interp(y, [30, 60, 130, 200], [1, 1.06, 1.06, 1.06])
    c = np.interp(y, [30, 100, 220], [0, 2, 2]); y2 = np.interp(y, [-330, -215, -58, 34, 92, 220], [-300, -190, -58, 34, 52, 184]); return np.c_[-(v[:, 0] - c) * k, y2, v[:, 2] * k]
