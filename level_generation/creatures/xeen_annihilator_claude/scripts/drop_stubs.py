"""Remove three leftover Meshy rods at the pelvis (pieces 61 up-forward, 65 back, 67 down-front: stubs of Meshy's own
leg sockets that clean.py's rule kept) from the UV master and the keyed master, without touching any other face
or UV (the paint belongs to this layout). Saves work/anim_base.blend and work/anim_v1.blend in place."""
import bpy, bmesh, os
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DROP = {61, 65, 67}
for name in ('anim_base.blend', 'anim_v1.blend'):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', name))
    m = bpy.data.objects['Annihilator']
    bm = bmesh.new(); bm.from_mesh(m.data)
    pl = bm.faces.layers.int.get('piece'); prt = bm.faces.layers.int.get('part')
    faces = [f for f in bm.faces if f[prt] <= 2 and f[pl] in DROP]
    bmesh.ops.delete(bm, geom=faces, context='FACES')
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context='VERTS')
    bm.to_mesh(m.data); bm.free(); m.data.update()
    print('DROPPED', name, len(faces), 'faces; now', len(m.data.polygons))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', name))
