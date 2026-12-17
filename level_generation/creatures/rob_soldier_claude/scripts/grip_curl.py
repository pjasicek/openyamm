"""Finger and thumb curl correction for the right hand (grip audit fix, 2026-12-11).

Each segment Bip01 R <Digit><s> (Index..Pinky and Thumb, s = 1..3) may turn by extra angles about three axes taken at
the clip's first key: flex = the digit plane's normal n = (J2 - J1) x (tip - J2) (a positive angle curls further
toward the palm), twist = the segment's own direction (J_s+1 - J_s, the tip for s = 3), swing = flex x twist. In the
segment's frame the axis is R_seg^T axis, and every rotation key of that segment in that clip becomes
q * r(axis_local, angle): a constant offset (the digit keys are constant inside every clip, so nothing new moves).
Angle keys: (digit, s) = flex degrees; (digit, s, 'flex' | 'swing' | 'twist') = degrees about that axis, applied in
the order flex, swing, twist.
"""
import numpy as np

from grip_audit_lib import FINGERS

DIGITS = FINGERS + ('Thumb',)
ORDER = ('flex', 'swing', 'twist')


def axis_angle_quat(axis, deg):
    a = np.radians(deg) / 2
    axis = axis / np.linalg.norm(axis)
    return np.r_[axis * np.sin(a), np.cos(a)]


def qmul(a, b):
    """Hamilton product, (x, y, z, w)."""
    x1, y1, z1, w1 = a
    x2, y2, z2, w2 = b
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])


def local_axes(rig, clip):
    """{(digit, s, axis name): axis in the segment's local frame} at the clip's first key (uncorrected)."""
    m = rig.m
    w = m.world(m.sample(clip, 0.0))
    P0 = rig.body['positions']
    pal = w[m.joints] @ m.inverse_binds
    out = {}
    for f in DIGITS:
        nodes = [rig.names.index(f'Bip01 R {f}{s}') for s in (1, 2, 3)]
        ids = rig.parts[f + '3']
        B = np.einsum('vk,vkij->vij', rig.body['weights'][ids], pal[rig.body['joints'][ids]])
        tipv = np.einsum('vij,vj->vi', B, np.c_[P0[ids], np.ones(len(ids))])[:, :3]
        J = [w[n][:3, 3] for n in nodes]
        tip = tipv[np.argmax(np.linalg.norm(tipv - J[2], axis=1))]
        n = np.cross(J[1] - J[0], tip - J[1])
        n /= np.linalg.norm(n)
        ends = [J[1], J[2], tip]
        for s, node in zip((1, 2, 3), nodes):
            Rw = w[node][:3, :3]
            Rw = Rw / np.linalg.norm(Rw, axis=0, keepdims=True)
            tw = ends[s - 1] - J[s - 1]
            tw /= np.linalg.norm(tw)
            sw = np.cross(n, tw)
            sw /= np.linalg.norm(sw)
            out[(f, s, 'flex')] = Rw.T @ n
            out[(f, s, 'twist')] = Rw.T @ tw
            out[(f, s, 'swing')] = Rw.T @ sw
            out[(f, s)] = out[(f, s, 'flex')]
    return out


def offsets(angles, axes):
    """{(digit, s): quaternion offset} from an angle dict (see module doc)."""
    res = {}
    for f in DIGITS:
        for s in (1, 2, 3):
            q = np.array([0.0, 0.0, 0.0, 1.0])
            deg = angles.get((f, s), 0)
            if deg:
                q = qmul(q, axis_angle_quat(axes[(f, s, 'flex')], deg))
            for ax in ORDER:
                deg = angles.get((f, s, ax), 0)
                if deg:
                    q = qmul(q, axis_angle_quat(axes[(f, s, ax)], deg))
            if not np.allclose(q, [0, 0, 0, 1]):
                res[(f, s)] = q
    return res


def curled_local(rig, clip, t, angles, axes):
    """Model.sample() of a clip time with the offsets applied."""
    local = rig.m.sample(clip, float(t))
    for (f, s), r in offsets(angles, axes).items():
        node = rig.names.index(f'Bip01 R {f}{s}')
        trs = local.setdefault(node, [p.copy() for p in rig.m.rest[node]])
        trs[1] = qmul(trs[1], r)
    return local


def parse(curl_json):
    """{"Index": [a1, a2, a3], "Thumb": {"1": {"flex": a, "swing": b}, ...}} -> angle dict."""
    ang = {}
    for f, v in curl_json.items():
        if isinstance(v, list):
            for s, a in enumerate(v):
                if a:
                    ang[(f, s + 1)] = float(a)
        else:
            for s, axd in v.items():
                for ax, a in axd.items():
                    if a:
                        ang[(f, int(s), ax)] = float(a)
    return ang
