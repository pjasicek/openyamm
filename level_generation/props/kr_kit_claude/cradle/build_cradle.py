"""The Cradle's fifteen rows (lane P; cradles.md sections 3, 5, 7 and 9; painting kore/art/raw/p01_cradle.png).
Since stint 2 the trees are Kore's tree pipeline's (`props/kr_trees_claude/species/cradle_*.json`: leaf cards, four
levels) and this script makes only the bed's parts: export/parts/<row>.glb, one mesh (bed, lamp, arm, water, plate,
fruit on the tree's anchors from cradle/anchors.json). `compose.py merge` stands the tree on the bed and writes
export/<row>.glb. The bed and the posed arm are Blender geometry in flat colours: the Meshy bed (kr_cradle_bed,
wave 1) and the arm's clips (`fold`, `water`) replace them under the same row names.

    python3 compose.py anchors && blender -b --factory-startup --python build_cradle.py && python3 compose.py merge

Rows (one GLB each, export/<row>.glb), all on one bed, so a swap changes only what should change:
- kr_cradle_empty      dark soil, the arm folded, lamp white
- kr_cradle_sapling    a sapling, the arm raised and watering it, lamp cyan (pulsing)
- kr_cradle_young      a young tree in leaf, the arm folded, lamp cyan (pulsing)
- kr_cradle_ripe_<k>   the grown tree with four glowing fruit in seed k's colour (items.yml fruit_colour), lamp gold;
                       k: ironwood, skyseed, pearl, stonefruit, aimgrain, quickpod, clover
- kr_cradle_bare       the grown tree, no fruit, lamp green
- kr_typebed_empty / _growing / _ripe / _eaten: the same bed with a brass name plate and a pale type tree (none,
  young, grown with four pale-gold fruit, grown), lamps white, cyan, gold, green

The bed: a round stone planter 560 across and 112 tall (knee height to the 192-tall party), the lamp set in its rim
facing the front (glTF +Z), the arm on the rim behind and to the right. Origin at the bed's bottom centre; each row's
binding height is its own extent, so every row is drawn at scale 1 (binding.py writes them).
"""
import json
import math
import os
import sys

import bmesh
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'kr_structures_claude', 'setpieces'))
import _sp  # noqa: E402

EXPORT = os.path.join(HERE, '..', 'export')
PARTS = os.path.join(EXPORT, 'parts')
R_OUT, R_IN, H_RIM, H_SOIL = 280.0, 236.0, 112.0, 92.0
KINDS = {  # items.yml seed.fruit_colour
    'ironwood': '#c43a28', 'skyseed': '#3f5fb8', 'pearl': '#e9e4d2', 'stonefruit': '#5a3a5e',
    'aimgrain': '#d6a93a', 'quickpod': '#5fae4f', 'clover': '#b9c2c8',
}
LAMPS = {'white': (1.0, 1.0, 0.95), 'cyan': (0.35, 0.92, 1.0), 'gold': (1.0, 0.72, 0.22), 'green': (0.35, 1.0, 0.45)}


def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexcol(h):
    return tuple(srgb_to_lin(int(h[i:i + 2], 16) / 255.0) for i in (1, 3, 5))


def mats():
    m = {}
    m['stone'] = _sp.material('kr_cradle_stone', color=(0.62, 0.57, 0.46, 1.0), roughness=0.85)
    m['soil'] = _sp.material('kr_cradle_soil', color=(0.05, 0.03, 0.02, 1.0), roughness=1.0)
    m['arm'] = _sp.material('kr_cradle_arm', color=(0.7, 0.65, 0.52, 1.0), roughness=0.5)
    m['joint'] = _sp.material('kr_cradle_joint', color=(0.05, 0.05, 0.05, 1.0), roughness=0.4, metallic=1.0)
    m['brass'] = _sp.material('kr_typebed_plate', color=(0.6, 0.38, 0.1, 1.0), roughness=0.35, metallic=1.0)
    m['water'] = _sp.material('kr_cradle_water', color=(0.6, 0.8, 1.0, 0.45), blend=True, double=True,
                              roughness=0.1, extras={'openyamm_uv_scroll': [0.0, -1.2]})
    return m


