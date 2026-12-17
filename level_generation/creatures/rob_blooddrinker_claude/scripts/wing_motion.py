"""Procedural wing motion for the Blooddrinker, per clip, after the native MM8 frames (review/native/): walking and
running beat the wings in a big up/down range (outer segments lag, the wing half folds on the upstroke); the attack
raises them high behind the head, then sweeps them forward and down around the body; standing keeps them spread level
with a slow breath; death flails, then lays them on the floor beside the face-down body (Dead holds that pose).

Each wing has three joints along the leading edge (Wing_<L|R>_1..3). A pose is four angles in degrees:
  raise  rotation of the whole wing about the body's forward axis (+ lifts the tip),
  sweep  rotation about the body's vertical axis at the root (+ brings the tip forward),
  fold   the outer segments swing back toward the body (+ folds, - opens),
  wave   extra raise of the outer segments (the lag of a beat, + lifts the outer half).
Angles are applied in the rest pose's world frame carried along by the parent joint (local delta = R_rest^T D R_rest),
so the wing follows B_Spine2 in every clip. glTF frame: +Y up, +Z front, +X the figure's left."""
import numpy as np

SIDES = {'L': 1.0, 'R': -1.0}
LAST_REPORT = {}
# Dead/Death final pose per side (raise, sweep, fold, wave), tuned with tune_wings.py: the wings lie on the floor beside
# the face-down body (lowest point +4 mm, no wing triangle through the body). A symmetric pose cannot reach the floor
# without cutting an arm, clavicle or hip, so each side has its own (work/tune/dead_10L.json, dead_13R.json).
DEAD = {"L": [-45.0, 44.0, -60.0, 40.0], "R": [-30.0, 34.0, -30.0, 60.0]}
# Attack keys (f, raise, sweep, fold, wave): rise high behind the head (outer half lifted by the wave, the root kept
# back), then forward and down around the body; a forward sweep past 45 degrees cuts the arms (work/tune/attack_1.json)
ATTACK = [(0.0, 0, 0, 0, 0), (0.12, 8, -12, 5, 0), (0.33, 35, -25, 4, 30), (0.45, 38, -15, 2, 26),
          (0.62, 0, 35, -4, -10), (0.75, -15, 45, 0, -14), (0.88, -8, 28, 2, -6), (1.0, 0, 0, 0, 0)]
# Death keys before the final pose: a flail up, the wings held up and back through the fall (the body crumples into
# them otherwise), then they settle into DEAD by DEATH_SETTLE (work/tune/death_2.json, h1)
DEATH = [(0.0, 0, 0, 0, 0), (0.2, 30, -15, -10, 10), (0.45, 25, -20, -15, 0), (0.65, 15, -15, -15, -5)]
# The wings settle into DEAD by DEATH_SETTLE, eased (damped) onto the floor. The left wing passes a key with less sweep
# first: the left arm lands where the wing lies, and a direct path cuts it (work/tune/both_5.json, s30)
DEATH_SETTLE = {"L": 0.9, "R": 0.85}
DEATH_MID = {"L": [(0.76, -45.0, 30.0, -60.0, 40.0)]}


def qmul(a, b):
    x1, y1, z1, w1 = np.moveaxis(a, -1, 0)
    x2, y2, z2, w2 = np.moveaxis(b, -1, 0)
    return np.stack([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2], -1)


def qaxis(axis, deg):
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    h = np.radians(np.asarray(deg, float))[..., None] / 2
    return np.concatenate([np.sin(h) * axis, np.cos(h)], -1)


