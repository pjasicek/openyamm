"""Make both editable surfaces and measure initial simplifications in background Blender."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import bpy
import shape
from shape import *
import importlib

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
scene.render.fps=30

def create(tag,m):
    geo=bpy.data.meshes.new(tag)
    geo.from_pydata((m.verts[:,[0,2,1]]*[.001,-.001,.001]).tolist(),[],m.tri.tolist())
    geo.update()
    assert not geo.validate(verbose=True)
    obj=bpy.data.objects.new(tag,geo)
    scene.collection.objects.link(obj)
    for k,color in m.clay.items():
        mat=bpy.data.materials.get(k) or bpy.data.materials.new(k)
        mat.diffuse_color=(*color,1)
        geo.materials.append(mat)
    for poly,mat in zip(geo.polygons,m.materials):
        poly.material_index=list(m.clay).index(mat)
        poly.use_smooth=True
    for b,col in zip(m.names,m.skin.T):
        group=obj.vertex_groups.new(name=b)
        for i in np.flatnonzero(col):
            group.add([int(i)],float(col[i]),'REPLACE')
    return obj

body=create('Ghoul',shape)
bpy.context.view_layer.objects.active=body
body.select_set(True)
n=np.empty((len(verts),3),np.float32)
body.data.vertices.foreach_get('normal',n.ravel())
assert np.all(np.linalg.norm(n,axis=1)>.98)
np.save(W/'normals.npy',n[:,[0,2,1]]*[1,1,-1])
with (OUT/'levels.tsv').open('w') as log:
    print('Class\tLOD\tTarget\tMeasured',file=log)
    print(f'Body\t0\t12000\t{len(tri)}',file=log)
    for label,goals in [('Body',[4000,1600,900]),('Shadow',[1200,1000,600,350])]:
        if label=='Shadow':
            import bmesh
            bm=bmesh.new()
            bm.from_mesh(body.data)
            discard=[v for v in bm.verts if labels[v.index].endswith(('Rings','Stud','Lacing','Seam','Teeth','Toenails',
                     'Grin','Cheek','Eyes','Socket','Orbit','Nose','EarFold','Concha'))]
            bmesh.ops.delete(bm,geom=discard,context='VERTS')
            mesh=bpy.data.meshes.new('Preview')
            bm.to_mesh(mesh)
            bm.free()
            proxy=bpy.data.objects.new('Shadow',mesh)
            scene.collection.objects.link(proxy)
        else:
            proxy=body
        for level,target in enumerate(goals,int(label=='Body')):
            mod=proxy.modifiers.new('Initial test','DECIMATE')
            mod.ratio=target/len(proxy.data.polygons)
            mod.use_collapse_triangulate=True
            obj=proxy.evaluated_get(bpy.context.evaluated_depsgraph_get())
            print(f'{label}\t{level}\t{target}\t{len(obj.data.loop_triangles)}',file=log)
            proxy.modifiers.remove(mod)
bpy.data.objects.remove(proxy,do_unlink=True)
bpy.data.meshes.remove(mesh)
sys.argv.append('--fine')
fine=create('Detailed',importlib.reload(shape))
np.savez(W/'detail_surface.npz',v=shape.verts*.001,f=shape.tri,mat=shape.materials,labels=shape.labels)
fine.hide_set(True)
fine.hide_render=True
assert len(fine.data.vertices)>50000
print('Detailed',len(fine.data.vertices),len(fine.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=str(W/'surfaces.blend'),compress=True)
print((OUT/'levels.tsv').read_text())
