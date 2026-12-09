"""Line C-28: the Tiller (kr_tiller.glb), a Gardener plough tank (b01, `source/concept_crop.png`), built in Blender on
Kore's rigid route (kr_shared/rigid.py, the Pruner's and the Sower's template). Run through
`kr_shared/bl.sh kr_tiller_claude build_tiller.py <version>`. Rows 12050-12052 (150 x 220; C x 1.12) and Old Share
12059 (x 3.0, its own skin and death).

Parts (metres, faces -Y, left is +X, the tracks on z = 0), one bone each, rigid:
  Hull        two cracked ceramic shell segments (front and rear), the dark bronze works between and under them, the
              rear vent hatch, the eye's rim
  Prow        the share bar across the front with five curved shares down to the ground and its two side arms (pivot
              at the arms' roots on the hull: it lifts and ploughs)
  Track_L/R   the track assemblies: a tread block (a stadium in side view) on each side
  Wheel_L1..5, Wheel_R1..5   the road wheels on each tread's outer face (they turn as it rolls)
The lens (its own material Tiller_Eye: flat emissive, not painted) rides on the Hull, in the front segment's face.
Clips (24 fps): Standing 2.0 s (the engine's hum: a fine shiver, the prow settling), Fidget 2.0 s (the hull yaws to
look, the prow twitches), Walking 1.0 s (the wheels turn one stride, a slow pitch), Running 0.75 s (the charge: the
prow down, the hull leaning in), Attack 1.33 s (the prow lifts, the hull rocks back, then it drives the shares down
and forward: impact 0.75 s), Hit 0.5 s, Death 1.29 s (one track gives, the hull slumps sideways onto it, the prow
digs in), Dead (held), Death_Boss 1.5 s (Old Share's: it rears on its prow, the rear shell segment lifts off its
works and slides back, it crashes down), Dead_Boss.

Writes work/<version>/: rigged.blend (the layout input), tiller_raw.glb, report.json, clay_<view>.png (the five
master views, grey clay with a cyan lens) and clip_<clip>_<frame>.png.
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

version = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'tiller_v1'
work = PROJECT / 'work' / version
work.mkdir(parents=True, exist_ok=True)
R.reset()

TRACK_X = 0.40                 # the treads' centre lines
TRACK_W = 0.22
TRACK_FRONT, TRACK_BACK = -0.58, 0.72
TRACK_TOP = 0.40
WHEEL_R = 0.125
WHEEL_Y = (-0.40, -0.14, 0.12, 0.38, 0.62)
WHEEL_Z = 0.15
HULL_C = Vector((0, 0.10, 0.55))
EYE = Vector((0, -0.71, 0.56))
PROW_PIVOT = Vector((0, -0.46, 0.40))
BAR = Vector((0, -0.86, 0.34))
parts = []


def along(obj, start, end, up=(0, 0, 1)):
    """A revolve built along Y laid from start to end."""
    d = (end - start).normalized()
    side = d.cross(Vector(up))
    side = side.normalized() if side.length > 1e-6 else Vector((1, 0, 0))
    R.transform(obj, R.frame(start, side, d))


def stadium(r_front, r_back, length, steps=8):
    """A side-view outline (u along y, v up) of a tread loop: two end circles joined by straight runs."""
    pts = []
    cy0, cy1 = r_front, length - r_back
    for i in range(steps + 1):                      # the front end, from the top round to the bottom
        a = math.pi / 2 + math.pi * i / steps
        pts.append((cy0 + r_front * math.cos(a), r_front + r_front * math.sin(a)))
    for i in range(steps + 1):                      # the back end, from the bottom round to the top
        a = -math.pi / 2 + math.pi * i / steps
        pts.append((cy1 + r_back * math.cos(a), r_back + r_back * math.sin(a)))
    return pts


# ---------------------------------------------------------------------------------------------- tracks and wheels
for side, sign in (('L', 1), ('R', -1)):
    length = TRACK_BACK - TRACK_FRONT
    outline = stadium(TRACK_TOP / 2, TRACK_TOP / 2, length)
    tread = R.leaf(f'tread_{side}', outline, TRACK_W)
    # leaf: outline in its XY plane, thickness along Z -> outline u along -Y (front first), v up, thickness along X.
    R.transform(tread, Matrix.Translation((sign * TRACK_X, TRACK_FRONT, 0)) @ Matrix((
        (0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    R.bevel(tread, 0.012, 1)
    parts.append((tread, f'Track_{side}', 0))
    for i, y in enumerate(WHEEL_Y):
        wheel = R.cylinder(f'wheel_{side}{i + 1}', WHEEL_R, WHEEL_R * 0.92, 0.05, segments=14)
        R.transform(wheel, Matrix.Translation((sign * (TRACK_X + TRACK_W / 2 + 0.02), y, WHEEL_Z)) @ R.rot('Y', 90))
        R.bevel(wheel, 0.008, 1)
        parts.append((wheel, f'Wheel_{side}{i + 1}', 0))
        hub = R.cylinder(f'hub_{side}{i + 1}', 0.045, 0.035, 0.035, segments=10)
        R.transform(hub, Matrix.Translation((sign * (TRACK_X + TRACK_W / 2 + 0.055), y, WHEEL_Z)) @ R.rot('Y', 90))
        parts.append((hub, f'Wheel_{side}{i + 1}', 0))

# ---------------------------------------------------------------------------------------------- hull
works = R.revolve('works', [(0.0, 0.0), (0.0, 0.20), (0.10, 0.25), (1.05, 0.25), (1.20, 0.18), (1.25, 0.0)],
                  segments=12, xscale=1.25, zscale=0.75)
along(works, Vector((0, -0.62, 0.38)), Vector((0, 0.70, 0.38)))
parts.append((works, 'Hull', 0))
front = R.revolve('shell_front', [(0.0, 0.0), (0.04, 0.22), (0.16, 0.38), (0.34, 0.44), (0.55, 0.44),
                                  (0.62, 0.40), (0.64, 0.0)], segments=18, xscale=1.08, zscale=0.78)
along(front, Vector((0, -0.70, 0.56)), Vector((0, 0.0, 0.56)))
R.bevel(front, 0.01, 1)
parts.append((front, 'Hull', 0))
rear = R.revolve('shell_rear', [(0.0, 0.0), (0.03, 0.34), (0.10, 0.42), (0.55, 0.42), (0.68, 0.34), (0.72, 0.0)],
                 segments=18, xscale=1.1, zscale=0.72)
along(rear, Vector((0, 0.02, 0.58)), Vector((0, 0.78, 0.58)))
R.bevel(rear, 0.01, 1)
parts.append((rear, 'Hull_Rear', 0))
hatch = R.cylinder('hatch', 0.15, 0.13, 0.06, segments=16)
R.transform(hatch, Matrix.Translation((0, 0.46, 0.89)))
parts.append((hatch, 'Hull_Rear', 0))
vent = R.cylinder('vent', 0.09, 0.05, 0.05, segments=12)
R.transform(vent, Matrix.Translation((0, 0.46, 0.94)))
parts.append((vent, 'Hull_Rear', 0))
rim = R.torus('eye_rim', 0.085, 0.018, segments=16, ring=6)
R.transform(rim, Matrix.Translation(EYE + Vector((0, 0.01, 0))))
parts.append((rim, 'Hull', 0))
lens = R.sphere('lens', 0.075, 12, 8)
R.transform(lens, Matrix.Translation(EYE + Vector((0, 0.02, 0))) @ Matrix.Diagonal((1, 0.5, 1, 1)))
parts.append((lens, 'Hull', 1))

# ---------------------------------------------------------------------------------------------- prow
bar = R.revolve('share_bar', [(0.0, 0.0), (0.0, 0.05), (1.04, 0.05), (1.04, 0.0)], segments=10)
R.transform(bar, Matrix.Translation(BAR + Vector((-0.52, 0, 0))) @ R.rot('Z', -90))
parts.append((bar, 'Prow', 0))
for sign in (1, -1):
    arm = R.revolve(f'prow_arm_{sign}', [(0.0, 0.0), (0.0, 0.045), (0.42, 0.04), (0.44, 0.0)], segments=8,
                    xscale=0.7)
    along(arm, Vector((sign * 0.46, PROW_PIVOT.y, PROW_PIVOT.z)), Vector((sign * 0.46, BAR.y, BAR.z)))
    parts.append((arm, 'Prow', 0))
    knuckle = R.sphere(f'prow_knuckle_{sign}', 0.06, 10, 6)
    R.transform(knuckle, Matrix.Translation((sign * 0.46, PROW_PIVOT.y, PROW_PIVOT.z)))
    parts.append((knuckle, 'Prow', 0))
# A share: a curved blade in the YZ plane from the bar down to its tip forward of the bar on the ground.
SHARE = [(0.00, 0.03), (0.06, -0.02), (0.10, -0.12), (0.10, -0.24), (0.04, -0.33), (-0.06, -0.335),
         (-0.02, -0.26), (0.01, -0.15), (-0.02, -0.06), (-0.05, 0.02)]
for k, x in enumerate((-0.40, -0.20, 0.0, 0.20, 0.40)):
    share = R.leaf(f'share_{k + 1}', SHARE, 0.045)
    # outline u along +Y (the belly behind the bar, the tip forward), v up; thickness along X.
    R.transform(share, Matrix.Translation((x, BAR.y, BAR.z)) @ Matrix((
        (0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    R.bevel(share, 0.006, 1)
    parts.append((share, 'Prow', 0))
    clamp = R.cylinder(f'share_clamp_{k + 1}', 0.065, 0.065, 0.08, segments=10)
    R.transform(clamp, Matrix.Translation((x, BAR.y, BAR.z)) @ R.rot('Y', 90))
    parts.append((clamp, 'Prow', 0))

BONES = {'Root': ((0, 0, 0), None), 'Track_L': ((TRACK_X, 0.07, WHEEL_Z), 'Root'),
         'Track_R': ((-TRACK_X, 0.07, WHEEL_Z), 'Root'), 'Hull': (tuple(HULL_C), 'Root'),
         'Hull_Rear': ((0, 0.40, 0.70), 'Hull'), 'Prow': (tuple(PROW_PIVOT), 'Hull')}
for side, sign in (('L', 1), ('R', -1)):
    for i, y in enumerate(WHEEL_Y):
        BONES[f'Wheel_{side}{i + 1}'] = ((sign * (TRACK_X + TRACK_W / 2 + 0.03), y, WHEEL_Z), f'Track_{side}')
rig, body = R.assemble('Tiller', parts, BONES, material_names=('Tiller_Body', 'Tiller_Eye'))
R.add_socket(rig, 'Socket_Eye', 'Hull', EYE + Vector((0, -0.04, 0)))
R.add_socket(rig, 'Socket_Prow', 'Prow', BAR + Vector((0, -0.12, -0.20)))


# ---------------------------------------------------------------------------------------------- clips
def pose(hull=(0, 0, 0), pitch=0.0, roll=0.0, yaw=0.0, prow=0.0, rear=(0, 0, 0), rear_pitch=0.0, spin=0.0,
         sink_l=0.0, sink_r=0.0):
    """Local motions (degrees; translations in metres). spin: the wheels' turn in degrees (rolling forward)."""
    out = {'Hull': R.about(HULL_C, R.rot('Z', yaw) @ R.rot('X', pitch) @ R.rot('Y', roll), hull),
           'Hull_Rear': R.about(Vector((0, 0.40, 0.70)), R.rot('X', rear_pitch), rear),
           'Prow': R.about(PROW_PIVOT, R.rot('X', prow)),
           'Track_L': Matrix.Translation((0, 0, -sink_l)), 'Track_R': Matrix.Translation((0, 0, -sink_r))}
    for side, sign in (('L', 1), ('R', -1)):
        for i, y in enumerate(WHEEL_Y):
            centre = Vector((sign * (TRACK_X + TRACK_W / 2 + 0.03), y, WHEEL_Z))
            out[f'Wheel_{side}{i + 1}'] = R.about(centre, R.rot('X', spin))
    return out


