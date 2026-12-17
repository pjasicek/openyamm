"""Helpers of the procedural wing motion (copied from rob_blooddrinker_claude/scripts/wing_motion.py): quaternions
(x, y, z, w), rest world rotations of a glTF document's nodes, eased key tracks and a looping wing beat."""
import numpy as np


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
    wave = 0.45 * amp * np.cos(p - 1.1) - 0.45 * amp * np.cos(p)
    fold = fold_amp * (0.5 + 0.5 * np.sin(p))
    sweep = sweep_amp * np.sin(p)
    return np.stack([raise_, sweep, fold, wave])
