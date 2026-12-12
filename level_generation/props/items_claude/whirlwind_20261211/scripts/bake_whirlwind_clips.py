#!/usr/bin/env python3
"""Bake the Whirlwind spin into a first-person arms GLB (README.md, devdocs/solo_action/WEAPONS.md).

    bake_whirlwind_clips.py <in.glb> <in.textkeys.json> <out.glb> <out.textkeys.json>

The Barbarian's Whirlwind spins him once every half second. The engine's eye looks straight ahead whatever the body
does (it follows only Camera01's position), so a spin is shown the way the eye would see it: each held weapon goes
once round a horizontal circle about the chest per clip. The front half of the circle is the visible sweep, the
weapon carried flat at arm's length from the right edge of the view through the crosshair to the left edge, its edge
leading and its blade trailing 60 degrees behind the radius (seen broadside, not end on); the back half passes low
behind the body, out of view, and brings it round to the right again. The weapon goes slower through the front than
behind, so one weapon is on screen for about a third of the clip, two for half, and the clip ends where it begins: the
engine plays it once per spin, back to back.

Clips (0.5 s, 60 frames a second; Hit where the leading weapon crosses the crosshair; Blend: 3 for a quick start):
- dualwhirlwind: a weapon in each hand, the left half a turn behind the right (arms spread as a dervish's): two
  sweeps per spin, one by each blade.
- onehandwhirlwind: the same motion, the weapon in the right hand and the empty left fist (no shield is drawn).
- handtohandwhirlwind: both fists (also what the bow, crossbow and staff sets fall back to).
- twohandwhirlwind: both hands on the hilt (Oblivion's two-handed grip, from twohandidle), one sweep per spin.
- polewhirlwind: both hands near the butt of a pole (the pole set's grip), the head far out.

Each arm is the crossbow bake's two-bone solve onto its hand's target (crossbow_set_20261114); the body (spine, neck,
Camera01) is the set's idle at its first frame, the chest turned toward the leading weapon as it passes.

The input must not hold whirlwind clips: bake from the pole set's output (crossbow_set_20261114/scripts/rebake_arms.sh
runs every bake from the pristine arms). Every existing clip, mesh, skin and texture is copied byte for byte. numpy
only.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'dual_wield_20261114', 'scripts'))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'crossbow_set_20261114', 'scripts'))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pole_set_20261114', 'scripts'))
from bake_dual_clips import Arms, Writer, load_glb, save_glb  # noqa: E402
from bake_crossbow_clips import rot_y  # noqa: E402
from bake_pole_clips import LEFT_GRIP, PoleRig, segment_distance  # noqa: E402

FPS = 60.0
SPIN = 0.5
SUFFIX = 'whirlwind'
# The circle's centre in the eye's axes (right +X, up +Y, back +Z): the chest, between the shoulders.
PIVOT = np.array([0.0, -12.0, 6.0])
# Where the weapon is at the clip's start (and end): round to the right and a little behind, out of view, so the
# first sweep comes in from the right edge once the clip has blended in from the idle.
START = -112.0
# The weapon goes this many times faster behind the body than through the front.
BACK_PACE = 2.4
VERTICAL_FOV = 60.0
ASPECT = 16.0 / 9.0


class Ring:
    """One hand's circle: at angle phi (0: straight ahead, positive: to the left) the hand at radius and height round
    PIVOT, the blade pointing out along the radius, trailing `lag` degrees behind it and pitched `pitch` degrees up.
    Through the front (|phi| < 90) the hand is at chest height at arm's length and the blade flat; behind, it drops to
    the waist, close in, the blade pointing down: out of view."""

    def __init__(self, radius=30.0, height=6.0, lag=60.0, pitch=6.0, roll=0.0, back_radius=17.0, back_height=-30.0,
                 back_pitch=-55.0, back_lag=10.0, back_roll=0.0):
        self.front = (radius, height, lag, pitch, roll)
        self.back = (back_radius, back_height, back_lag, back_pitch, back_roll)

    def at(self, phi):
        g = front_share(phi)
        radius, height, lag, pitch, roll = (b + (f - b) * g for f, b in zip(self.front, self.back))
        a = math.radians(phi)
        out = np.array([-math.sin(a), 0.0, -math.cos(a)])
        ahead = np.array([-math.cos(a), 0.0, math.sin(a)])
        lag, pitch = math.radians(lag), math.radians(pitch)
        blade = (math.cos(lag) * out - math.sin(lag) * ahead) * math.cos(pitch) + np.array([0.0, math.sin(pitch), 0.0])
        blade /= np.linalg.norm(blade)
        edge = ahead - blade * (ahead @ blade)
        edge /= np.linalg.norm(edge)
        # Rolled about the blade (positive: the leading edge down), so the eye sees some of the flat.
        r = math.radians(roll)
        edge = edge * math.cos(r) - np.cross(blade, edge) * math.sin(r)
        frame = np.eye(4)
        # The Weapon node's axes: the edge (+X) leading, the blade (+Y) out, the flat (+Z) down.
        frame[:3, :3] = np.column_stack([edge, blade, np.cross(edge, blade)])
        frame[:3, 3] = PIVOT + radius * out + np.array([0.0, height, 0.0])
        return frame


def front_share(phi):
    """1 through the front of the circle, 0 behind it, smooth (the change happens beside the body, out of view)."""
    c = math.cos(math.radians(phi))
    x = min(max((c + 0.25) / 0.75, 0.0), 1.0)
    return x * x * (3 - 2 * x)


class Timing:
    """The angle of the leading weapon over one spin: once round from START, BACK_PACE times faster behind than in
    front, eased smoothly between (the pace is a smooth function of the angle, so the loop has no seam)."""

    def __init__(self):
        phis = np.linspace(START, START + 360.0, 3601)
        # Seconds per degree: high through the front (slow), low behind.
        cost = np.array([1.0 / BACK_PACE + (1.0 - 1.0 / BACK_PACE) * ((1 + math.cos(math.radians(p))) / 2) ** 1.5
                         for p in phis])
        seconds = np.concatenate([[0.0], np.cumsum((cost[1:] + cost[:-1]) / 2 * np.diff(phis))])
        self.phis, self.seconds = phis, seconds / seconds[-1] * SPIN

    def phi(self, t):
        return float(np.interp(t % SPIN if t < SPIN else SPIN, self.seconds, self.phis))

    def time_of(self, phi):
        return float(np.interp(phi, self.phis, self.seconds))


class Spin:
    """The pose at t for the rig: per hand its weapon frame (or None), the chest's twist and the elbow poles."""

    def __init__(self, right, left, twist, pole_r, pole_l):
        self.right, self.left = right, left
        self.twist = twist
        self.pole_r, self.pole_l = np.array(pole_r, float), np.array(pole_l, float)


