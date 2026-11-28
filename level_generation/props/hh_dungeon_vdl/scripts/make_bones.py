"""Lane V-DL (level_generation/projects/hesper_hive/lanes/V-DL.md): procedural bone decorations for the D08-D14 look
pass, no Meshy. Curved ivory ribs (pointed arches on two feet) in a few aspect ratios, and a curved tusk; built with
V-L2's round bone primitive (`vlm.bone`: round tapered section, keel ridge, dark glassy collar at the feet, ringed horn
on the concave side), then smooth-shaded and exported as decoration GLBs with the face textures embedded.

    blender --background --factory-startup --python-exit-code 1 --python make_bones.py

Writes ../export/<name>.glb. Models: origin bottom centre; a rib spans Blender X (feet at x = +-W/2, z = 0) in the
XZ plane; the tusk stands at the origin and curves toward +X. The binding's `height` scales each uniformly.
"""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.isdir(os.path.join(REPO, 'level_generation')):
    REPO = os.path.dirname(REPO)
sys.path.insert(0, os.path.join(REPO, 'level_generation/projects/hesper_hive/maps/vharakesh/landmarks'))
import vlm  # noqa: E402

# Ivory all round (V-L2's ringed-horn underside repeats its ivory-to-black picture along a long rib: candy stripes).
vlm.BONE_UNDER = None

TEX = os.path.join(REPO, 'output/hesper_hive/root/worlds/hesper/textures_x2')
OUT = os.path.join(HERE, '..', 'export')

# Rib aspects (span / rise), named by ten times the aspect.
RIB_ASPECTS = [1.0, 1.4, 2.0, 2.8, 4.0]
NOMINAL_H = 1000.0


def rib_spine(w, h, steps=18):
    """A gently pointed arch from (-w/2, 0) over (0, h) to (w/2, 0): two cubic Beziers meeting at the apex."""
    a = w / 2.0
    right = vlm.bezier((a, 0, 0), (a, 0, 0.62 * h), (0.42 * a, 0, 0.97 * h), (0, 0, h), steps)
    left = [(-p[0], p[1], p[2]) for p in right]                      # (-a, 0) up to the apex
    return left + [tuple(p) for p in reversed(right[:-1])]           # then down to (a, 0)


META = {}


def build_rib(aspect, name):
    h = NOMINAL_H
    w = aspect * h
    spine = rib_spine(w, h)
    n = len(spine)
    r_mid = 0.06 * math.sqrt(w * h)
    radii = []
    for i in range(n):
        t = abs(i / (n - 1) - 0.5) * 2          # 1 at the feet, 0 at the apex
        # Thick at the feet, thinner over the apex, with two knuckles a side (the paintings' jointed bone).
        knuckle = sum(0.14 * math.exp(-((t - tk) / 0.05) ** 2) for tk in (0.35, 0.7))
        radii.append(r_mid * (0.75 + 0.6 * t ** 1.5 + knuckle))
    part = vlm.Part('rib')
    vlm.bone(part, spine, radii, flat=0.85, normal=(0, 1, 0), root=0.1, tip=False, cap_root=True, sides=12)
    # The spine and radii (for the gens' fit under a ceiling): smoothed as bone() does, every 1/40 of the span.
    dense = vlm._catmull([vlm.V(p) for p in spine], per=12)
    acc = vlm._arclen(dense)
    rpar = [a / acc[-1] for a in vlm._arclen([vlm.V(p) for p in spine])]
    samples = []
    for k in range(41):
        pt, _ = vlm._at(dense, acc, acc[-1] * k / 40)
        samples.append([round(pt.x, 1), round(pt.z, 1), round(vlm._interp(radii, rpar, k / 40), 1)])
    META[name] = {'kind': 'rib', 'aspect': aspect, 'half_span': w / 2, 'rise': h, 'spine': samples}
    return [part]


def build_tusk():
    h = NOMINAL_H
    part = vlm.Part('tusk')
    vlm.tusk_b(part, (0, 0, 0), (0.06 * h, 0, 0.55 * h), (0.46 * h, 0, h), 0.12 * h, steps=8, flat=0.9,
               root=0.22, cap_root=True, sides=12)
    return [part]