def lamp_mat(colour):
    c = LAMPS[colour]
    extras = {'openyamm_pulse': [0.6, 2.0]} if colour == 'cyan' else {}
    return _sp.material(f'kr_cradle_lamp_{colour}', color=(*c, 1.0), emit_color=(*c, 1.0), emit_strength=3.0,
                        roughness=0.2, extras=extras)


def ring(name, sides, r0, r1, z0, z1, mat):
    """An open annulus prism (outer wall, inner wall, top), counter-clockwise rings."""
    v, f, uv = [], [], []
    for r, z in ((r1, z0), (r1, z1), (r0, z1), (r0, z0)):
        for i in range(sides):
            a = 2 * math.pi * i / sides
            v.append((r * math.cos(a), r * math.sin(a), z))
    n = sides
    for i in range(n):
        j = (i + 1) % n
        f.append((i, j, n + j, n + i))                 # outer wall
        f.append((n + i, n + j, 2 * n + j, 2 * n + i))  # top
        f.append((2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i))   # inner wall, facing in
        for _ in range(3):
            uv.append([(i / n * 4, 0), ((i + 1) / n * 4, 0), ((i + 1) / n * 4, 1), (i / n * 4, 1)])
    return _sp.mesh_object(name, v, f, uv, [mat])


def disc(name, sides, r, z, mat):
    v = [(r * math.cos(2 * math.pi * i / sides), r * math.sin(2 * math.pi * i / sides), z) for i in range(sides)]
    uv = [[(0.5 + 0.5 * math.cos(2 * math.pi * i / sides), 0.5 + 0.5 * math.sin(2 * math.pi * i / sides))
           for i in range(sides)]]
    return _sp.mesh_object(name, v, [tuple(range(sides))], uv, [mat])


def sphere(name, centre, radius, mat, subdiv=1, squash=1.0):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=radius)
    for v in bm.verts:
        v.co.z *= squash
        v.co.x += centre[0]
        v.co.y += centre[1]
        v.co.z += centre[2]
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    uv = me.uv_layers.new(name='UVMap')
    for li in range(len(uv.data)):
        uv.data[li].uv = (0.5, 0.5)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def tube(name, points, radii, mat, sides=6):
    """A tapered tube along points (x, y, z) with a radius per point; capped at the top."""
    from mathutils import Vector
    pts = [Vector(p) for p in points]
    v, f, uv = [], [], []
    for k, (p, r) in enumerate(zip(pts, radii)):
        d = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
        a = d.orthogonal().normalized()
        b = d.cross(a).normalized()
        for i in range(sides):
            t = 2 * math.pi * i / sides
            v.append(tuple(p + (a * math.cos(t) + b * math.sin(t)) * r))
    for k in range(len(pts) - 1):
        for i in range(sides):
            j = (i + 1) % sides
            f.append((k * sides + i, k * sides + j, (k + 1) * sides + j, (k + 1) * sides + i))
            uv.append([(i / sides, k), ((i + 1) / sides, k), ((i + 1) / sides, k + 1), (i / sides, k + 1)])
    top = len(pts) - 1
    f.append(tuple(top * sides + i for i in range(sides)))
    uv.append([(0.5, 0.5)] * sides)
    ob = _sp.mesh_object(name, v, f, uv, [mat], smooth=True)
    # Make every face point away from the tube's axis (the frames' handedness can flip the order).
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data)
    bm.free()
    return ob