class SpinRig(PoleRig):
    """The pole bake's rig (the crossbow bake's arm solve and chest twist) with each hand's target from its weapon
    frame: the right hand's Weapon node on it; the left hand's OffHandWeapon node on its own frame, or, with both hands
    on one weapon, the left fist on the hilt (two-handed: where twohandidle holds it) or up the shaft (pole)."""

    def __init__(self, arms, grip_right, grip_left):
        super().__init__(arms)
        self.off_local = self.rest_local('OffHandWeapon')
        self.grip = {'R': grip_right, 'L': grip_left}
        idle = arms.world(arms.local('twohandidle', 0.0))
        self.two_hand_left = np.linalg.inv(idle[arms.index['Weapon']]) @ idle[arms.index['Torch']]
        self.mode = 'apart'

    def hand_targets(self, eye, pose):
        def world(frame):
            m = frame.copy()
            m[:3, 3] += eye
            return m

        weapon = world(pose.right)
        right = weapon @ np.linalg.inv(self.weapon_local)
        if self.mode == 'apart':
            left = world(pose.left) @ np.linalg.inv(self.off_local)
        elif self.mode == 'twohand':
            left = weapon @ self.two_hand_left @ np.linalg.inv(self.torch_local)
        else:
            # The pole set's left fist on the shaft (its sweeps' grip and roll: 325 degrees about the shaft).
            on_shaft = np.eye(4)
            on_shaft[:3, :3] = rot_y(325.0) @ LEFT_GRIP
            on_shaft[:3, 3] = (0.0, POLE_REACH, 0.0)
            left = weapon @ on_shaft @ np.linalg.inv(self.torch_local)
        return right, left


