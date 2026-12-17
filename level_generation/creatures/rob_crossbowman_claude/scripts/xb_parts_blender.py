"""Crossbowman (lane L6b): UV layouts of the new rigid parts and their head-camera renders for L1's paint masters.

1. Each part (work/l6b/parts/<name>.npz from xb_parts.py, glTF coordinates of the bind pose) becomes a mesh, is laid
   out by claude_shared/uv_atlas.py (size 1024) and exported alone as work/l6b/parts/<name>_uv.glb (bind pose, glTF
   coordinates; xb_attach.py turns it into an attachment in its joint's space). Skipped with --no-uv.
2. Renders per tier t (a, b, c) of its viewer GLB (review/viewer/rob_crossbowman_<t>_candidate.glb, the tier's paint
   with ramps baked) in the REST pose, the old horned helmet dropped (every loose part whose lowest point is at or above
   1.48 m: the dome, horns and spike; the skull under it is closed, head_probe.py), with that tier's new parts in
   neutral grey (flat, even light):
     head  views 00_three_quarter (front turned 40 deg toward his right), 01_front, 02_back, 03_left (he faces IMAGE
           LEFT), 04_right; cut 0.1 head lengths under the neck, 2.2 head lengths round the head axis; 1254 px;
     bust  (tier c, for the shoulder plates) the same five views, 3 head lengths under the neck, 5 round the axis.
   Orthographic, transparent. cameras.json beside them (camera locations, view directions, ortho scale, cut).
   A second set <view>_id.png paints each part in its own flat colour (part masks for L1 and the projection).

Usage: run_creature_blender.sh --token T rob_crossbowman_claude/scripts/xb_parts_blender.py -- <out dir> [--no-uv]
       [--tiers a,b,c] [--uv-parts pldr_l,pldr_r]"""
import json
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]
NO_UV = '--no-uv' in argv
UV_PARTS = argv[argv.index('--uv-parts') + 1].split(',') if '--uv-parts' in argv else None
TIERS = argv[argv.index('--tiers') + 1].split(',') if '--tiers' in argv else ['a', 'b', 'c']
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARTS = os.path.join(HERE, 'work', 'l6b', 'parts')
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'level_generation', 'creatures', 'claude_shared'))
TIER_PARTS = {'a': ['helm_a'], 'b': ['helm_b'], 'c': ['helm_c', 'pltop_l', 'pltop_r']}
ID_COLOURS = {'helm_a': (1, 0, 0), 'helm_b': (0, 1, 0), 'helm_c': (0, 0, 1), 'pldr_l': (1, 1, 0), 'pldr_r': (0, 1, 1),
              'pltop_l': (1, 0, 1), 'pltop_r': (1, 0.5, 0)}
RES = 1254


def to_blender(p):
    return np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1)


def part_object(name):
    d = np.load(os.path.join(PARTS, f'{name}.npz'))
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in to_blender(d['pos'])], [], [tuple(int(i) for i in t) for t in d['tri']])
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return ob


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


# ---------------------------------------------------------------- 1. UV layouts
if not NO_UV:
    import uv_atlas
    report = {}
    for name in sorted(UV_PARTS or {p for v in TIER_PARTS.values() for p in v}):
        clear_scene()
        ob = part_object(name)
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        r = uv_atlas.unwrap(ob, size=1024, margin_px=4)
        report[name] = {k: r[k] for k in r if isinstance(r[k], (int, float, str))}
        print('PARTUV', name, {k: report[name][k] for k in list(report[name])[:12]})
        bpy.ops.export_scene.gltf(filepath=os.path.join(PARTS, f'{name}_uv.glb'), export_format='GLB',
                                  use_selection=True, export_yup=True, export_materials='NONE',
                                  export_normals=True, export_texcoords=True)
    json.dump(report, open(os.path.join(PARTS, 'uv_report.json'), 'w'), indent=1, default=str)

