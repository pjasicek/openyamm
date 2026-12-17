"""Water spirit geometry, step 2: the flat parts of each tier on the cut body (work/geom_v3.blend), from the outlines
read off the tier masters (work/part_outlines.json, part_outlines.py), and B's hip fins (procedural: they lie against
the hips, so the silhouettes do not show them).
- crest (A): the side outline in the plane x = the head's centre; rigid on Head.
- crown (B), hood (C): the front outline in a plane behind the head (z = head centre - 5 cm; the head hides the middle);
  rigid on Head.
- fluke (every tier): the side outline past the model's tail tip, laid along the tail tip's own direction (the rest
  pose curls the tail end to the left, the masters draw it straight back), vertical; rigid on the tail joint nearest it.
- hip fins (B): a ribbed fan on each hip side, root on the body surface, pointing back and 30 degrees out; on Pelvis.
Each part is an n-gon filled with beauty triangles, made 8 mm thick (solidify, rims kept). Saves one blend and one
skinned preview GLB per tier with the parts joined into Body.
Usage: run_creature_blender.sh ... ws_parts.py -- <geom blend> <outlines json> <out dir> <rev>"""
import json
import math
import sys

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:]
BLEND, OUTLINES, OUT, REV = args[:4]
outlines = json.load(open(OUTLINES))
THICK = 0.008


def g2b(x, y, z):   # glTF (x, y up, z forward) -> Blender (x, -z, y)
    return Vector((x, -z, y))


def load():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    body = bpy.data.objects['Body']
    return arm, body


def make_part(name, pts3, joint, body, arm):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts3]
    f = bm.faces.new(vs)
    bmesh.ops.triangulate(bm, faces=[f], quad_method='BEAUTY', ngon_method='BEAUTY')
    bmesh.ops.beautify_fill(bm, faces=list(bm.faces), edges=list(bm.edges))
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    mod = ob.modifiers.new('solid', 'SOLIDIFY')
    mod.thickness = THICK
    mod.offset = 0.0
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=mod.name)
    vg = ob.vertex_groups.new(name=joint)
    vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
    ob.parent = arm
    am = ob.modifiers.new('Armature', 'ARMATURE')
    am.object = arm
    print('PART', name, 'joint', joint, 'tris', sum(len(p.vertices) - 2 for p in ob.data.polygons))
    return ob


def body_stats(body):
    P = [body.matrix_world @ v.co for v in body.data.vertices]
    head = [p for p in P if p.z > 1.55]
    hc = sum(head, Vector()) / len(head)
    d = [math.hypot(p.x, p.y) for p in P]
    dm = max(d)
    tip = [p for p, r in zip(P, d) if r > dm - 0.12]
    before = [p for p, r in zip(P, d) if dm - 0.5 < r < dm - 0.3]
    tipc = sum(tip, Vector()) / len(tip)
    bc = sum(before, Vector()) / len(before)
    dirv = Vector((tipc.x - bc.x, tipc.y - bc.y, 0)).normalized()
    return hc, tipc, dirv


def nearest_tail_joint(arm, p):
    best = None
    for b in arm.data.bones:
        if b.name.startswith('Tail_'):
            d = (arm.matrix_world @ b.head_local - p).length
            if best is None or d < best[0]:
                best = (d, b.name)
    return best[1]


def hip_fin(side, body, bvh):
    """Root on the hip surface at Blender (x side, y 0.20 back, z 0.84), found by a ray from the body axis outward
    (a ray from outside could hit a hand); fan back (+y) and 30 degrees out."""
    origin = Vector((0.0, 0.20, 0.84))
    hit = bvh.ray_cast(origin, Vector((side, 0, 0)))
    root = hit[0] if hit[0] is not None else Vector((side * 0.45, 0.20, 0.84))
    root = root - Vector((side * 0.01, 0, 0))
    a = math.radians(30)
    u = Vector((side * math.sin(a), math.cos(a), 0))   # back and out
    v = Vector((0, 0, 1))
    prof = [(0.0, 0.12), (0.06, 0.14), (0.13, 0.10), (0.17, 0.04), (0.17, -0.03), (0.13, -0.09), (0.06, -0.12),
            (0.0, -0.10)]
    return [root + u * pu + v * pv for pu, pv in prof]


for tier in ('a', 'b', 'c'):
    arm, body = load()
    hc, tipc, dirv = body_stats(body)
    tip_root = tipc - dirv * 0.06
    parts = []
    for o in outlines:
        if o['tier'] != tier:
            continue
        pts = o['points'][:-1] if o['points'][0] == o['points'][-1] else o['points']
        if o['part'] == 'crest':
            p3 = [g2b(hc.x, y, a) for a, y in pts]
            parts.append(make_part(f'Part_crest_{tier}', p3, 'Head', body, arm))
        elif o['part'] in ('crown', 'hood'):
            z0 = -hc.y - 0.05   # glTF z of the plane: 5 cm behind the head centre
            p3 = [g2b(a, y, z0) for a, y in pts]
            parts.append(make_part(f'Part_{o["part"]}_{tier}', p3, 'Head', body, arm))
        elif o['part'] == 'fluke':
            zr = max(a for a, _ in pts)   # the root column (glTF z just past the model tail tip)
            p3 = [Vector((tip_root.x, tip_root.y, 0)) + dirv * (zr - a) + Vector((0, 0, y)) for a, y in pts]
            joint = nearest_tail_joint(arm, tip_root + dirv * 0.1)
            parts.append(make_part(f'Part_fluke_{tier}', p3, joint, body, arm))
    if tier == 'b':
        dg = bpy.context.evaluated_depsgraph_get()
        bvh = BVHTree.FromObject(body, dg)
        for side in (1, -1):
            parts.append(make_part(f'Part_hipfin_{"L" if side > 0 else "R"}', hip_fin(side, body, bvh), 'Pelvis',
                                   body, arm))
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts:
        p.select_set(True)
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    print('TIER', tier, 'head centre', tuple(round(c, 3) for c in hc), 'tail tip', tuple(round(c, 3) for c in tipc),
          'dir', tuple(round(c, 3) for c in dirv), 'tris', sum(len(p.vertices) - 2 for p in body.data.polygons))
    blend = f'{OUT}/parts_{REV}_{tier}.blend'
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    bpy.ops.object.select_all(action='DESELECT')
    body.select_set(True)
    arm.select_set(True)
    glb = f'{OUT}/parts_{REV}_{tier}_preview.glb'
    bpy.ops.export_scene.gltf(filepath=glb, use_selection=True, export_animations=False, export_skins=True)
    print('SAVED', blend, glb)