def qmat(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def matq(m):
    w = np.sqrt(max(1e-12, 1 + m[0, 0] + m[1, 1] + m[2, 2])) / 2
    return np.array([(m[2, 1] - m[1, 2]) / (4 * w), (m[0, 2] - m[2, 0]) / (4 * w), (m[1, 0] - m[0, 1]) / (4 * w), w])


def rest_world(gd, G=None):
    """World rotation (3x3) of every node in the rest (node TRS) pose."""
    nodes = gd['nodes']
    parent = [-1] * len(nodes)
    for i, n in enumerate(nodes):
        for c in n.get('children', []):
            parent[c] = i
    out = {}

    def world(i):
        if i in out:
            return out[i]
        r = qmat(np.array(nodes[i].get('rotation', [0, 0, 0, 1]), float))
        out[i] = r if parent[i] < 0 else world(parent[i]) @ r
        return out[i]
    for i in range(len(nodes)):
        world(i)
    return out


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def track(f, keys):
    """keys: [(f, raise, sweep, fold, wave)] sorted by f, eased between neighbours. Returns (4, n)."""
    k = np.array(keys, float)
    out = np.zeros((4, len(f)))
    for i in range(4):
        j = np.clip(np.searchsorted(k[:, 0], f, side='right') - 1, 0, len(k) - 2)
        a, b = k[j, 0], k[j + 1, 0]
        s = ease((f - a) / np.maximum(b - a, 1e-9))
        out[i] = k[j, 1 + i] + (k[j + 1, 1 + i] - k[j, 1 + i]) * s
    return out


def beat(f, cycles, amp, lift, fold_amp, sweep_amp):
    """A wing beat with whole cycles per clip (loops close). Phase 0 = top of the stroke."""
    p = 2 * np.pi * cycles * f
    raise_ = lift + amp * np.cos(p)
    wave = 0.45 * amp * np.cos(p - 1.1) - 0.45 * amp * np.cos(p)       # outer half lags the root
    fold = fold_amp * (0.5 + 0.5 * np.sin(p))                            # folds on the upstroke
    sweep = sweep_amp * np.sin(p)                                        # forward on the downstroke
    return np.stack([raise_, sweep, fold, wave])


def pose_track(name, f, side="L"):
    if name in ('Walking', 'Walk2', 'Jog', 'Running', 'Sprint'):
        amp = {'Walking': 30, 'Walk2': 32, 'Jog': 34, 'Running': 36, 'Sprint': 38}[name]
        return beat(f, 2, amp, 8, 14, 8)
    if name == 'Standing':
        p = 2 * np.pi * 2 * f
        return np.stack([3 * np.sin(p), 0 * f, 3 + 3 * np.sin(p - 0.8), 2 * np.sin(p - 0.8)])
    if name == 'Fidget':
        e = np.sin(np.pi * f) ** 2
        shake = np.sin(2 * np.pi * 4 * f) * np.sin(np.pi * f) ** 4
        return np.stack([20 * e + 4 * shake, -8 * e, -10 * e, 6 * shake])
    if name == 'Attack':
        return track(f, list(ATTACK))
    if name == 'Cast':
        return track(f, [(0.0, 0, 0, 0, 0), (0.2, 22, -12, -12, 6), (0.55, 26, -12, -14, 8), (0.72, 8, 22, -4, -6),
                         (0.85, 4, 12, 0, -2), (1.0, 0, 0, 0, 0)])
    if name == 'Hit':
        return track(f, [(0.0, 0, 0, 0, 0), (0.25, 16, 22, 14, -6), (0.55, 8, 10, 8, -2), (1.0, 0, 0, 0, 0)])
    d = DEAD[side] if isinstance(DEAD, dict) else DEAD   # per side ({"L": [...], "R": [...]}) or both
    if name == 'Death':
        settle = DEATH_SETTLE[side] if isinstance(DEATH_SETTLE, dict) else DEATH_SETTLE
        mid = [tuple(k) for k in DEATH_MID.get(side, [])]   # per-side keys between DEATH and the settle
        return track(f, list(DEATH) + mid + [(settle, *d), (1.0, *d)])
    if name == 'Dead':
        return np.tile(np.array(d, float)[:, None], (1, len(f)))
    raise KeyError(name)


def clip_keys(name, times, gd, G, rest):
    names = [n.get('name') for n in gd['nodes']]
    t = np.asarray(times, float)
    f = (t - t[0]) / max(t[-1] - t[0], 1e-9)
    tracks = {side: pose_track(name, f, side) for side in SIDES}
    r, s, k, w = tracks["L"]
    LAST_REPORT[name] = f'raise {r.min():.0f}..{r.max():.0f} sweep {s.min():.0f}..{s.max():.0f}' \
                        f' fold {k.min():.0f}..{k.max():.0f}'
    fwd, up = np.array([0, 0, 1.0]), np.array([0, 1.0, 0])
    keys = {}
    for side, sg in SIDES.items():
        r, s, k, w = tracks[side]
        # degrees per joint: root takes raise and sweep; outer joints take the wave and the fold
        per = {1: (qmul(qaxis(up, -sg * s), qaxis(fwd, sg * r)),),
               2: (qmul(qaxis(up, sg * 0.55 * k), qaxis(fwd, sg * 0.6 * w)),),
               3: (qmul(qaxis(up, sg * 0.45 * k), qaxis(fwd, sg * 0.4 * w - sg * 0.3 * np.maximum(k, 0))),)}
        for j in (1, 2, 3):
            ni = names.index(f'Wing_{side}_{j}')
            Rw = rest[ni]
            q_rest = np.array(gd['nodes'][ni].get('rotation', [0, 0, 0, 1]), float)
            Dw = per[j][0]
            out = []
            for q in Dw:
                Dl = Rw.T @ qmat(q) @ Rw
                out.append(qmul(q_rest, matq(Dl)))
            out = np.array(out)
            for i in range(1, len(out)):                      # keep the hemisphere continuous
                if np.dot(out[i], out[i - 1]) < 0:
                    out[i] = -out[i]
            keys[f'Wing_{side}_{j}'] = out / np.linalg.norm(out, axis=1, keepdims=True)
    return keys