def build_horn():
    """A throne horn (painting d12_a): rising from its root, first leaning out, then sweeping up and back in, its tip
    a little inside the root's line, so a mirrored pair reads as a lyre round a throne's back."""
    h = NOMINAL_H
    part = vlm.Part('horn')
    spine = vlm.bezier((0, 0, 0), (-0.32 * h, 0, 0.3 * h), (-0.22 * h, 0, 0.82 * h), (0.1 * h, 0, h), 12)
    n = len(spine)
    radii = [0.085 * h * (1 - (i / (n - 1)) ** 1.1) + 2 for i in range(n)]
    vlm.bone(part, spine, radii, flat=0.9, root=0.18, tip=True, cap_root=True, sides=12, normal=(0, 1, 0))
    return [part]


def build_crucible(tip_deg=0.0):
    """A horned black-iron crucible (paint-over d08_smelting): a round-bellied bowl of forge iron, a molten top
    (glowing), six short ivory horns round the lip curving out, two lugs for the chains. Nominal radius 500, the
    lip at 760. `tip_deg`: tipped about the Y axis (the pouring one), the lip's low side toward +X."""
    import math as m
    from mathutils import Matrix, Vector
    part = vlm.Part('crucible')
    prof = [(0.0, 0.0), (300, 20), (430, 120), (500, 300), (510, 520), (470, 700), (520, 740), (520, 780),
            (440, 780)]
    sides = 20
    rot = Matrix.Rotation(m.radians(tip_deg), 3, 'Y')

    def P(r, z, a):
        v = Vector((r * m.cos(a), r * m.sin(a), z))
        return tuple(rot @ v)
    rings = [[P(r, z, 2 * m.pi * j / sides) for j in range(sides)] for r, z in prof]
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        vlen = ((prof[i + 1][0] - prof[i][0]) ** 2 + (prof[i + 1][1] - prof[i][1]) ** 2) ** 0.5
        v0 = sum(((prof[k + 1][0] - prof[k][0]) ** 2 + (prof[k + 1][1] - prof[k][1]) ** 2) ** 0.5
                 for k in range(i)) / 256.0
        for j in range(sides):
            jj = (j + 1) % sides
            quad = [r0[j], r0[jj], r1[jj], r1[j]]
            uvs = [(j / sides * 12, v0), ((j + 1) / sides * 12, v0), ((j + 1) / sides * 12, v0 + vlen / 256),
                   (j / sides * 12, v0 + vlen / 256)]
            mid = Vector(rot @ Vector((0, 0, (prof[i][1] + prof[i + 1][1]) / 2)))
            c = sum((Vector(p) for p in quad), Vector()) / 4
            part.face(quad, 'hh_forgeir', out=tuple(c - mid) if i < len(rings) - 2 else (0, 0, 1), uvs=uvs)
    # The molten top just under the lip.
    top = [P(455, 730, 2 * m.pi * j / sides) for j in range(sides)]
    part.face(top, 'hh_molten', out=tuple(rot @ Vector((0, 0, 1))),
              uvs=[(0.5 + 0.9 * m.cos(2 * m.pi * j / sides), 0.5 + 0.9 * m.sin(2 * m.pi * j / sides))
                   for j in range(sides)])
    # Six horns round the lip.
    for k in range(6):
        a = 2 * m.pi * (k + 0.5) / 6
        ca, sa = m.cos(a), m.sin(a)
        base = Vector((480 * ca, 480 * sa, 560))
        mid_ = Vector((620 * ca, 620 * sa, 700))
        tipp = Vector((640 * ca, 640 * sa, 940))
        pts = vlm.curve(tuple(rot @ base), tuple(rot @ mid_), tuple(rot @ tipp), 6)
        n = len(pts)
        vlm.bone(part, pts, [42 * (1 - (i / (n - 1)) ** 1.1) + 3 for i in range(n)], flat=0.9, root=0.25,
                 tip=True, sides=8)
    # Two chain lugs.
    for sgn in (-1, 1):
        a0 = Vector((0, sgn * 470, 640))
        vlm.bone(part, [tuple(rot @ a0), tuple(rot @ (a0 + Vector((0, sgn * 60, 120)))),
                        tuple(rot @ (a0 + Vector((0, 0, 220))))], [26, 26, 26], mat='hh_forgeir', root=0.0, tip=False,
                 sides=8)
    return [part]


