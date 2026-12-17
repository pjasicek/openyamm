"""Procedural wing motion for the Manticore (from the Blooddrinker's wing_motion.py), per clip, after Maestro's frames
(rise_of_baa/native/xm1097): standing holds the raised V with a slow breath; walking gives one slow beat per loop,
running big strokes; the attack beats the wings down past horizontal and back up into the V (attack_front.png); a hit
flinches; the death lays them out beside the body, which ends on its right side (a pose per side).

A pose is four angles in degrees per wing: raise (about the body's forward axis, + lifts the tip; -55 is about
horizontal from the rest V), sweep (about the vertical axis at the root, + brings the tip forward), fold (outer
segments swing back toward the body, + folds), wave (extra raise of the outer segments). Angles are applied in the
rest pose's world frame carried along by the parent joint. glTF frame: +Y up, +Z front, +X the figure's left."""
import numpy as np

SIDES = {'L': 1.0, 'R': -1.0}
BASE_RAISE = 30.0      # every clip: the built wings rise ~25 deg; Maestro holds a tall V (~55 deg)
LAST_REPORT = {}
# Dead pose per side (raise, sweep, fold, wave), tuned with tune_wings.py (work/tune/dead_*.json)
DEAD = {'L': [35.0, 0.0, 45.0, 0.0], 'R': [30.0, 0.0, 40.0, -10.0]}   # L under the body, R drooping over it (dead_3 r30)
DEATH = [(0.0, 0, 0, 0, 0), (0.25, -30, 15, 0, 5), (0.45, -40, 25, 5, 0), (0.62, -15, 20, 25, 0)]   # open, swept forward: the tail tip falls between (work/tune/death_4.json)
DEATH_SETTLE = 0.75
ATTACK = [(0.0, 0, 0, 0, 0), (0.15, 8, -5, 5, 8), (0.3, -45, 5, -5, -10), (0.42, -62, 10, -5, -15),
          (0.6, -35, 0, 0, 0), (0.8, -25, 0, 0, 0), (0.95, -5, 0, 0, 5), (1.0, 0, 0, 0, 0)]   # open V while the tail strikes between

# imported from the Blooddrinker's module (same quaternion helpers and easing)
from bd_motion_common import qmul, qaxis, qmat, matq, rest_world, track, beat  # noqa: E402,F401


def pose_track(name, f):
    """(4, n) for both sides, or {'L': (4, n), 'R': (4, n)}."""
    if name in ('Walking', 'Walk2'):
        return beat(f, 1, 14, -6, 10, 4)
    if name == 'Running':
        return beat(f, 1, 34, -16, 14, 6)
    if name == 'Standing':
        p = 2 * np.pi * f
        return np.stack([3 * np.sin(p), 0 * f, 2 + 2 * np.sin(p - 0.8), 2 * np.sin(p - 0.8)])
    if name == 'Fidget':
        e = np.sin(np.pi * f) ** 2
        shake = np.sin(2 * np.pi * 3 * f) * np.sin(np.pi * f) ** 4
        return np.stack([-30 * e + 4 * shake, -6 * e, -10 * e, 6 * shake])
    if name == 'Attack':
        return track(f, list(ATTACK))
    if name == 'Hit':
        return track(f, [(0.0, 0, 0, 0, 0), (0.3, 14, 10, 14, -6), (0.6, 6, 5, 6, -2), (1.0, 0, 0, 0, 0)])
    if name == 'Death':
        return {s: track(f, list(DEATH) + [(DEATH_SETTLE, *DEAD[s]), (1.0, *DEAD[s])]) for s in SIDES}
    if name == 'Dead':
        return {s: np.tile(np.array(DEAD[s], float)[:, None], (1, len(f))) for s in SIDES}
    raise KeyError(name)


def clip_keys(name, times, gd, G, rest):
    names = [n.get('name') for n in gd['nodes']]
    t = np.asarray(times, float)
    f = (t - t[0]) / max(t[-1] - t[0], 1e-9)
    tr = pose_track(name, f)
    per_side = tr if isinstance(tr, dict) else {s: tr for s in SIDES}
    LAST_REPORT[name] = ' '.join(f'{s}: raise {v[0].min():.0f}..{v[0].max():.0f} sweep {v[1].min():.0f}..'
                                 f'{v[1].max():.0f} fold {v[2].min():.0f}..{v[2].max():.0f}'
                                 for s, v in per_side.items())
    fwd, up = np.array([0, 0, 1.0]), np.array([0, 1.0, 0])
    keys = {}
    for side, sg in SIDES.items():
        r, s, k, w = per_side[side]
        r = r + BASE_RAISE
        per = {1: qmul(qaxis(up, -sg * s), qaxis(fwd, sg * r)),
               2: qmul(qaxis(up, sg * 0.55 * k), qaxis(fwd, sg * 0.6 * w)),
               3: qmul(qaxis(up, sg * 0.45 * k), qaxis(fwd, sg * 0.4 * w - sg * 0.3 * np.maximum(k, 0)))}
        for j in (1, 2, 3):
            ni = names.index(f'Wing_{side}_{j}')
            Rw = rest[ni]
            q_rest = np.array(gd['nodes'][ni].get('rotation', [0, 0, 0, 1]), float)
            out = np.array([qmul(q_rest, matq(Rw.T @ qmat(q) @ Rw)) for q in per[j]])
            for i in range(1, len(out)):
                if np.dot(out[i], out[i - 1]) < 0:
                    out[i] = -out[i]
            keys[f'Wing_{side}_{j}'] = out / np.linalg.norm(out, axis=1, keepdims=True)
    return keys