# Wave 1: the painted bed (route BP, export/kr_cradle_bed.glb: ring, soil, lamp housing and the arm's column; built
# at 1/80 m a unit, so scaled by 80 back to map units) and the arm as two parts with clips (build_arm.py,
# arm_clips.py), so the rows carry only the bed, the lens, the tree, its fruit and the type bed's plate.
BED_GLB = os.path.join(EXPORT, 'kr_cradle_bed.glb')
PAINTED = os.path.exists(BED_GLB)


def bed(m, lamp):
    if PAINTED:
        before = set(bpy.context.scene.objects)
        bpy.ops.import_scene.gltf(filepath=BED_GLB)
        for ob in set(bpy.context.scene.objects) - before:
            if ob.type == 'MESH' and '_LOD' not in ob.name:
                for key in list(ob.data.keys()):       # imported glTF extras (no stale LOD references)
                    del ob.data[key]
                ob.scale = (80.0, 80.0, 80.0)
                bpy.context.view_layer.objects.active = ob
                for o in bpy.context.scene.objects:
                    o.select_set(o == ob)
                bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
            elif ob.type == 'MESH' or ob.type == 'EMPTY':
                bpy.data.objects.remove(ob, do_unlink=True)
    else:
        ring('bed_ring', 24, R_IN, R_OUT, 0.0, H_RIM, m['stone'])
        disc('bed_soil', 24, R_IN + 2, H_SOIL, m['soil'])
        # Lamp housing in the rim's front (-Y), the lens a small sphere.
        _sp.box_object('lamp_housing', -26, -R_OUT - 14, 34, 26, -R_OUT + 6, 86, m['stone'])
    if PAINTED:
        # The lantern's glass on the post (front left, 250 degrees; build_cradle_bed.py PA): six-sided, glowing.
        a = math.radians(250)
        px, py = (R_IN + R_OUT) / 2 * math.cos(a), (R_IN + R_OUT) / 2 * math.sin(a)
        glass = _sp.prism_object('lamp_lens', 6, 12, H_RIM + 60, H_RIM + 88, lamp_mat(lamp))
        for v in glass.data.vertices:
            v.co.x += px
            v.co.y += py
    else:
        sphere('lamp_lens', (0, -R_OUT - 14, 60), 15, lamp_mat(lamp), subdiv=1)


def arm(m, pose):
    """The watering arm on the rim, behind and to the right (+X, +Y): folded flat along the rim, or raised and
    bent over the bed's middle with a stream of water (the `water` clip's pose)."""
    a0 = math.radians(50)
    bx, by = (R_IN + R_OUT) / 2 * math.cos(a0), (R_IN + R_OUT) / 2 * math.sin(a0)
    base = _sp.prism_object('arm_base', 8, 30, H_RIM, H_RIM + 40, m['joint'])
    for v in base.data.vertices:
        v.co.x += bx
        v.co.y += by
    obs = []
    base_top = (bx, by, H_RIM + 40)
    if pose == 'folded':
        # Lying along the rim: the upper arm back over the base, the forearm folded beside it.
        tang = (-math.sin(a0), math.cos(a0))
        elbow = (bx + tang[0] * 150, by + tang[1] * 150, H_RIM + 52)
        tip = (bx + tang[0] * 20, by + tang[1] * 20, H_RIM + 74)
    else:
        elbow = (bx * 0.8, by * 0.8, H_RIM + 210)
        tip = (bx * 0.2, by * 0.2, H_RIM + 170)
    obs.append(tube('arm_upper', [base_top, elbow], [20, 17], m['arm'], sides=6))
    obs.append(sphere('arm_elbow', elbow, 22, m['joint'], subdiv=1))
    obs.append(tube('arm_fore', [elbow, tip], [16, 12], m['arm'], sides=6))
    obs.append(sphere('arm_nozzle', tip, 15, m['joint'], subdiv=1))
    if pose == 'water':
        # The stream: an open cone from the nozzle to the soil, scrolling.
        top, foot = tip, (tip[0] * 0.6, tip[1] * 0.6, H_SOIL)
        v, f, uv = [], [], []
        s = 6
        for z_end, (cx, cy, cz), r in ((0, top, 4.0), (1, foot, 26.0)):
            for i in range(s):
                t = 2 * math.pi * i / s
                v.append((cx + r * math.cos(t), cy + r * math.sin(t), cz))
        for i in range(s):
            j = (i + 1) % s
            f.append((i, j, s + j, s + i))
            uv.append([(i / s, 0), ((i + 1) / s, 0), ((i + 1) / s, 3), (i / s, 3)])
        _sp.mesh_object('water', v, f, uv, [m['water']])


