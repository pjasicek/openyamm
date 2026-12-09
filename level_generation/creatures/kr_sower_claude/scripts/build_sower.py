"""Line C-14: the Sower (kr_sower.glb), a Gardener tripod with a seed bowl (b01, `source/concept_crop.png`), built in
Blender on Kore's rigid route (kr_shared/rigid.py, the Pruner's template). Run through
`kr_shared/bl.sh kr_sower_claude build_sower.py <version>`.

Parts (metres, faces -Y, left is +X, feet on z = 0), one bone each, rigid (nine bones with Root):
  Body        the ceramic ball, the eye rim, the dark bronze underside works and the hip balls, the neck collar
  Bowl        the seed bowl on its collar, the seed mound inside (pivot at the collar: it tips for the lob)
  Thigh_1..3  hip to knee, with the knee ball; Shin_1..3 knee to the bronze foot tip. Leg 1 points forward (-Y),
              legs 2 and 3 back-left and back-right (120 degrees apart)
The lens (its own material Sower_Eye: flat emissive, not painted) rides on Body.
Legs move by two-bone IK every frame (feet planted while the body bobs, a wave gait: one foot in the air at a time).
Clips (24 fps): Standing 2.0 s, Fidget 2.0 s (it turns to look about, feet planted), Walking 0.583 s, Running 0.458 s,
Attack 1.25 s (crouch, spring, the bowl flings forward: release at 0.60 s from Socket_Bowl, the KRSeedPod lob; also
its melee), Hit 0.5 s, Death 1.29 s (the legs splay, the ball drops onto its belly, the bowl tips over and spills;
on the floor from 0.8 s), Dead (Death's last pose held 1 s). Floor rules from rigid.key_clips (living rest Standing).

sower_v1 (2026-12-05) had spindly legs beside b01's ceramic plates; sower_v2 thickens the plates and balls; sower_v3
keeps v2's geometry (layout_v1 and its paint) and lengthens the gait for the row's speeds (Walking 0.583 s, Running
0.458 s; scripts/swap_clips.py moves its clips into the layout's blend).

Writes work/<version>/: rigged.blend (the layout input), sower_raw.glb, report.json, clay_<view>.png (the five
master views, grey clay with a cyan lens) and clip_<clip>_<frame>.png (frames on a floor plane).
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'kr_shared'))
import rigid as R  # noqa: E402

version = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'sower_v1'
work = PROJECT / 'work' / version
work.mkdir(parents=True, exist_ok=True)
R.reset()

BODY_C = Vector((0, 0, 0.50))
BODY_R = 0.17
EYE = Vector((0, -0.150, 0.525))
NECK_TOP = Vector((0, 0, 0.745))               # the Bowl's pivot
AZIMUTH = (-90.0, 30.0, 150.0)                 # leg 1 forward, 2 back-left (+X), 3 back-right
DIRS = [Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)) for a in AZIMUTH]
HIP = [BODY_C + 0.11 * d + Vector((0, 0, -0.10)) for d in DIRS]
KNEE = [0.30 * d + Vector((0, 0, 0.36)) for d in DIRS]
FOOT = [0.34 * d for d in DIRS]
parts = []


def vertical(obj, at):
    """A revolve built along Y stood upright (Y -> Z) at a point."""
    R.transform(obj, Matrix.Translation(at) @ R.rot('X', 90))


def along(obj, start, end):
    """A revolve built along Y laid from start to end."""
    d = (end - start).normalized()
    side = d.cross(Vector((0, 0, 1)))
    side = side.normalized() if side.length > 1e-6 else Vector((1, 0, 0))
    R.transform(obj, R.frame(start, side, d))


# Body: the ball, the eye rim, the underside works, the hip balls, the neck collar.
ball = R.sphere('ball', BODY_R, 18, 12)
R.transform(ball, Matrix.Translation(BODY_C) @ Matrix.Diagonal((1, 1, 0.95, 1)))
parts.append((ball, 'Body', 0))
rim = R.torus('eye_rim', 0.064, 0.014, segments=16, ring=6)
R.transform(rim, Matrix.Translation(EYE + Vector((0, -0.004, 0))) @ R.rot('X', 90))
parts.append((rim, 'Body', 0))
works = R.revolve('works', [(0.0, 0.0), (0.0, 0.105), (0.03, 0.115), (0.07, 0.10), (0.09, 0.0)], segments=14)
vertical(works, Vector((0, 0, 0.315)))
parts.append((works, 'Body', 0))
for i, hip in enumerate(HIP):
    ball_joint = R.sphere(f'hip_{i + 1}', 0.058, 10, 6)
    R.transform(ball_joint, Matrix.Translation(hip))
    parts.append((ball_joint, 'Body', 0))
collar = R.revolve('collar', [(0.0, 0.0), (0.0, 0.085), (0.02, 0.09), (0.035, 0.072), (0.06, 0.066), (0.075, 0.0)],
                   segments=14)
vertical(collar, Vector((0, 0, NECK_TOP.z - 0.075)))
parts.append((collar, 'Body', 0))
collar_ring = R.torus('collar_ring', 0.074, 0.012, segments=14, ring=6)
R.transform(collar_ring, Matrix.Translation(NECK_TOP + Vector((0, 0, -0.045))))
parts.append((collar_ring, 'Body', 0))

# Eye: the lens, a flattened half-buried sphere in the ball's front.
lens = R.sphere('lens', 0.056, 12, 8)
R.transform(lens, Matrix.Translation(EYE) @ Matrix.Diagonal((1, 0.45, 1, 1)))
parts.append((lens, 'Body', 1))

# Bowl: a base ring on the collar, the open ceramic bowl (thick wall), the seed mound.
base = R.revolve('bowl_base', [(0.0, 0.0), (0.0, 0.08), (0.03, 0.09), (0.045, 0.0)], segments=16)
vertical(base, NECK_TOP)
parts.append((base, 'Bowl', 0))
bowl = R.revolve('bowl', [(0.0, 0.0), (0.0, 0.09), (0.03, 0.16), (0.08, 0.225), (0.15, 0.262), (0.205, 0.272)],
                 segments=20, cap_start=True, cap_end=False)
R.solidify(bowl, 0.022, offset=-1.0)
R.bevel(bowl, 0.005, 1)
vertical(bowl, NECK_TOP + Vector((0, 0, 0.035)))
parts.append((bowl, 'Bowl', 0))
mound = R.revolve('seeds', [(0.0, 0.248), (0.02, 0.236), (0.045, 0.19), (0.07, 0.11), (0.085, 0.0)], segments=20)
vertical(mound, NECK_TOP + Vector((0, 0, 0.035 + 0.165)))
parts.append((mound, 'Bowl', 0))

# Legs: thigh (hip to knee, a flattened plate with the knee ball), shin (knee to the bronze foot tip).
for i in range(3):
    thigh = R.revolve(f'thigh_{i + 1}', [(-0.02, 0.0), (-0.02, 0.07), (0.03, 0.09), (0.12, 0.085), (0.19, 0.07),
                                          (0.21, 0.0)], segments=12, xscale=0.8)
    along(thigh, HIP[i], KNEE[i])
    parts.append((thigh, f'Thigh_{i + 1}', 0))
    knee_ball = R.sphere(f'knee_{i + 1}', 0.062, 10, 6)
    R.transform(knee_ball, Matrix.Translation(KNEE[i]))
    parts.append((knee_ball, f'Thigh_{i + 1}', 0))
    shin_len = (FOOT[i] - KNEE[i]).length
    shin = R.revolve(f'shin_{i + 1}', [(0.0, 0.0), (0.0, 0.068), (0.04, 0.08), (0.16, 0.074),
                                        (shin_len - 0.09, 0.052), (shin_len - 0.07, 0.0)], segments=12, xscale=0.75)
    along(shin, KNEE[i], FOOT[i])
    parts.append((shin, f'Shin_{i + 1}', 0))
    tip = R.revolve(f'foot_{i + 1}', [(0.0, 0.0), (0.0, 0.05), (0.04, 0.045), (0.08, 0.02), (0.085, 0.0)],
                    segments=12)
    along(tip, FOOT[i] + (KNEE[i] - FOOT[i]).normalized() * 0.085, FOOT[i])
    parts.append((tip, f'Shin_{i + 1}', 0))

BONES = {'Root': ((0, 0, 0), None), 'Body': (tuple(BODY_C), 'Root'), 'Bowl': (tuple(NECK_TOP), 'Body')}
for i in range(3):
    BONES[f'Thigh_{i + 1}'] = (tuple(HIP[i]), 'Body')
    BONES[f'Shin_{i + 1}'] = (tuple(KNEE[i]), f'Thigh_{i + 1}')
rig, body = R.assemble('Sower', parts, BONES, material_names=('Sower_Body', 'Sower_Eye'))
R.add_socket(rig, 'Socket_Eye', 'Body', EYE + Vector((0, -0.03, 0)))
R.add_socket(rig, 'Socket_Bowl', 'Bowl', NECK_TOP + Vector((0, 0, 0.25)))


# ------------------------------------------------------------------------------------------------ clips
def leg_ik(i, body_motion, foot):
    """Thigh and shin local motions that put leg i's foot at `foot` (root frame) under the body's motion."""
    target = body_motion.inverted() @ foot
    hip, knee, rest_foot = HIP[i], KNEE[i], FOOT[i]
    a, b = (knee - hip).length, (rest_foot - knee).length
    reach = target - hip
    d = min(max(reach.length, abs(a - b) + 1e-4), a + b - 1e-4)
    u = reach.normalized()
    bend = (knee - hip) - (knee - hip).dot(u) * u
    if bend.length < 1e-6:
        bend = Vector((0, 0, 1))
    bend.normalize()
    cos_a = (a * a + d * d - b * b) / (2 * a * d)
    new_knee = hip + a * (cos_a * u + math.sqrt(max(0.0, 1 - cos_a * cos_a)) * bend)
    thigh = R.about(hip, (knee - hip).rotation_difference(new_knee - hip).to_matrix().to_4x4())
    local_target = thigh.inverted() @ target
    shin = R.about(knee, (rest_foot - knee).rotation_difference(local_target - knee).to_matrix().to_4x4())
    return thigh, shin


def pose(body=(0, 0, 0), pitch=0.0, roll=0.0, yaw=0.0, bowl_pitch=0.0, bowl_roll=0.0, feet=None):
    """Local motions (degrees; body translation in metres); feet: three foot points in the root frame."""
    motion = R.about(BODY_C, R.rot('Z', yaw) @ R.rot('X', pitch) @ R.rot('Y', roll), body)
    out = {'Body': motion, 'Bowl': R.about(NECK_TOP, R.rot('X', bowl_pitch) @ R.rot('Y', bowl_roll))}
    for i in range(3):
        out[f'Thigh_{i + 1}'], out[f'Shin_{i + 1}'] = leg_ik(i, motion, feet[i] if feet else FOOT[i])
    return out


def standing(t):
    w = 2 * math.pi * t / 2.0
    return pose(body=(0, 0, 0.008 * math.sin(w)), pitch=1.2 * math.sin(w + 0.6), bowl_pitch=1.8 * math.sin(w + 1.4),
                bowl_roll=1.2 * math.sin(w + 2.1))


def fidget(t):
    k = R.keyed
    yaw = k(t, [(0, 0), (0.45, 22), (0.9, 22), (1.4, -14), (1.75, -14), (2.0, 0)])
    return pose(body=(0, 0, 0.006 * math.sin(2 * math.pi * t)), yaw=yaw, pitch=k(t, [(0, 0), (0.5, -4), (1.5, -3),
                                                                                      (2.0, 0)]),
                bowl_roll=k(t, [(0, 0), (0.5, -3), (1.4, 3), (2.0, 0)]))


def gait(t, period, stride, lift, bob):
    """A wave gait: each foot swings for a third of the cycle (leg 1, then 2, then 3) and slides back in stance."""
    feet = []
    for i in range(3):
        u = (t / period - i / 3.0) % 1.0
        if u < 1 / 3:                        # swing: from +stride/2 (behind) forward to -stride/2, raised
            s = R.smoothstep(u * 3)
            offset, up = stride * (0.5 - s), lift * math.sin(math.pi * u * 3)
        else:                                # stance: slides back from -stride/2 to +stride/2
            s = (u - 1 / 3) * 1.5
            offset, up = stride * (s - 0.5), 0.0
        feet.append(FOOT[i] + Vector((0, offset, up)))
    w = 2 * math.pi * 3 * t / period
    return pose(body=(0, 0, bob * math.cos(w)), pitch=1.5, roll=2.5 * math.sin(2 * math.pi * t / period),
                bowl_pitch=-2.5 * math.cos(w + 0.7), bowl_roll=2.0 * math.sin(2 * math.pi * t / period + 0.9),
                feet=feet)


# sower_v3: the binding's stride is the body's travel per cycle (1.5 x the stance slide), played at the row's speed
# 160 (wander) and 320 (pursuit) at about 1.1 and 1.45 times the clip's rate (gait_rate [0.8, 1.5]); v2's 1.2 s walk
# travelled 0.33 and would have skated its feet at 3.6 times.
WALK_PERIOD, WALK_SLIDE = 14 / 24, 0.34
RUN_PERIOD, RUN_SLIDE = 11 / 24, 0.40


def walking(t):
    return gait(t, WALK_PERIOD, WALK_SLIDE, 0.07, 0.012)


def running(t):
    return gait(t, RUN_PERIOD, RUN_SLIDE, 0.09, 0.018)


def attack(t):
    k = R.keyed
    return pose(body=(0, k(t, [(0, 0), (0.45, 0.025), (0.60, -0.03), (0.8, -0.02), (1.25, 0)]),
                      k(t, [(0, 0), (0.45, -0.07), (0.60, 0.03), (0.8, 0.01), (1.25, 0)])),
                pitch=k(t, [(0, 0), (0.45, -8), (0.60, 10), (0.8, 6), (1.25, 0)]),
                bowl_pitch=k(t, [(0, 0), (0.45, -12), (0.56, 26), (0.66, 30), (0.9, 8), (1.25, 0)]))


def hit(t):
    k = R.keyed
    return pose(body=(0, k(t, [(0, 0), (0.12, 0.03), (0.5, 0)]), k(t, [(0, 0), (0.12, -0.02), (0.5, 0)])),
                pitch=k(t, [(0, 0), (0.12, -10), (0.3, 3), (0.5, 0)]), roll=k(t, [(0, 0), (0.12, 7), (0.3, -2),
                                                                                    (0.5, 0)]),
                bowl_pitch=k(t, [(0, 0), (0.18, -9), (0.36, 4), (0.5, 0)]))


def death(t):
    k = R.keyed
    splay = k(t, [(0, 0), (0.15, 0.02), (0.75, 0.13), (1.29, 0.14)])
    feet = [FOOT[i] + DIRS[i] * splay for i in range(3)]
    return pose(body=(0, k(t, [(0, 0), (0.75, 0.03)]), k(t, [(0, 0), (0.12, 0.02), (0.75, -0.30), (0.85, -0.285),
                                                              (1.29, -0.29)])),
                pitch=k(t, [(0, 0), (0.12, -6), (0.75, 9), (1.29, 8)]),
                roll=k(t, [(0, 0), (0.3, 4), (0.75, 14), (1.29, 13)]),
                bowl_pitch=k(t, [(0, 0), (0.3, -6), (0.8, 18), (1.29, 16)]),
                bowl_roll=k(t, [(0, 0), (0.35, 6), (0.85, 58), (1.0, 54), (1.29, 55)]), feet=feet)


CLIPS = [
    {'name': 'Standing', 'seconds': 2.0, 'motion': standing, 'kind': 'living'},
    {'name': 'Fidget', 'seconds': 2.0, 'motion': fidget, 'kind': 'living'},
    {'name': 'Walking', 'seconds': WALK_PERIOD, 'motion': walking, 'kind': 'living'},
    {'name': 'Running', 'seconds': RUN_PERIOD, 'motion': running, 'kind': 'living'},
    {'name': 'Attack', 'seconds': 30 / 24, 'motion': attack, 'kind': 'living'},
    {'name': 'Hit', 'seconds': 0.5, 'motion': hit, 'kind': 'living'},
    {'name': 'Death', 'seconds': 31 / 24, 'motion': death, 'kind': 'death', 'fall': 0.1, 'land': 0.8},
    {'name': 'Dead', 'seconds': 1.0, 'motion': death, 'kind': 'dead'},
]
reports, lift = R.key_clips(rig, body, CLIPS, fps=24, root='Root', living_rest='Standing')
triangles = len(body.data.polygons)
bpy.ops.wm.save_as_mainfile(filepath=str(work / 'rigged.blend'))
R.export_glb(work / 'sower_raw.glb', rig)
report = {'version': version, 'triangles': triangles, 'lift_m': round(lift, 4), 'clips': reports,
          'stride_m': {'Walking': round(1.5 * WALK_SLIDE, 3), 'Running': round(1.5 * RUN_SLIDE, 3)},
          'events': {'attack_release_s': 0.60},
          'bones': {name: list(BONES[name][0]) for name in BONES}}
(work / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
print('SOWER', json.dumps(report))

# ------------------------------------------------------------------------------------------------ review renders
for track in rig.animation_data.nla_tracks:
    track.mute = True
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
for name in ('Socket_Eye', 'Socket_Bowl'):
    report[f'{name}_rest_m'] = [round(c, 4) for c in bpy.data.objects[name].matrix_world.translation]
(work / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
R.clay(body, glow=(0.37, 0.88, 0.90), glow_materials=('Sower_Eye',))
bpy.context.scene.frame_set(0)
R.render_views(str(work / 'clay'))
bpy.ops.mesh.primitive_plane_add(size=1.6, location=(0, 0, 0))
bpy.context.active_object.name = 'review_floor'
for clip in CLIPS:
    action = bpy.data.actions[clip['name']]
    rig.animation_data.action = action
    if hasattr(rig.animation_data, 'action_slot') and action.slots:
        rig.animation_data.action_slot = action.slots[0]
    frames = int(round(clip['seconds'] * 24))
    for f in sorted({round(frames * i / 5) for i in range(6)}):
        bpy.context.scene.frame_set(f)
        R.render_views(str(work / f"clip_{clip['name']}_{f:02d}"), views=('right',), size=(400, 400),
                       engine='WORKBENCH', centre=(0, 0, 0.5), radius=0.62, transparent=False)
print('RENDERS', work)