# The left fist this far up a pole's shaft from the right palm: close, so the pole is swung from its butt end.
POLE_REACH = 13.0
# A pole's axe blade is its -X side (the pole set's frame): turned half round about the shaft, so it leads too.
HALF_TURN = np.diag([-1.0, 1.0, -1.0, 1.0])
TWIST = 22.0


def plan():
    """(set, body clip, rig mode, finger sources (R, L), rings (R, L or None))."""
    apart = Ring(roll=-40.0)
    # Both hands on one hilt: a little closer in, so both arms reach the grip across the body.
    together = Ring(radius=29.0, height=1.0, roll=-30.0)
    pole = Ring(radius=27.0, height=1.0, lag=50.0, roll=-30.0)
    return [
        ('dual', 'onehandidle', 'apart', (('onehandidle', 0.0), ('dualidle', 0.0)), (apart, apart)),
        ('onehand', 'onehandidle', 'apart', (('onehandidle', 0.0), ('handtohandidle', 0.0)), (apart, apart)),
        ('handtohand', 'handtohandidle', 'apart', (('handtohandidle', 0.0), ('handtohandidle', 0.0)), (apart, apart)),
        ('twohand', 'twohandidle', 'twohand', (('twohandidle', 0.0), ('twohandidle', 0.0)), (together, None)),
        ('pole', 'twohandidle', 'pole', (('onehandidle', 0.0), ('bowattack', 1.37)), (pole, None)),
    ]


def spin_at(timing, rings, mode, t):
    phi = timing.phi(t)
    right = rings[0].at(phi)
    if mode == 'pole':
        right = right @ HALF_TURN
    left = rings[1].at(phi + 180.0) if rings[1] is not None else None
    # The chest turns toward the leading weapon as it passes (positive twist: the left shoulder forward).
    twist = -TWIST * math.sin(math.radians(phi)) * front_share(phi)
    if left is not None:
        twist += TWIST * math.sin(math.radians(phi)) * front_share(phi + 180.0)
    # The elbows down and out, the crossing arm's a little more forward.
    return Spin(right, left, twist, (0.5, -1.0, 0.1), (-0.5, -1.0, 0.1))


def bake_clip(rig, body_clip, timing, rings, mode):
    arms = rig.arms
    frames = int(math.ceil(SPIN * FPS - 1e-6))
    times = np.array([min(k / FPS, SPIN) for k in range(frames + 1)])
    count = len(arms.nodes)
    out_t = np.zeros((len(times), count, 3))
    out_q = np.zeros((len(times), count, 4))
    out_s = np.zeros((len(times), count, 3))
    worst = {'R': (0.0, 0.0), 'L': (0.0, 0.0)}
    body = arms.local(body_clip, 0.0)
    for f, t in enumerate(times):
        spin = spin_at(timing, rings, mode, t)
        pose, misses = rig.solve(body, spin)
        # Only misses while the hand is in front count: behind the body the arm cannot follow, out of view.
        for s, ring_phi in (('R', timing.phi(t)), ('L', timing.phi(t) + 180.0 if mode == 'apart' else timing.phi(t))):
            if front_share(ring_phi) > 0.5:
                worst[s] = max(worst[s], (misses[s], float(t)))
        out_t[f], out_q[f], out_s[f] = pose[0], pose[1], pose[2]
    # The last frame is the first: the loop has no seam (the same pose; same quaternion hemisphere).
    for f in range(1, len(times)):
        flip = np.sum(out_q[f] * out_q[f - 1], axis=1) < 0
        out_q[f][flip] *= -1
    return times, out_t, out_q, out_s, worst


def screen(point):
    """Normalised device coordinates of an eye-relative point (None behind the eye)."""
    x, y, z = point
    if z > -1.0:
        return None
    tan = math.tan(math.radians(VERTICAL_FOV / 2))
    return x / -z / (tan * ASPECT), y / -z / tan