def standing(t):
    w = 2 * math.pi * t / 2.0
    shiver = 0.0015 * math.sin(2 * math.pi * t * 12)
    return pose(hull=(0, 0, 0.004 * math.sin(w) + shiver), pitch=0.6 * math.sin(w + 0.5),
                prow=1.5 * math.sin(w + 1.2))


def fidget(t):
    k = R.keyed
    return pose(yaw=k(t, [(0, 0), (0.5, 9), (0.9, 9), (1.4, -7), (1.7, -7), (2.0, 0)]),
                prow=k(t, [(0, 0), (0.4, -6), (0.6, 2), (1.2, -4), (2.0, 0)]),
                hull=(0, 0, 0.003 * math.sin(2 * math.pi * t)))


WALK_PERIOD, RUN_PERIOD = 1.0, 0.75
STRIDE = 2 * math.pi * WHEEL_R            # one wheel turn a cycle


def walking(t):
    u = t / WALK_PERIOD
    return pose(hull=(0, 0, 0.006 * abs(math.sin(2 * math.pi * u * 2))), pitch=-0.8 + 0.8 * math.sin(2 * math.pi * u),
                roll=0.8 * math.sin(2 * math.pi * u + 0.7), prow=-2.0, spin=360 * u)


def running(t):
    u = t / RUN_PERIOD
    return pose(hull=(0, -0.02, 0.008 * abs(math.sin(2 * math.pi * u * 3))), pitch=2.5 + 0.8 * math.sin(2 * math.pi * u),
                roll=1.2 * math.sin(2 * math.pi * u + 0.4), prow=8.0, spin=360 * u)