# ---------------------------------------------------------------- 2. renders
os.makedirs(OUT, exist_ok=True)
for tier in TIERS:
    for mode in (['head', 'bust'] if tier == 'c' else ['head']):
        clear_scene()
        glb = os.path.join(HERE, 'review', 'viewer', f'rob_crossbowman_{tier}_candidate.glb')
        bpy.ops.import_scene.gltf(filepath=glb)
        sc = bpy.context.scene
        arm = next(o for o in sc.objects if o.type == 'ARMATURE')
        arm.data.pose_position = 'REST'
        if arm.animation_data:
            arm.animation_data.action = None
        meshes = [o for o in sc.objects if o.type == 'MESH']
        # LOD0 by name: the shadow mesh (same triangles, the body material on the head) showed through the nose
        mesh = next((o for o in meshes if o.data.name in ('M154', 'M154.001') or o.name == 'M154'),
                    max(meshes, key=lambda o: len(o.data.vertices)))
        print('BODY MESH', mesh.name, mesh.data.name, len(mesh.data.vertices), [o.name for o in meshes])
        for o in meshes:
            if o is not mesh:
                bpy.data.objects.remove(o)
        bpy.context.view_layer.update()
        head = arm.data.bones['B_Head']
        neck = arm.data.bones['B_Neck']
        hp = arm.matrix_world @ head.head_local
        np_ = arm.matrix_world @ neck.head_local
        HL = hp.z - np_.z
        cz, rad = {'head': (np_.z - 0.1 * HL, 2.2 * HL), 'bust': (np_.z - 3.0 * HL, 5.0 * HL)}[mode]
        for m in list(mesh.modifiers):
            if m.type == 'ARMATURE':
                bpy.context.view_layer.objects.active = mesh
                bpy.ops.object.modifier_apply(modifier=m.name)
        mesh.parent = None
        mw = mesh.matrix_world.copy()
        me = mesh.data
        bm = bmesh.new()
        bm.from_mesh(me)
        seen, drop = set(), []
        for f in bm.faces:
            if f.index in seen:
                continue
            stack, part = [f], []
            seen.add(f.index)
            while stack:
                x = stack.pop()
                part.append(x)
                for e in x.edges:
                    for y in e.link_faces:
                        if y.index not in seen:
                            seen.add(y.index)
                            stack.append(y)
            zmin = min((mw @ v.co).z for x in part for v in x.verts)
            if zmin >= 1.48:
                drop += part
        bmesh.ops.delete(bm, geom=drop, context='FACES')

        def cut_away(p):
            return p.z < cz or math.hypot(p.x - hp.x, p.y - hp.y) > rad
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if cut_away(mw @ v.co)], context='VERTS')
        bm.to_mesh(me)
        bm.free()
        bpy.data.objects.remove(arm)
        grey = bpy.data.materials.new('part_grey')
        grey.use_nodes = True
        bsdf = grey.node_tree.nodes['Principled BSDF']
        bsdf.inputs['Base Color'].default_value = (0.42, 0.43, 0.45, 1)
        bsdf.inputs['Roughness'].default_value = 0.6
        parts = []
        for name in TIER_PARTS[tier]:
            if mode == 'head' and name.startswith('pl'):
                continue
            ob = part_object(name)
            ob.data.materials.append(grey)
            parts.append(ob)
        objs = [mesh] + parts
        pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        centre = (lo + hi) / 2
        ortho = max(hi.x - lo.x, hi.y - lo.y, hi.z - lo.z) / 0.8
        sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [
            e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
        sc.render.film_transparent = True
        sc.render.resolution_x = sc.render.resolution_y = RES
        sc.render.image_settings.file_format = 'PNG'
        sc.render.image_settings.color_mode = 'RGBA'
        sc.view_settings.view_transform = 'Standard'
        world = bpy.data.worlds.new('w')
        sc.world = world
        world.use_nodes = True
        bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
        bg.inputs[0].default_value = (1, 1, 1, 1)
        bg.inputs[1].default_value = 0.6
        # a soft key light so the grey shells show their form
        ld = bpy.data.lights.new('key', 'SUN')
        ld.energy = 2.0
        lo_ = bpy.data.objects.new('key', ld)
        sc.collection.objects.link(lo_)
        lo_.rotation_euler = (math.radians(50), 0, math.radians(-30))
        fwd = Vector((0, -1, 0))
        side = fwd.cross(Vector((0, 0, 1)))      # his right (-x)
        tq = (fwd * math.cos(math.radians(40)) + side * math.sin(math.radians(40))).normalized()
        views = {'00_three_quarter': tq, '01_front': fwd, '02_back': -fwd, '03_left': -side, '04_right': side}
        sub = os.path.join(OUT, f'{tier}_{mode}')
        os.makedirs(sub, exist_ok=True)
        cams = {}
        for vname, dv in views.items():
            cd = bpy.data.cameras.new(vname)
            cd.type = 'ORTHO'
            cd.ortho_scale = ortho
            co = bpy.data.objects.new(vname, cd)
            sc.collection.objects.link(co)
            co.location = centre + dv * 3.0
            co.rotation_euler = (-dv).to_track_quat('-Z', 'Y').to_euler()
            sc.camera = co
            sc.render.filepath = os.path.join(sub, f'{vname}.png')
            bpy.ops.render.render(write_still=True)
            cams[vname] = {'location': list(co.location), 'view_dir': list(-dv), 'ortho_scale': ortho}
        # id pass: every object flat emissive in its colour (body black)
        def flat(name, rgb):
            m = bpy.data.materials.new(name)
            m.use_nodes = True
            nt = m.node_tree
            for n in list(nt.nodes):
                nt.nodes.remove(n)
            em = nt.nodes.new('ShaderNodeEmission')
            em.inputs[0].default_value = (*rgb, 1)
            outn = nt.nodes.new('ShaderNodeOutputMaterial')
            nt.links.new(em.outputs[0], outn.inputs[0])
            return m
        black = flat('id_body', (0, 0, 0))
        mesh.data.materials.clear()
        mesh.data.materials.append(black)
        for p in mesh.data.polygons:
            p.material_index = 0
        for ob in parts:
            ob.data.materials.clear()
            ob.data.materials.append(flat('id_' + ob.name, ID_COLOURS[ob.name]))
        sc.view_settings.view_transform = 'Standard'
        sc.world = None
        for vname in views:
            sc.camera = bpy.data.objects[vname]
            sc.render.filepath = os.path.join(sub, f'{vname}_id.png')
            bpy.ops.render.render(write_still=True)
        json.dump({'glb': glb, 'pose': 'rest', 'mode': mode, 'cut_z': cz, 'cut_radius': rad, 'centre': list(centre),
                   'resolution': RES, 'blender_axes': 'x right(his left), -y front, z up', 'parts': [o.name for o in parts],
                   'id_colours': {o.name: ID_COLOURS[o.name] for o in parts}, 'cameras': cams},
                  open(os.path.join(sub, 'cameras.json'), 'w'), indent=1)
        print('RENDERED', tier, mode, sub)