def gates(arms, name, mode, blade=67.0):
    """On the written clip, four samples a frame: the closest approach of the blades (and forearms) to the eye; with
    a weapon in each hand, of the two blades; the right blade's screen x over the spin (the sweep) and the share of
    the spin some blade is on screen; the seam (first and last frame)."""
    idx = arms.index
    nodes = ['Weapon'] + (['OffHandWeapon'] if mode == 'apart' else [])
    eye_clear, blades_clear, shown, samples, path = 1e9, 1e9, 0, 0, []
    for t in np.linspace(0.0, SPIN, int(SPIN * 240.0) + 1):
        w = arms.world(arms.local(name, t))
        eye = w[idx['Camera01']][:3, 3]
        segments = []
        for node in nodes:
            m = w[idx[node]]
            axis = m[:3, 1] / np.linalg.norm(m[:3, 1])
            segments.append((m[:3, 3], m[:3, 3] + axis * blade))
        for s in 'RL':
            eye_clear = min(eye_clear, segment_distance(w[idx[f'Bip01 {s} Forearm']][:3, 3],
                                                        w[idx[f'Bip01 {s} Hand']][:3, 3], eye))
        for p, q in segments:
            eye_clear = min(eye_clear, segment_distance(p, q, eye))
        if len(segments) == 2:
            (p, q), (r, u) = segments
            blades_clear = min(blades_clear, min(segment_distance(p, q, x) for x in np.linspace(r, u, 12)))
        on = False
        for k, (p, q) in enumerate(segments):
            for along in np.linspace(0.3, 1.0, 5):
                ndc = screen(p + (q - p) * along - eye)
                if ndc is not None and abs(ndc[0]) <= 1.0 and abs(ndc[1]) <= 1.0:
                    on = True
            if k == 0:
                ndc = screen((p + q) / 2 - eye)
                path.append(None if ndc is None or abs(ndc[0]) > 1.5 or abs(ndc[1]) > 1.5 else round(ndc[0], 2))
        shown += on
        samples += 1
    first = arms.world(arms.local(name, 0.0))
    last = arms.world(arms.local(name, SPIN))
    seam = float(np.abs(first[:, :3, 3] - last[:, :3, 3]).max())
    return eye_clear, blades_clear, shown / samples, path, seam


def main():
    if len(sys.argv) != 5:
        print(__doc__)
        return 2
    in_glb, in_keys, out_glb, out_keys = sys.argv[1:]
    if os.path.abspath(out_glb) == os.path.abspath(in_glb):
        print('write the output to another file than the input')
        return 1
    j, blob = load_glb(in_glb)
    textkeys = json.load(open(in_keys))
    if any(a['name'].endswith(SUFFIX) for a in j.get('animations', [])):
        print(f'{in_glb} already holds whirlwind clips: bake from the pole set output (rebake_arms.sh)')
        return 1
    arms = Arms(j, blob)
    timing = Timing()
    hit = timing.time_of(360.0 if START > 0 else 0.0)
    writer = Writer(j, blob)
    baked = []
    for kit, body, mode, fingers, rings in plan():
        rig = SpinRig(arms, arms.local(*fingers[0]), arms.local(*fingers[1]))
        rig.mode = mode
        times, out_t, out_q, out_s, worst = bake_clip(rig, body, timing, rings, mode)
        name = kit + SUFFIX
        writer.animation(name, arms, times, out_t, out_q, out_s)
        keys = [[0.0333, 'Blend: 3'], [round(hit, 4), 'Hit']]
        textkeys[name] = {'length': SPIN, 'keys': [[0.0, 'start']] + keys + [[SPIN, 'end']]}
        baked.append((name, mode, len(times), worst, keys))
    save_glb(out_glb, j, writer.blob)
    with open(out_keys, 'w') as stream:
        json.dump(textkeys, stream, indent=1)
    out = Arms(*load_glb(out_glb))
    for name, mode, frames, worst, keys in baked:
        eye_clear, blades_clear, shown, path, seam = gates(out, name, mode)
        sweep = [x for x in path[::6]]
        print(f'{name}: {SPIN:.3f} s, {frames} frames, wrist miss in front R {worst["R"][0]:.2f} at '
              f'{worst["R"][1]:.2f} s L {worst["L"][0]:.2f} at {worst["L"][1]:.2f} s, eye clearance {eye_clear:.1f}'
              f'{", blades apart %.1f" % blades_clear if blades_clear < 1e8 else ""}, a blade on screen '
              f'{shown * 100:.0f} % of the spin, seam {seam:.4f}, keys {keys}')
        print(f'  right blade screen x every 1/40 s: {sweep}')
    print(f'wrote {out_glb} ({len(j["animations"])} clips) and {out_keys}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