def attack(t):
    k = R.keyed
    return pose(hull=(0, k(t, [(0, 0), (0.45, 0.05), (0.75, -0.08), (0.95, -0.06), (1.33, 0)]),
                      k(t, [(0, 0), (0.45, 0.03), (0.75, -0.01), (1.33, 0)])),
                pitch=k(t, [(0, 0), (0.45, -6), (0.75, 7), (0.95, 5), (1.33, 0)]),
                prow=k(t, [(0, 0), (0.45, -34), (0.70, 12), (0.80, 16), (1.0, 8), (1.33, 0)]),
                spin=k(t, [(0, 0), (0.45, -40), (0.75, 70), (1.33, 70)]))


def hit(t):
    k = R.keyed
    return pose(hull=(0, k(t, [(0, 0), (0.12, 0.03), (0.5, 0)]), k(t, [(0, 0), (0.12, 0.01), (0.5, 0)])),
                pitch=k(t, [(0, 0), (0.12, -4), (0.3, 1.5), (0.5, 0)]), roll=k(t, [(0, 0), (0.12, 3), (0.5, 0)]),
                prow=k(t, [(0, 0), (0.15, -8), (0.35, 3), (0.5, 0)]))


def death(t):
    k = R.keyed
    return pose(hull=(k(t, [(0, 0), (0.75, -0.06)]), 0, k(t, [(0, 0), (0.15, 0.02), (0.75, -0.17), (1.29, -0.16)])),
                pitch=k(t, [(0, 0), (0.2, -4), (0.75, 6), (1.29, 5)]),
                roll=k(t, [(0, 0), (0.3, -3), (0.75, -13), (0.9, -11), (1.29, -12)]),
                prow=k(t, [(0, 0), (0.3, -10), (0.75, 18), (1.29, 17)]),
                sink_r=k(t, [(0, 0), (0.75, 0.06), (1.29, 0.06)]))


