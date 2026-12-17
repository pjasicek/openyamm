"""Procedural tentacle motion for the Eye (TIERS.md: eight thick tentacles hang from the brain's underside and trail it).
Each bone's world direction is set per key, then turned into local rotations along the chain:
- follow: the bone's rest direction in the brain's frame, carried by the brain's rotation some time ago (lag grows
  toward the tip, so the tips trail turns, tilts and lunges);
- gravity: a pull straight down, small while flying, strong once the body falls (Death, Dead);
- drag: against the brain's velocity (the tentacles stream back in a lunge);
- sway: a travelling wave across the chain, whole cycles per loop clip (loops close);
- floor: a bone whose end would go below the floor (plus the tube's radius and 1 cm) is lifted to lie along it.
glTF frame (+Y up). Bone frames: Blender exports each joint with +Y along the bone (checked at load).
Library: make_keys(model, clip, box01, chains, radii) -> (times, {node: (n, 4) quaternions})"""
import numpy as np
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                                'claude_shared', 'floor'))
from glb_pose import quaternion_matrix, matrix_quaternion  # noqa: E402

LOOPS = {'Standing', 'Walking', 'Running', 'Fidget', 'Search', 'Taunt'}
FPS = 30.0
UP = np.array([0.0, 1.0, 0.0])
# per clip: (gravity at the tip, sway amplitude deg at the tip, sway cycles per clip, drag seconds)
STYLE = {'Standing': (0.25, 9, 1, 0.15), 'Fidget': (0.25, 12, 2, 0.15), 'Walking': (0.25, 12, 1, 0.25),
         'Running': (0.3, 14, 2, 0.3), 'Search': (0.25, 10, 2, 0.15), 'Taunt': (0.25, 14, 2, 0.2),
         'AttackMelee': (0.25, 8, 1, 0.3), 'AttackMelee2': (0.25, 8, 1, 0.3), 'AttackRanged': (0.25, 8, 1, 0.3),
         'Hit': (0.25, 6, 1, 0.3), 'Hit2': (0.25, 6, 1, 0.3), 'Death': (0.25, 6, 1, 0.3),
         'Death2': (0.25, 6, 1, 0.3), 'Dead': (1.6, 0, 0, 0.0)}
BAND = 0.12                                  # soft floor contact band (m)
FALL = {'Death': 0.45, 'Death2': 0.45}       # gravity ramps to the Dead value from this fraction of the clip


def rot_between(a, b):
    a = a / np.linalg.norm(a)
    b = b / np.linalg.norm(b)
    v = np.cross(a, b)
    c = float(np.dot(a, b))
    s = np.linalg.norm(v)
    if s < 1e-9:
        if c > 0:
            return np.eye(3)
        axis = np.cross(a, [1.0, 0, 0])
        if np.linalg.norm(axis) < 1e-6:
            axis = np.cross(a, [0, 0, 1.0])
        return axis_angle(axis / np.linalg.norm(axis), np.pi)
    vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + vx + vx @ vx * ((1 - c) / s ** 2)


def axis_angle(axis, ang):
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * K @ K


