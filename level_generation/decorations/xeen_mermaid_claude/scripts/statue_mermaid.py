"""xeen_statue_mermaid (D-201, D4's memorial to Mirabeth the Mermaid): a grey stone mermaid seated on a rough rock on a
low plinth with a plain plaque. Built free from MM7 dec94's recipe (../../mm7_3d/dressing/scripts/statue_angel.py,
imported read only): the MPFB2 (MakeHuman, CC0) female with the refitted Mixamo arm rest, posed with world-space bone
operations and baked static; the legs are dropped and a procedural fish tail sweeps from the pelvis over the rock's
front, curls round its right side and ends in a fluke that hangs over the rock's edge. No wings; long hair as a cap
plus strands down the back. She sits sideways (torso toward +x), leans on her left hand and turns her head to the
front (-y), which faces the map's `facing` (binding yaw_offset -90). The plaque is on the plinth's back (+y): the
land side when she faces the water.
Surfaces as dec94: the body baked (occlusion, up, box-projected Poly Haven rock_surface grain) and composed through
dec94's own stone ramp pulled to grey (compose.py); tail (carved scales), hair, rock and plinth on CC0 stone tiles,
tinted per part through COLOR_0 at dec94's outdoor gain.
Stages: --preview (pose renders), --stage bake (body bake), default build (work/mermaid_export.glb).
Usage: blender --background --factory-startup --python statue_mermaid.py -- [--preview | --stage bake]"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.argv_saved = list(sys.argv)
sys.path.insert(0, os.path.join(REPO, 'level_generation', 'decorations', 'mm7_3d', 'dressing', 'scripts'))
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
sys.argv = [sys.argv[0]]                  # statue_angel parses its own argv at import: give it none
import statue_lib as sl  # noqa: E402
import statue_angel as sa  # noqa: E402
sys.argv = sys.argv_saved

dlib, pl, hl, cp = sl.dlib, sl.pl, sl.hl, sl.cp
WORK = os.path.join(HERE, 'work')
REVIEW = os.path.join(HERE, 'review')
TEX = os.path.join(HERE, 'textures')
dlib.WORK = WORK                          # dlib.save writes the .blend and the export here
PROP = 'mermaid'
PREVIEW = '--preview' in args
STAGE = args[args.index('--stage') + 1] if '--stage' in args else 'build'
M = 'mixamorig:'
sa.MACRO.update({'gender': 0.0, 'muscle': 0.45, 'weight': 0.4, 'proportions': 0.85, 'height': 0.5,
                 'cupsize': 0.45, 'firmness': 0.6})

YAW = 60.0                                 # the torso turned from the front (-y) toward +x
T = Vector((math.sin(math.radians(YAW)), -math.cos(math.radians(YAW)), 0))   # where her chest faces
L = Vector((math.cos(math.radians(YAW)), math.sin(math.radians(YAW)), 0))    # her left
U = Vector((0, 0, 1))


def v(*terms):
    out = Vector((0, 0, 0))
    for scale, axis in terms:
        out += axis * scale
    return tuple(out.normalized())


# Seated: the torso yawed to +x and leaning a little forward, spine and neck turning the head back to the front and a
# little down (to the water). Left arm straight down beside the hip, the palm on the rock; the right forearm across
# the lap. Legs are dropped (the tail replaces them).
POSE = [
    ('rot', M + 'Hips', (0, 0, 1), YAW),
    ('rot', M + 'Spine1', tuple(L), 7),
    ('rot', M + 'Spine1', (0, 0, 1), -12),
    ('rot', M + 'Spine2', (0, 0, 1), -14),
    ('rot', M + 'Neck', (0, 0, 1), -16),
    ('rot', M + 'Head', (0, 0, 1), -16),
    ('rot', M + 'Head', (1, 0, 0), 9),
    ('rot', M + 'Head', (0, -1, 0), -7),
    ('aim', M + 'LeftArm', v((0.34, L), (-0.1, T), (-0.94, U)), 1.0),
    ('aim', M + 'LeftForeArm', v((0.22, L), (-0.12, T), (-0.97, U)), 1.0),
    ('aim', M + 'LeftHand', v((0.55, L), (0.2, T), (-0.8, U)), 1.0),
    ('aim', M + 'RightArm', v((-0.22, L), (0.3, T), (-0.93, U)), 1.0),
    ('aim', M + 'RightForeArm', v((0.55, L), (0.78, T), (-0.3, U)), 1.0),
    ('aim', M + 'RightHand', v((0.6, L), (0.6, T), (-0.5, U)), 1.0),
]
LEG_BONES = ('UpLeg', 'Leg', 'Foot', 'Toe')
LEVELS = [(3000, 0), (1150, 1), ('far', 700), ('far', 320)]
# Sizes (metres; the binding height scales the whole to ~230 units). Plinth 160 x 160 x 40 of 230.
SEAT = 0.42                                # rock top above the plinth top
# sRGB targets of each part's albedo before the gain: grey stone, the hair and rock a shade darker, the plinth lighter
TARGETS = {'Stone': (100, 98, 94), 'Tail': (98, 96, 92), 'Hair': (88, 86, 82), 'Rock': (90, 88, 84),
           'Plinth': (108, 106, 102), 'Plaque': (118, 116, 110)}
GAIN = sa.GAIN                             # dec94's outdoor grade


def material(name, texture):
    """A material from this project's textures/ first, else the MM7 dressing batch's (dlib)."""
    if os.path.exists(os.path.join(TEX, f'{texture}_basecolor.png')):
        saved = pl.TEX
        pl.TEX = TEX
        try:
            return pl.material(name, texture, extras={'openyamm_specular': 0.3})
        finally:
            pl.TEX = saved
    return dlib.material(name, texture, extras={'openyamm_specular': 0.3})


def materials(stage):
    names = ('Stone', 'Tail', 'Hair', 'Rock', 'Plinth', 'Plaque')
    if stage == 'bake':
        m = bpy.data.materials.new('Plain')
        return {k: m for k in names}
    return {'Stone': material('Stone', 'statue_mermaid'), 'Tail': material('Tail', 'statue_mermaidtail'),
            'Hair': material('Hair', 'statue_granite'), 'Rock': material('Rock', 'statue_granite'),
            'Plinth': material('Plinth', 'statue_granite'), 'Plaque': material('Plaque', 'statue_stonelight')}


# ---------------------------------------------------------------- figure
REST_TOP = []                              # the rest crown of this body (head_m maps the rest frame to the posed head)

def build_pose():
    arm, body = sa.human()
    REST_TOP[:] = [max((body.matrix_world @ vert.co).z for vert in body.data.vertices)]   # the rest crown
    cp.pose(arm, POSE)
    j = {pb.name: (arm.matrix_world @ pb.head, arm.matrix_world @ pb.tail) for pb in arm.pose.bones}
    head_m = arm.matrix_world @ arm.pose.bones[M + 'Head'].matrix @ arm.data.bones[M + 'Head'].matrix_local.inverted()
    static = cp.bake(arm, body, 'Body')
    # the legs: vertices whose strongest Mixamo bone is a leg bone (MPFB's own groups, 'body', 'Left' ..., are
    # not bones and would win the plain strongest test)
    names = {g.index: g.name for g in static.vertex_groups}
    legs = np.zeros(len(static.data.vertices), bool)
    for vert in static.data.vertices:
        bones = [(g.weight, names[g.group]) for g in vert.groups if names[g.group].startswith(M)]
        if bones and any(k in max(bones)[1] for k in LEG_BONES):
            legs[vert.index] = True
    print('LEGS dropped', int(legs.sum()), 'of', len(legs))
    sl.delete_verts(static, legs)
    static.vertex_groups.clear()
    for key in ('rest', 'custom_normal'):
        if key in static.data.attributes:
            static.data.attributes.remove(static.data.attributes[key])
    bpy.data.objects.remove(body); bpy.data.objects.remove(arm)
    return static, j, head_m


def tube(name, points, radii, sides, mat, flat=1.0, n0=None, v_scale=6.0, cap_end=True):
    """A tube along points (metres) with parallel-transported frames from the first normal n0 (the section is
    squashed to `flat` along that normal): u around, v along (v_scale per metre)."""
    pts = [Vector(p) for p in points]
    tangents = []
    for i in range(len(pts)):
        tangents.append((pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized())
    n = Vector(n0) if n0 is not None else tangents[0].orthogonal()
    n = (n - tangents[0] * tangents[0].dot(n)).normalized()
    normals = [n]
    for i in range(1, len(pts)):
        axis = tangents[i - 1].cross(tangents[i])
        if axis.length > 1e-8:
            n = Matrix.Rotation(math.asin(min(1.0, axis.length)), 3, axis.normalized()) @ n
        n = (n - tangents[i] * tangents[i].dot(n)).normalized()
        normals.append(n)
    flats = flat if isinstance(flat, (list, tuple)) else [flat] * len(pts)
    bm = bmesh.new(); uv = bm.loops.layers.uv.verify()
    rings = []
    for p, t, nrm, r, f in zip(pts, tangents, normals, radii, flats):
        b = t.cross(nrm)
        rings.append([bm.verts.new(p + (nrm * math.cos(a) * f + b * math.sin(a)) * r)
                      for a in (2 * math.pi * s / sides for s in range(sides))])
    lengths = [0.0]
    for a, b in zip(pts, pts[1:]):
        lengths.append(lengths[-1] + (b - a).length)
    for i in range(len(pts) - 1):
        for s in range(sides):
            s2 = (s + 1) % sides
            face = bm.faces.new((rings[i][s], rings[i][s2], rings[i + 1][s2], rings[i + 1][s]))
            for loop, (uu, vv) in zip(face.loops, ((s, i), (s + 1, i), (s + 1, i + 1), (s, i + 1))):
                loop[uv].uv = (uu / sides, lengths[vv] * v_scale)
    if cap_end:
        face = bm.faces.new(rings[-1])
        for loop in face.loops:
            loop[uv].uv = (0.5, 0.5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return pl.to_object(name, bm, mat, True), pts, tangents, normals


def tail(detail, mat, hips):
    """The fish tail from inside the pelvis forward over the rock top, down its front, round its right side (-L)
    toward the back, and a two-lobed fluke over the rock's edge."""
    H = Vector(hips)
    path = [
        (H + U * 0.05 - T * 0.04, 0.150, 0.80),
        (H - U * 0.07 + T * 0.04, 0.168, 0.74),
        (H - U * 0.10 + T * 0.20, 0.150, 0.74),
        (H - U * 0.11 + T * 0.36, 0.128, 0.78),
        (H - U * 0.17 + T * 0.48 - L * 0.04, 0.112, 0.84),
        (H - U * 0.31 + T * 0.52 - L * 0.12, 0.098, 0.88),
        (H - U * 0.43 + T * 0.44 - L * 0.26, 0.084, 0.90),
        (H - U * 0.49 + T * 0.26 - L * 0.38, 0.070, 0.90),
        (H - U * 0.51 + T * 0.04 - L * 0.44, 0.056, 0.88),
        (H - U * 0.50 - T * 0.16 - L * 0.44, 0.042, 0.86),
        (H - U * 0.47 - T * 0.30 - L * 0.40, 0.030, 0.84),
    ]
    step = (1, 1, 2, 2)[detail]
    keep = list(range(0, len(path), step))
    if keep[-1] != len(path) - 1:
        keep.append(len(path) - 1)
    pts = [path[i][0] for i in keep]
    radii = [path[i][1] for i in keep]
    flats = [path[i][2] for i in keep]
    sides = (14, 10, 6, 5)[detail]
    body, pts, tangents, normals = tube('Tail', pts, radii, sides, mat, flat=flats, n0=U, v_scale=5.0)
    parts = [body]
    # fluke: two flat lobes from the tip, spread in the plane of the tail's flat side, drooping over the edge
    tip, t = pts[-1], tangents[-1]
    plane_n = normals[-1]
    side = t.cross(plane_n).normalized()
    for sign in (1, -1):
        d = (t * math.cos(math.radians(38)) + side * sign * math.sin(math.radians(38))).normalized()
        parts.append(sa.feather(f'Fluke{sign}', tip - t * 0.02, d - plane_n * 0.2, 0.26, 0.095, plane_n, detail, mat,
                                curl=0.28))
    return parts


