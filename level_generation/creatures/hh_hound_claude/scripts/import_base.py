"""Import the accepted old hound (source/hes_hound.glb = hes_hound_codex/export/hes_hound.glb, colour rev 3, motion
rev 2) and keep its LOD0 body, rig and nine clips. The six throat-fissure strips are deleted (the ember cracks are
painted and emitted by the hide's emission mask now); the mouth-glow surface is split into its own object MawGlow
(factor-only emission, no texture, kept out of the atlas). Saves work/base.blend with objects Hound, MawGlow and
Hound_Rig; prints sizes and groups."""
import bpy, bmesh, os, json
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, 'source', 'hes_hound.glb'))
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
mesh = next(o for o in bpy.data.objects if o.type == 'MESH')
print('IMPORTED', rig.name, mesh.name, [m.name for m in mesh.data.materials])
rig.name = 'Hound_Rig'; mesh.name = 'Hound'
for o in list(bpy.data.objects):
    if o not in (rig, mesh):
        print('EXTRA', o.name, o.type); bpy.data.objects.remove(o)
mats = [m.name if m else '' for m in mesh.data.materials]
bm = bmesh.new(); bm.from_mesh(mesh.data)
fiss = [f for f in bm.faces if mats[f.material_index].startswith('ThroatFissures')]
bmesh.ops.delete(bm, geom=fiss, context='FACES')
loose = [v for v in bm.verts if not v.link_faces]
bmesh.ops.delete(bm, geom=loose, context='VERTS')
bm.to_mesh(mesh.data); bm.free()
print('FISSURE_FACES_DELETED', len(fiss))
# weld the vertices the GLB split at every old UV seam (uv_atlas's own weld refuses when a face would collapse;
# the old UVs are replaced anyway). Faces that collapse or duplicate are removed and counted.
bm = bmesh.new(); bm.from_mesh(mesh.data)
glow_mat = {i for i, n in enumerate(mats) if n.startswith('MawGlow')}
hide_verts = list({v for f in bm.faces if f.material_index not in glow_mat for v in f.verts})
nv0, nf0 = len(bm.verts), len(bm.faces)
bmesh.ops.remove_doubles(bm, verts=hide_verts, dist=1e-5)
degen = [f for f in bm.faces if f.calc_area() < 1e-12 or len(set(f.verts)) < 3]
bmesh.ops.delete(bm, geom=degen, context='FACES')
seen = {}; dup = []
for f in bm.faces:
    k = tuple(sorted(v.index for v in f.verts))
    if k in seen: dup.append(f)
    else: seen[k] = f
bmesh.ops.delete(bm, geom=dup, context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
print('WELD verts', nv0, '->', len(bm.verts), 'faces', nf0, '->', len(bm.faces), 'degenerate', len(degen),
      'duplicate', len(dup))
bm.to_mesh(mesh.data); bm.free()
# split the maw glow into its own object
for o in bpy.data.objects: o.select_set(o == mesh)
bpy.context.view_layer.objects.active = mesh
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT')
bpy.ops.object.mode_set(mode='OBJECT')
for p in mesh.data.polygons:
    p.select = mats[p.material_index].startswith('MawGlow')
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
glow = next(o for o in bpy.data.objects if o.type == 'MESH' and o != mesh)
glow.name = 'MawGlow'
for ob in (mesh, glow):
    # drop unused material slots
    used = {p.material_index for p in ob.data.polygons}
    for i in reversed(range(len(ob.data.materials))):
        if i not in used:
            ob.data.materials.pop(index=i)
    print('OBJ', ob.name, 'tris', len(ob.data.polygons), 'verts', len(ob.data.vertices),
          'mats', [m.name for m in ob.data.materials], 'uv', [u.name for u in ob.data.uv_layers])
print('GROUPS', [g.name for g in mesh.vertex_groups])
print('ACTIONS', [(a.name, tuple(a.frame_range)) for a in bpy.data.actions])
print('FPS', bpy.context.scene.render.fps)
print('BONES', [(b.name, b.parent.name if b.parent else None, tuple(round(c, 3) for c in b.head_local),
                 tuple(round(c, 3) for c in b.tail_local)) for b in rig.data.bones])
xs = [mesh.matrix_world @ v.co for v in mesh.data.vertices]
print('BBOX', [round(min(v[i] for v in xs), 3) for i in range(3)], [round(max(v[i] for v in xs), 3) for i in range(3)])
print('RIG_XFORM', tuple(rig.matrix_world), 'MESH_PARENT', mesh.parent.name if mesh.parent else None)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'base.blend'))
print('SAVED base.blend')