def build_root():
    """A twisted root trunk (paint-over d14_nexus): four bark strands winding a half turn round a core 1,000
    tall, flared at the foot and spreading at the top into the ceiling, three thin molten cracks glowing between
    them. Stands round a pillar of radius ~160 (the strands' inner side at ~90)."""
    import math as m
    part = vlm.Part('root')
    h = NOMINAL_H
    for k in range(4):
        a0 = 2 * m.pi * k / 4
        pts = []
        for i in range(13):
            t = i / 12
            a = a0 + t * m.pi
            rr = 118 + 100 * (1 - t) ** 3 + 80 * t ** 4
            pts.append((rr * m.cos(a), rr * m.sin(a), -20 + t * (h + 40)))
        # (round 2: thinner strands; the first trunks filled the nexus view)
        radii = [44 + 26 * (1 - i / 12) ** 2 + 6 * m.sin(i * 1.7 + k) for i in range(13)]
        vlm.bone(part, pts, radii, mat='hh_fleshvn', root=0.0, tip=False, sides=10, cap_root=True)
    for k in range(3):
        a0 = 2 * m.pi * (k + 0.5) / 4 + 0.3
        pts = [((132 + 30 * (1 - i / 8)) * m.cos(a0 + i / 8 * m.pi * 0.9),
                (132 + 30 * (1 - i / 8)) * m.sin(a0 + i / 8 * m.pi * 0.9), 80 + i / 8 * (h - 220)) for i in range(9)]
        vlm.bone(part, pts, [9] * 9, mat='hh_molten', root=0.0, tip=False, sides=6, min_r=5)
    return [part]


# The decorations' ivory a little darker than the face texture (a model is lit at full by the light grid: next to
# lava it read chalk white).
DARKEN = {'hh_ivory': 0.82, 'hh_forgeir': 0.55}


def textured_material(name):
    mat = bpy.data.materials.get(name)
    if mat is None:
        return
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    img_path = os.path.join(TEX, name + '.png')
    if name in DARKEN:
        # Written by scripts/darken.py (Blender's Python has no PIL).
        img_path = os.path.join(OUT, '..', 'work', name + '_dark.png')
    img = bpy.data.images.load(img_path, check_existing=True)
    node = nt.nodes.new('ShaderNodeTexImage')
    node.image = img
    nt.links.new(node.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.65 if name == 'hh_ivory' else 0.5
    bsdf.inputs['Metallic'].default_value = 0.0


def export(path, parts, name=None):
    vlm.reset()
    objs = [p.build() for p in parts if p.count()]
    import bmesh
    for obj in objs:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.6)
        bm.to_mesh(obj.data)
        bm.free()
        for poly in obj.data.polygons:
            poly.use_smooth = True
    for tex in ('hh_ivory', 'hh_horn', 'hh_glascl', 'hh_forgeir', 'hh_molten', 'hh_fleshvn'):
        textured_material(tex)
    mol = bpy.data.materials.get('hh_molten')
    if mol is not None:
        nt = mol.node_tree
        bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
        img = next(n for n in nt.nodes if n.type == 'TEX_IMAGE')
        nt.links.new(img.outputs['Color'], bsdf.inputs['Emission Color'])
        bsdf.inputs['Emission Strength'].default_value = 1.0
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=False, export_apply=True)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs)
    xs = [v.co.x for o in objs for v in o.data.vertices]
    zs = [v.co.z for o in objs for v in o.data.vertices]
    key = name or os.path.basename(path)[:-4]
    META.setdefault(key, {'kind': 'tusk'})
    META[key].update({'zmin': round(min(zs), 1), 'zmax': round(max(zs), 1), 'xmin': round(min(xs), 1),
                      'xmax': round(max(xs), 1), 'triangles': tris})
    print(f'wrote {os.path.basename(path)}: triangles {tris}, x {min(xs):.0f}..{max(xs):.0f}, '
          f'z {min(zs):.0f}..{max(zs):.0f}')


def main():
    for aspect in RIB_ASPECTS:
        name = f'hh_vdl_rib{round(aspect * 10)}'
        export(os.path.join(OUT, name + '.glb'), build_rib(aspect, name), name)
    export(os.path.join(OUT, 'hh_vdl_tusk.glb'), build_tusk())
    export(os.path.join(OUT, 'hh_vdl_horn.glb'), build_horn())
    export(os.path.join(OUT, 'hh_vdl_root.glb'), build_root())
    export(os.path.join(OUT, 'hh_vdl_crucible.glb'), build_crucible(0.0))
    export(os.path.join(OUT, 'hh_vdl_crucible_tip.glb'), build_crucible(-35.0))
    import json
    with open(os.path.join(OUT, 'models.json'), 'w') as f:
        json.dump(META, f, indent=1)


main()