def back_surface(point):
    """The body's back surface behind a point: a ray from 0.4 behind the torso (-T) toward its chest (T)."""
    from mathutils.bvhtree import BVHTree
    if len(sa.BODY) == 1:
        sa.BODY.append(BVHTree.FromObject(sa.BODY[0], bpy.context.evaluated_depsgraph_get()))
    hit = sa.BODY[1].ray_cast(point - T * 0.4, T, 0.8)
    return hit[0]


def hair(detail, mat, head_m, head_top, back_axis):
    """A close cap over the cranium and strands swept back over the crown that fall down her back to the shoulder
    blades (rest frame for the head part, the posed body surface below the nape)."""
    seg = (14, 10, 7, 6)[detail]
    z = head_top
    cap = pl.lathe('HairCap', [(0.0, z + 0.008), (0.05, z + 0.0), (0.082, z - 0.04), (0.094, z - 0.085),
                               (0.092, z - 0.13), (0.084, z - 0.17)], seg, mat, u_repeat=2.0, v_scale=6.0)
    cap.scale = (0.98, 1.1, 1.0); cap.location = (0, 0.006, 0); dlib.apply(cap)
    bm = bmesh.new(); bm.from_mesh(cap.data)
    # open the face side below the hairline, keep the back long (it reaches the nape)
    bmesh.ops.delete(bm, geom=[vv for vv in bm.verts if (vv.co.y < -0.03 and vv.co.z < z - 0.05)
                               or (vv.co.y < 0.03 and vv.co.z < z - 0.11)], context='VERTS')
    bm.to_mesh(cap.data); bm.free()
    cap.data.transform(head_m)
    parts = [cap]
    count = (11, 7, 5, 0)[detail]
    centre = Vector((0.0, 0.006, z - 0.085))
    radii = Vector((0.094 * 0.98, 0.094 * 1.1, 0.093))
    for k in range(count):
        phi = math.radians(-70 + 140 * k / (count - 1))
        pts = []
        for a in np.linspace(math.radians(28), math.radians(150), (7, 5, 4, 3)[detail]):
            vv = Vector((0.0, -math.cos(a), math.sin(a)))
            vv = Vector((vv.z * math.sin(phi), vv.y, vv.z * math.cos(phi)))
            pts.append(sa.snap(head_m @ (centre + Vector((vv.x * radii.x, vv.y * radii.y, vv.z * radii.z)) * 1.03),
                               head_m @ centre, 0.007))
        # below the nape: down her back (the head is turned to her right, so the hair falls toward her left
        # shoulder blade), each point laid on the back surface by a ray from behind the torso (along T)
        nape = pts[-1]
        lateral = math.sin(phi) * 0.065 + 0.04
        for s in np.linspace(0.07, 0.36, (5, 3, 2, 2)[detail]):
            z_s = nape.z - s
            base = Vector((back_axis.x, back_axis.y, z_s)) + L * lateral
            hit = back_surface(base)
            if hit is not None:
                pts.append(hit - T * 0.012)
        radii_k = [0.010] + [0.013] * (len(pts) - 3) + [0.011, 0.006]
        strand = sl.sweep_m(f'Strand{k}', pts, radii_k, 4, mat, flat=0.55)
        parts.append(strand)
    for p in parts:
        for poly in p.data.polygons:
            poly.use_smooth = True
    return parts