def death_boss(t):
    """Old Share: it rears on its prow, the rear shell lifts off and slides back, it crashes down."""
    k = R.keyed
    return pose(hull=(0, k(t, [(0, 0), (0.5, -0.05), (1.0, 0.0)]),
                      k(t, [(0, 0), (0.5, 0.10), (0.85, -0.12), (1.0, -0.15), (1.5, -0.15)])),
                pitch=k(t, [(0, 0), (0.5, 12), (0.85, -3), (1.0, -1), (1.5, -1)]),
                roll=k(t, [(0, 0), (0.85, 4), (1.5, 6)]),
                prow=k(t, [(0, 0), (0.5, -28), (0.85, 20), (1.5, 18)]),
                rear=(k(t, [(0, 0), (0.6, 0.02), (1.1, 0.10), (1.5, 0.12)]),
                      k(t, [(0, 0), (0.6, 0.06), (1.1, 0.26), (1.5, 0.28)]),
                      k(t, [(0, 0), (0.5, 0.10), (0.9, 0.04), (1.1, -0.18), (1.5, -0.20)])),
                rear_pitch=k(t, [(0, 0), (0.6, -14), (1.1, 22), (1.5, 24)]),
                sink_l=k(t, [(0, 0), (1.0, 0.04)]), sink_r=k(t, [(0, 0), (1.0, 0.04)]))