def make_keys(model, clip, box01, chains, radii, style=None):
    """chains: per tentacle, the joint node indices root to tip; radii: per tentacle, the tube radius at each bone's
    end. Returns uniform key times and per-joint quaternions."""
    times_all = model.clip_times(clip)
    dur = float(times_all[-1])
    n = max(2, int(round(dur * FPS)) + 1)
    times = np.linspace(0.0, dur, n)
    loop = clip in LOOPS
    grav, sway, cycles, drag = (style or {}).get(clip, STYLE.get(clip, (0.25, 8, 1, 0.2)))
    rest_world = model.world({})

    cache = {}

    def brain_at(t):
        if loop:
            t = t % dur if dur > 0 else 0.0
        else:
            t = min(max(t, 0.0), dur)
        key = round(t, 5)
        if key not in cache:
            cache[key] = model.world(model.sample(clip, t))[box01]
        return cache[key]

    # rest data per bone: brain-local direction, length, rest local rotation
    Bw0 = rest_world[box01]
    chain_rest = []
    for k, chain in enumerate(chains):
        bones = []
        for b, node in enumerate(chain):
            W = rest_world[node]
            head = W[:3, 3]
            if b + 1 < len(chain):
                tail = rest_world[chain[b + 1]][:3, 3]
            else:
                tail = head + W[:3, :3] @ np.array([0, bones[-1]['len'] if bones else 0.2, 0])
            d = tail - head
            L = float(np.linalg.norm(d))
            yax = W[:3, :3] @ np.array([0, 1.0, 0])
            assert np.dot(yax / np.linalg.norm(yax), d / L) > 0.99, ('bone +Y is not along the bone', k, b)
            bones.append({'node': node, 'len': L, 'dir_b': Bw0[:3, :3].T @ (d / L),
                          'q_rest': model.rest[node][1]})
        chain_rest.append(bones)

    out = {b['node']: np.zeros((n, 4)) for bones in chain_rest for b in bones}
    prev_pos = None
    for i, t in enumerate(times):
        Bt = brain_at(t)
        Bdt = brain_at(t - 0.15)       # velocity over 0.15 s (smoothed)
        vel = (Bt[:3, 3] - Bdt[:3, 3]) / 0.15
        f = t / dur if dur > 0 else 0.0
        g_now = grav
        fall = 1.0 if clip == 'Dead' else 0.0
        if clip in FALL:
            s = np.clip((f - FALL[clip]) / (1 - FALL[clip]), 0, 1)
            fall = s * s * (3 - 2 * s)
            g_now = grav + (STYLE['Dead'][0] - grav) * fall
        # on the floor the tentacles fan out in a half star away from the body instead of lying in one bundle
        bundle = Bt[:3, :3] @ np.mean([bones[-1]['dir_b'] for bones in chain_rest], 0)
        bundle = np.array([bundle[0], 0.0, bundle[2]])
        bundle = bundle / np.linalg.norm(bundle) if np.linalg.norm(bundle) > 1e-6 else np.array([0, 0, 1.0])
        for k, bones in enumerate(chain_rest):
            nb = len(bones)
            phase = 2 * np.pi * k / len(chain_rest) * 1.7
            # fan slot by the tentacle's side of the bundle (its rest outward direction under the brain)
            side_k = Bt[:3, :3] @ bones[-1]['dir_b']
            ang = np.arctan2(np.cross(bundle, side_k)[1], np.dot(bundle, side_k))
            fan = axis_angle(UP, np.clip(ang * 3.0, -1.6, 1.6)) @ bundle
            P = Bt[:3, :3]                    # parent world rotation of bone 0 is the brain's
            # head of bone 0 from the rest offset under the brain (connected chain: children follow)
            local0 = np.linalg.inv(rest_world[box01]) @ rest_world[bones[0]['node']]
            head = (Bt @ local0)[:3, 3]
            for b, bone in enumerate(bones):
                u = (b + 0.5) / nb
                lag = 0.04 + 0.1 * u
                Bl = brain_at(t - lag)
                d = Bl[:3, :3] @ bone['dir_b']
                d = d + (-UP) * g_now * u
                d = d + fan * 1.2 * fall * u
                dv = -drag * u * vel
                dv[1] *= 0.3                   # a fall or a rise streams the tentacles only a little
                if np.linalg.norm(dv) > 0.6:
                    dv *= 0.6 / np.linalg.norm(dv)
                d = d + dv
                d = d / np.linalg.norm(d)
                if sway and cycles:
                    w = 2 * np.pi * cycles * f - 2.2 * u + phase
                    amp = np.radians(sway) * (0.25 + 0.75 * u)
                    side = np.cross(d, UP)
                    if np.linalg.norm(side) < 1e-6:
                        side = np.array([1.0, 0, 0])
                    side /= np.linalg.norm(side)
                    fwd = np.cross(side, d)
                    d = axis_angle(fwd, amp * np.sin(w)) @ axis_angle(side, 0.6 * amp * np.cos(w)) @ d
                # floor: the end of the bone stays above the tube's radius + 1 cm
                # soft contact: within BAND above the limit the end eases onto it (smooth, never below)
                lim = radii[k][b] + 0.01
                end_y = head[1] + bone['len'] * d[1]
                if end_y < lim + BAND:
                    end_s = lim + BAND * np.exp((end_y - lim - BAND) / BAND)
                    need = np.clip((end_s - head[1]) / bone['len'], -1.0, 1.0)
                    # lie along the floor away from the body: the bone's own heading plus the tentacle's outward one
                    outw = Bt[:3, :3] @ bone['dir_b']
                    h = np.array([d[0], 0.0, d[2]]) + 0.3 * np.array([outw[0], 0.0, outw[2]])
                    if np.linalg.norm(h) < 1e-6:
                        h = np.array([1.0, 0, 0])
                    h = h / np.linalg.norm(h)
                    d = h * np.sqrt(max(0.0, 1 - need ** 2)) + UP * need
                # local rotation: minimal turn of the bone's rest +Y (under the current parent) onto d
                R_rest = quaternion_matrix(bone['q_rest'])[:3, :3]
                y0 = P @ R_rest @ np.array([0, 1.0, 0])
                D = rot_between(y0, d)
                W = D @ P @ R_rest
                q = matrix_quaternion(np.vstack([np.hstack([P.T @ W, np.zeros((3, 1))]), [0, 0, 0, 1]]))
                if i and np.dot(q, out[bone['node']][i - 1]) < 0:
                    q = -q
                out[bone['node']][i] = q
                P = W
                head = head + bone['len'] * d
    return times, out
