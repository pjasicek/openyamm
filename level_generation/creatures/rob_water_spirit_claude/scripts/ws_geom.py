"""Water spirit geometry, step 1: imports the copied base gorgon (work/base/mm7_m282.glb), keeps LOD0 + rig in the rest
pose and cuts what the variant drops (TIERS.md, CODEX_BRIEF.md): the snake hair (faces mostly on Hair_* joints, and
every island that is mostly hair), the quiver (the small Spine2 islands behind the back), the bow string (StringNock,
StringTips) and the tail's rattle (faces mostly on Tail_28..30). The openings left on the scalp and at the tail tip
are filled (new faces on the existing vertices, so their weights stay) and the patches relaxed. UV-seam splits are
welded (1e-5 m). Saves the blend and a skinned preview GLB.
Usage: run_creature_blender.sh ... ws_geom.py -- <base glb> <out blend> <preview glb> [rattle first joint, default 28]
       [hair share above which a face goes, default 0.25]"""
import sys

import bmesh
import bpy
import numpy as np

args = sys.argv[sys.argv.index('--') + 1:]
GLB, OUT, PREVIEW = args[:3]
RATTLE = int(args[3]) if len(args) > 3 else 28
HAIR = float(args[4]) if len(args) > 4 else 0.25   # faces on the main island deleted above this hair share
RATTLE_J = {f'Tail_{k:02d}' for k in range(RATTLE, 31)}
BOW_J = {'Bow', 'StringNock', 'StringTips', 'Arrow', 'Socket_Arrow_Release'}

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
if arm.animation_data:
    arm.animation_data.action = None
for b in arm.pose.bones:
    b.matrix_basis.identity()
bpy.context.view_layer.update()
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
body = next(o for o in meshes if o.data.name == 'M282')
for o in meshes:
    if o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.name = 'Body'
body.data.name = 'Body'
me = body.data
gnames = {g.index: g.name for g in body.vertex_groups}


def share(v, names):
    return sum(g.weight for g in v.groups if gnames[g.group] in names) / max(sum(g.weight for g in v.groups), 1e-9)


hair_names = {n for n in gnames.values() if n.startswith('Hair_')}
hair = np.array([share(v, hair_names) for v in me.vertices])
bow = np.array([share(v, BOW_J) for v in me.vertices])
rattle = np.array([share(v, RATTLE_J) for v in me.vertices])
spine2 = np.array([share(v, {'Spine2'}) for v in me.vertices])
co = np.array([v.co[:] for v in me.vertices])   # Blender: x, y = -glTF z (back is +y), z up

bm = bmesh.new()
bm.from_mesh(me)
bm.verts.ensure_lookup_table()
bm.faces.ensure_lookup_table()
# weld UV-seam splits first so islands are real islands
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bm.verts.ensure_lookup_table()
bm.faces.ensure_lookup_table()
# map welded verts back to the original attributes through position
from mathutils.kdtree import KDTree  # noqa: E402
kd = KDTree(len(co))
for i, c in enumerate(co):
    kd.insert(c, i)
kd.balance()
src = np.array([kd.find(v.co)[1] for v in bm.verts])
H, B, R, S2, P = hair[src], bow[src], rattle[src], spine2[src], co[src]

# islands
island = np.full(len(bm.verts), -1)
k = 0
for v in bm.verts:
    if island[v.index] >= 0:
        continue
    stack = [v]
    island[v.index] = k
    while stack:
        a = stack.pop()
        for e in a.link_edges:
            b = e.other_vert(a)
            if island[b.index] < 0:
                island[b.index] = k
                stack.append(b)
    k += 1
sizes = np.bincount(island)
main = int(sizes.argmax())
kill_island = set()
counts = {'hair_islands': 0, 'quiver_islands': 0, 'bow_islands': 0}
for i in range(k):
    sel = island == i
    if i == main:
        continue
    if H[sel].mean() > 0.3:
        kill_island.add(i); counts['hair_islands'] += 1
    elif B[sel].mean() > 0.5:
        kill_island.add(i); counts['bow_islands'] += 1
    elif S2[sel].mean() > 0.6 and P[sel][:, 1].min() > 0.3 and P[sel][:, 2].min() > 0.9:
        # behind the back (Blender +y is the back) and above the hips: the quiver and its arrows
        kill_island.add(i); counts['quiver_islands'] += 1
kill = []
n_hair_main = n_rattle = 0
for f in bm.faces:
    ids = [v.index for v in f.verts]
    if island[ids[0]] in kill_island:
        kill.append(f)
    elif H[ids].mean() > HAIR:
        kill.append(f); n_hair_main += 1
    elif R[ids].mean() > 0.5:
        kill.append(f); n_rattle += 1
print('DELETE', counts, 'hair faces on the main island', n_hair_main, 'rattle faces', n_rattle, 'total', len(kill))
edge_before = {e for e in bm.edges if e.is_boundary}
bmesh.ops.delete(bm, geom=kill, context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
# hair stubs cut loose from the scalp: drop every remaining piece under 60 faces behind the head and neck
pieces, seen = [], set()
for f0 in bm.faces:
    if f0 in seen:
        continue
    comp, stack = [], [f0]
    seen.add(f0)
    while stack:
        a = stack.pop()
        comp.append(a)
        for e in a.edges:
            for b in e.link_faces:
                if b not in seen:
                    seen.add(b)
                    stack.append(b)
    pieces.append(comp)
loose = [c for c in pieces if len(c) < 60 and min(v.co.z for f in c for v in f.verts) > 1.35
         and min(v.co.y for f in c for v in f.verts) > 0.22]   # behind the head centre (the eyes are in front)
bmesh.ops.delete(bm, geom=[f for c in loose for f in c], context="FACES")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
print("LOOSE pieces removed", len(loose), "faces", sum(len(c) for c in loose))
new_boundary = [e for e in bm.edges if e.is_boundary and e not in edge_before]
# thin slits where a hair root was cut: weld their rims (1.2 cm), then fill what is still open
bmesh.ops.remove_doubles(bm, verts=list({v for e in new_boundary for v in e.verts}), dist=0.012)
new_boundary = [e for e in bm.edges if e.is_valid and e.is_boundary and e not in edge_before]
filled = bmesh.ops.holes_fill(bm, edges=new_boundary, sides=0)
patch = {v for f in filled['faces'] for v in f.verts}
bmesh.ops.triangulate(bm, faces=filled['faces'])
print('FILL faces', len(filled['faces']), 'patch verts', len(patch), 'open boundary edges left',
      sum(1 for e in bm.edges if e.is_boundary))
# relax the patch rims a little toward their neighbours (keeps the openings from showing as flat lids)
for _ in range(3):
    bmesh.ops.smooth_vert(bm, verts=list(patch), factor=0.4, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bm.to_mesh(me)
bm.free()
me.update()
print('BODY verts', len(me.vertices), 'faces', len(me.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True)
arm.select_set(True)
bpy.ops.export_scene.gltf(filepath=PREVIEW, use_selection=True, export_animations=False, export_skins=True)
print('SAVED', OUT, PREVIEW)