CLIPS = [
    {'name': 'Standing', 'seconds': 2.0, 'motion': standing, 'kind': 'living'},
    {'name': 'Fidget', 'seconds': 2.0, 'motion': fidget, 'kind': 'living'},
    {'name': 'Walking', 'seconds': WALK_PERIOD, 'motion': walking, 'kind': 'living'},
    {'name': 'Running', 'seconds': RUN_PERIOD, 'motion': running, 'kind': 'living'},
    {'name': 'Attack', 'seconds': 32 / 24, 'motion': attack, 'kind': 'living'},
    {'name': 'Hit', 'seconds': 0.5, 'motion': hit, 'kind': 'living'},
    {'name': 'Death', 'seconds': 31 / 24, 'motion': death, 'kind': 'death', 'fall': 0.15, 'land': 0.75},
    {'name': 'Dead', 'seconds': 1.0, 'motion': death, 'kind': 'dead'},
    {'name': 'Death_Boss', 'seconds': 1.5, 'motion': death_boss, 'kind': 'death', 'fall': 0.5, 'land': 1.0},
    {'name': 'Dead_Boss', 'seconds': 1.0, 'motion': death_boss, 'kind': 'dead'},
]
reports, lift = R.key_clips(rig, body, CLIPS, fps=24, root='Root', living_rest='Standing')
triangles = len(body.data.polygons)
bpy.ops.wm.save_as_mainfile(filepath=str(work / 'rigged.blend'))
R.export_glb(work / 'tiller_raw.glb', rig)
report = {'version': version, 'triangles': triangles, 'lift_m': round(lift, 4), 'clips': reports,
          'stride_m': {'Walking': round(STRIDE, 3), 'Running': round(STRIDE, 3)},
          'events': {'attack_impact_s': 0.75},
          'bones': {name: list(BONES[name][0]) for name in BONES}}
(work / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
print('TILLER', json.dumps({k: report[k] for k in ('version', 'triangles', 'lift_m', 'stride_m')}))

# ---------------------------------------------------------------------------------------------- review renders
for track in rig.animation_data.nla_tracks:
    track.mute = True
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
R.clay(body, glow=(0.37, 0.88, 0.90), glow_materials=('Tiller_Eye',))
bpy.context.scene.frame_set(0)
R.render_views(str(work / 'clay'))
bpy.ops.mesh.primitive_plane_add(size=2.6, location=(0, 0, 0))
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
                       engine='WORKBENCH', centre=(0, 0, 0.5), radius=1.0, transparent=False)
print('RENDERS', work)
