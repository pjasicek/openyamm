"""Bear rig (quadruped playbook route): skeleton from joints read off the mesh (scripts/slice_legs.py, the profile and
leg columns), Blender automatic (heat) weights, the small pieces (eyes, nose, ears) fully on Head.
Forward -Y, up Z, character left +X. The rest stance keeps the masters' offset paws (right front 7 cm and right hind
10 cm ahead); clips place the paws by IK, so the bind pose may be asymmetric.

    rig_bear.py <reduced.blend> <out.blend>
"""
import bmesh
import bpy
import sys

from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
src, out = argv
bpy.ops.wm.open_mainfile(filepath=src)
mesh = bpy.data.objects['Bear']
V = Vector

CHAINS = {
    # key: (parent bone, joint points) -> bones between consecutive points
    'Spine': (None, [V((0, 0.36, 0.43)), V((0, 0.14, 0.45)), V((0, -0.08, 0.48)), V((0, -0.25, 0.48))]),
    'Neck': ('Spine3', [V((0, -0.25, 0.48)), V((0, -0.36, 0.47))]),
    'Head': ('Neck1', [V((0, -0.36, 0.47)), V((0, -0.51, 0.41))]),
    'Tail': ('Spine1', [V((0, 0.43, 0.46)), V((0, 0.51, 0.44))]),
    'Scap_L': ('Spine3', [V((0.07, -0.13, 0.57)), V((0.15, -0.17, 0.40))]),
    'Scap_R': ('Spine3', [V((-0.07, -0.13, 0.57)), V((-0.15, -0.17, 0.40))]),
    'Front_L': ('Scapula_L', [V((0.15, -0.17, 0.40)), V((0.17, -0.10, 0.23)), V((0.18, -0.10, 0.07)),
                              V((0.19, -0.215, 0.02))]),
    'Front_R': ('Scapula_R', [V((-0.15, -0.17, 0.40)), V((-0.16, -0.125, 0.23)), V((-0.157, -0.165, 0.07)),
                              V((-0.14, -0.29, 0.02))]),
    'Hind_L': ('Spine1', [V((0.12, 0.36, 0.42)), V((0.15, 0.30, 0.25)), V((0.15, 0.435, 0.07)),
                          V((0.165, 0.32, 0.02))]),
    'Hind_R': ('Spine1', [V((-0.12, 0.34, 0.42)), V((-0.155, 0.26, 0.25)), V((-0.175, 0.335, 0.07)),
                          V((-0.19, 0.22, 0.02))]),
}
NAMES = {'Spine': ['Spine1', 'Spine2', 'Spine3'], 'Neck': ['Neck1'], 'Head': ['Head'], 'Tail': ['Tail1'],
         'Scap_L': ['Scapula_L'], 'Scap_R': ['Scapula_R']}
for s in ('L', 'R'):
    NAMES['Front_' + s] = [f'UpperArm_{s}', f'ForeArm_{s}', f'FrontPaw_{s}']
    NAMES['Hind_' + s] = [f'Thigh_{s}', f'Shin_{s}', f'HindPaw_{s}']
ORDER = ['Spine', 'Neck', 'Head', 'Tail', 'Scap_L', 'Scap_R', 'Front_L', 'Front_R', 'Hind_L', 'Hind_R']

arm = bpy.data.armatures.new('Bear_Rig')
rig = bpy.data.objects.new('Bear_Rig', arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
for o in bpy.data.objects:
    o.select_set(o == rig)
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.edit_bones
for key in ORDER:
    parent, pts = CHAINS[key]
    prev = eb[parent] if parent else None
    for i, name in enumerate(NAMES[key]):
        b = eb.new(name)
        b.head, b.tail = pts[i], pts[i + 1]
        b.align_roll(V((0, 0, 1)) if key in ('Spine', 'Neck', 'Head', 'Tail') else V((0, -1, 0)))
        b.parent = prev
        b.use_connect = prev is not None and i > 0
        prev = b
bpy.ops.object.mode_set(mode='OBJECT')

for o in bpy.data.objects:
    o.select_set(o in (mesh, rig))
bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')

# Pieces (every loose part but the largest) go fully to Head.
bm = bmesh.new()
bm.from_mesh(mesh.data)
bm.verts.ensure_lookup_table()
comp = {}
cid = 0
for v in bm.verts:
    if v.index in comp:
        continue
    stack = [v]
    comp[v.index] = cid
    while stack:
        c = stack.pop()
        for e in c.link_edges:
            w = e.other_vert(c)
            if w.index not in comp:
                comp[w.index] = cid
                stack.append(w)
    cid += 1
bm.free()
counts = {}
for c in comp.values():
    counts[c] = counts.get(c, 0) + 1
main = max(counts, key=counts.get)
piece_verts = [i for i, c in comp.items() if c != main]
head = mesh.vertex_groups['Head']
for vg in mesh.vertex_groups:
    vg.remove(piece_verts)
head.add(piece_verts, 1.0, 'REPLACE')
empty = [v.index for v in mesh.data.vertices if not v.groups]
print('RIGGED bones', len(arm.bones), 'pieces verts', len(piece_verts), 'unweighted verts', len(empty))
for vg in mesh.vertex_groups:
    n = sum(1 for v in mesh.data.vertices for g in v.groups if g.group == vg.index and g.weight > 0.5)
    print('GROUP', vg.name, 'verts>0.5', n)
bpy.ops.wm.save_as_mainfile(filepath=out)
print('SAVED', out)