# ---------------------------------------------------------------- rock, plinth
def rock(detail, mat, centre, size, seat_z):
    """A rough boulder: a noise-displaced icosphere, its top flattened under the seat, its foot cut flat on the
    plinth. Box-projected texture coordinates."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=(3, 3, 2, 1)[detail], radius=1.0)
    c = Vector(centre)
    for vert in bm.verts:
        d = vert.co.copy()
        n = noise.noise(d * 1.6 + Vector((3.1, 0.7, 5.2)))
        n2 = noise.noise(d * 4.0 + Vector((1.3, 8.1, 2.2)))
        k = 1.0 + 0.16 * n + 0.06 * n2
        p = Vector((d.x * size[0], d.y * size[1], d.z * size[2])) * k + c
        if p.z > seat_z - 0.03:                    # the seat: a flat, slightly uneven top
            p.z = seat_z - 0.03 + (p.z - (seat_z - 0.03)) * 0.12
        p.z = max(p.z, 0.0)
        vert.co = p
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        axis = max(range(3), key=lambda a: abs(n[a]))
        a, b = [(1, 2), (0, 2), (0, 1)][axis]
        for loop in f.loops:
            loop[uv].uv = (loop.vert.co[a] * 2.0, loop.vert.co[b] * 2.0)
    return pl.to_object('Rock', bm, mat, True)


def plinth(width, height, mats):
    base = pl.box('PlinthBase', (0, 0, height * 0.45), (width, width, height * 0.9), mats['Plinth'], uv_scale=2.0)
    top = pl.box('PlinthTop', (0, 0, height * 0.95), (width * 0.94, width * 0.94, height * 0.1), mats['Plinth'],
                 uv_scale=2.0)
    plaque = pl.box('Plaque', (0, width / 2 + 0.008, height * 0.47), (width * 0.42, 0.02, height * 0.5),
                    mats['Plaque'], uv_scale=2.0)
    return [base, top], [plaque]


def tint_table():
    import json
    exposed = json.load(open(os.path.join(WORK, f'{PROP}_texture.json')))['exposed_mean']
    g = lambda c: tuple(x * k for x, k in zip(c, GAIN))                       # noqa: E731
    return {name: (g(TARGETS[name]), exposed if name == 'Stone' else None) for name in TARGETS}


# ---------------------------------------------------------------- assembly
def figure():
    """The posed body placed on its seat (z), the joints and head frame, and the layout numbers."""
    static, j, head_m = build_pose()
    co = sl.coords(static)
    hips = j[M + 'Hips'][0]
    # the seat: the pelvis bottom near the hips (the lowest body vertices within 0.2 of the hips in plan)
    near = co[np.linalg.norm(co[:, :2] - np.array(hips[:2]), axis=1) < 0.2]
    pelvis_bottom = float(near[:, 2].min())
    return static, j, head_m, hips, pelvis_bottom


def layout():
    pl.reset()
    static, j, head_m, hips, pelvis_bottom = figure()
    crown = float(sl.coords(static)[:, 2].max())
    above = SEAT + (crown - pelvis_bottom) + 0.01      # plinth top to crown
    plinth_h = above * 40.0 / 190.0
    width = above * 160.0 / 190.0
    seat_z = plinth_h + SEAT
    # move the figure: pelvis bottom 1 cm into the seat; the rock centred under the seat and the tail's curl
    hips_plan = Vector((hips.x, hips.y, 0))
    rock_centre = Vector((0.0, 0.03, 0)) + T * 0.06 - L * 0.04
    offset = Vector((rock_centre.x, rock_centre.y, 0)) - hips_plan - T * 0.1 + Vector((0, 0, seat_z - 0.01
                                                                                       - pelvis_bottom))
    place = Matrix.Translation(offset)
    static.data.transform(place)
    head_m = place @ head_m
    hips = place @ Vector(hips)
    j = {k: (place @ a, place @ b) for k, (a, b) in j.items()}
    return static, j, head_m, hips, seat_z, plinth_h, width, rock_centre


def main():
    static, j, head_m, hips, seat_z, plinth_h, width, rock_centre = layout()     # resets the scene first
    mats = materials(STAGE)
    sl.single_material(static, mats['Stone'])
    sa.BODY[:] = [static]
    rock_size = (width * 0.36, width * 0.32, (seat_z - plinth_h) * 0.62)
    rock_c = Vector((rock_centre.x, rock_centre.y, plinth_h + (seat_z - plinth_h) * 0.42))
    back_axis = (j[M + 'Spine1'][0] + j[M + 'Spine2'][0]) / 2
    count = 1 if STAGE == 'bake' else 2
    built = []
    for index in range(count):
        tris, detail = LEVELS[index]
        body = sl.duplicate(static, 'Statue' if index == 0 else f'Statue_LOD{index}')
        sl.decimate(body, tris)
        stones, plaque = plinth(width, plinth_h, mats)
        groups = {'body': [body], 'tail': tail(detail, mats['Tail'], hips),
                  'hair': hair(detail, mats['Hair'], head_m, REST_TOP[0], back_axis),
                  'rock': [rock(detail, mats['Rock'], rock_c, rock_size, seat_z)], 'plinth': stones + plaque}
        built.append(groups)
    bpy.data.objects.remove(static)
    if STAGE == 'bake':
        body0 = built[0]['body'][0]
        sl.smooth(body0, 70)
        # the bake sees the tail, rock and hair around the body (occlusion), as the finished statue
        sl.stone_bake(body0, os.path.join(WORK, f'{PROP}_bake.npy'), (1024, 1024), stone='rock_surface', scale=5.0)
        return
    lods = []
    for index, groups in enumerate(built):
        parts = [p for objs in groups.values() for p in objs]
        joined = pl.join('Statue' if index == 0 else f'Statue_LOD{index}', parts)
        sl.smooth(joined, 60)
        pl.vertex_occlusion(joined, rays=(32, 20)[index], distance=0.12, strength=0.55, floor=True)
        sl.tint_groups(joined, tint_table(), keep={'Stone': 0.35})
        lods.append(joined)
    for index, entry in enumerate(LEVELS):
        if entry[0] != 'far':
            continue
        far = sl.duplicate(lods[1], f'Statue_LOD{index}')
        far = sl.decimate_pieces(far, entry[1], minimum=12)
        far.name = far.data.name = f'Statue_LOD{index}'
        lods.append(far)
    print('LAYOUT plinth', round(width, 3), 'x', round(plinth_h, 3), 'seat', round(seat_z, 3),
          'top', round(pl.bounds(lods[:1])[1].z, 3))
    dlib.save(PROP, lods)


def preview():
    mats = {k: None for k in ('Stone', 'Tail', 'Hair', 'Rock', 'Plinth', 'Plaque')}
    static, j, head_m, hips, seat_z, plinth_h, width, rock_centre = layout()
    sa.BODY[:] = [static]
    rock_size = (width * 0.36, width * 0.32, (seat_z - plinth_h) * 0.62)
    rock_c = Vector((rock_centre.x, rock_centre.y, plinth_h + (seat_z - plinth_h) * 0.42))
    back_axis = (j[M + 'Spine1'][0] + j[M + 'Spine2'][0]) / 2
    stones, plaque = plinth(width, plinth_h, mats)
    parts = [static] + tail(0, None, hips) + hair(0, None, head_m, REST_TOP[0], back_axis) + \
        [rock(0, None, rock_c, rock_size, seat_z)] + stones + plaque
    lo, hi = pl.bounds(parts)
    print('POSED', [round(x, 3) for x in lo], [round(x, 3) for x in hi], 'plinth', round(width, 3), round(plinth_h, 3))
    pl.setup_render((900, 1080))
    out = os.path.join(REVIEW, 'pose'); os.makedirs(out, exist_ok=True)
    pl.render_views(parts, out, 'pose', views=((0, 8), (60, 10), (120, 10), (180, 8), (270, 10), (-45, 30)))


if __name__ == '__main__':
    os.makedirs(WORK, exist_ok=True)
    if PREVIEW:
        preview()
    else:
        main()