TREE = {('sapling', False): 'cradle_sapling', ('young', False): 'cradle_young', ('grown', False): 'cradle_grown',
        ('young', True): 'cradle_type_young', ('grown', True): 'cradle_type_grown'}
with open(os.path.join(HERE, 'anchors.json')) as _fh:
    ANCHORS = json.load(_fh)


def fruit(species, colour_lin, name):
    """Four glowing fruit on the tree's crown (compose.py's anchors: the outermost leaves of the crown's lower half,
    toward the lamp's side), each hanging a little under its anchor."""
    mat = _sp.material(name, color=(*colour_lin, 1.0), emit_color=(*colour_lin, 1.0), emit_strength=1.6,
                       roughness=0.3)
    for k, (x, y, z) in enumerate(ANCHORS[species]['fruit_blender']):
        sphere(f'fruit_{k}', (x, y, z - 8), 22, mat, subdiv=2, squash=1.2)


def plate(m):
    _sp.box_object('name_plate', 60, -R_OUT - 8, 40, 170, -R_OUT + 2, 86, m['brass'])


def join_all():
    obs = [ob for ob in bpy.context.scene.objects if ob.type == 'MESH']
    for ob in bpy.context.scene.objects:
        ob.select_set(ob.type == 'MESH')
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    obs[0].name = 'parts'
    return obs[0]


def build(row, lamp, age=None, arm_pose='folded', kind=None, pale=False, typebed=False):
    _sp.reset()
    m = mats()
    bed(m, lamp)
    if not PAINTED:
        arm(m, arm_pose)
    if typebed:
        plate(m)
    species = TREE[(age, pale)] if age else None
    if kind:
        colour = (1.0, 0.78, 0.36) if kind == 'type' else hexcol(KINDS[kind])
        fruit(species, colour, f'kr_fruit_{kind}')
    join_all()
    path = _sp.export(row, PARTS)
    zmax = max(v.co.z for ob in bpy.context.scene.objects if ob.type == 'MESH' for v in ob.data.vertices)
    zmin = min(v.co.z for ob in bpy.context.scene.objects if ob.type == 'MESH' for v in ob.data.vertices)
    return {'row': row, 'parts': os.path.relpath(path, os.path.join(HERE, '..')), 'tree': species,
            'extent': round(zmax - zmin, 3), 'triangles': _sp.tri_count()}


def main():
    rows = [build('kr_cradle_empty', 'white'),
            build('kr_cradle_sapling', 'cyan', age='sapling', arm_pose='water'),
            build('kr_cradle_young', 'cyan', age='young')]
    for k in KINDS:
        rows.append(build(f'kr_cradle_ripe_{k}', 'gold', age='grown', kind=k))
    rows.append(build('kr_cradle_bare', 'green', age='grown'))
    rows.append(build('kr_typebed_empty', 'white', typebed=True))
    rows.append(build('kr_typebed_growing', 'cyan', age='young', pale=True, typebed=True))
    rows.append(build('kr_typebed_ripe', 'gold', age='grown', pale=True, typebed=True, kind='type'))
    rows.append(build('kr_typebed_eaten', 'green', age='grown', pale=True, typebed=True))
    with open(os.path.join(HERE, 'rows.json'), 'w') as fh:
        json.dump(rows, fh, indent=1)
    print('ROWS', len(rows))


main()
