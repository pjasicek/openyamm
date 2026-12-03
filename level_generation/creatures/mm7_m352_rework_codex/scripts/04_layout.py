"""Pack the body and the head separately. Preserve original loop UVs for the MM7 palette masks."""
import sys,json
from pathlib import Path
import bpy
import numpy as np

P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared'))
import uv_atlas
bpy.ops.wm.open_mainfile(filepath=str(P/'work/03_grafted.blend'))
body=bpy.data.objects['Body']; rig=body.parent; me=body.data
co=np.array([v.co[:] for v in me.vertices])
tri=np.array([p.vertices[:] for p in me.polygons])
old_uv=np.array([p.uv[:] for p in me.uv_layers['UVMap'].data]).reshape(-1,3,2)
hands=np.array([e.value for e in me.attributes['hand'].data],bool)
head=np.array([e.value for e in me.attributes['head'].data],bool) & ~hands
skin=np.array([e.value for e in me.attributes['forearm_skin'].data],bool)|hands
assert head.any() and hands.sum()==1398 and np.all(np.isfinite(old_uv))
assert np.all([p.loop_indices[0]==3*p.index for p in me.polygons])
normals=np.array([v.normal[:] for v in me.vertices])
bones=[b.name for b in rig.data.bones]
groups={g.index:bones.index(g.name) for g in body.vertex_groups if g.name in bones}
wj=np.zeros((len(co),4),np.uint16); ww=np.zeros((len(co),4))
for v in me.vertices:
    weights=sorted([(g.weight,groups[g.group]) for g in v.groups if g.group in groups and g.weight>0],reverse=True)[:4]
    assert weights
    for j,(weight,index) in enumerate(weights):
        wj[v.index,j]=index;ww[v.index,j]=weight
ww/=ww.sum(1,keepdims=True)
parent=np.array([bones.index(b.parent.name) if b.parent else -1 for b in rig.data.bones])
C=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1]])
rest=np.array([C.T@np.array(b.matrix_local) for b in rig.data.bones])
# Body fit built editor bones in donor world frames. Keep those exact matrices for the portable file.
original=json.loads((P/'work/02_rig.json').read_text())
for i,n in enumerate(bones):
    if n in original: assert np.max(np.abs(rest[i]-original[n]))<.0002,(n,rest[i],original[n])
uvs=np.zeros_like(old_uv);report={}
for name,selected in [('body',~head),('head',head)]:
    fi=np.where(selected)[0]; vertices,idx=np.unique(tri[fi],return_inverse=True)
    sm=bpy.data.meshes.new(name);sm.from_pydata(co[vertices].tolist(),[],idx.reshape(-1,3).tolist());sm.update()
    ob=bpy.data.objects.new(name,sm);bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active=ob
    for obj in bpy.context.scene.objects: obj.select_set(obj==ob)
    report[name]=uv_atlas.unwrap(ob,size=2048 if name=='body' else 1024,margin_px=3,weld=0,
                                  sparrow_seconds=12,sparrow_runs=3)
    corners=np.array([l.uv[:] for l in sm.uv_layers.active.data]).reshape(-1,3,2)
    uvs[fi]=corners
    bpy.ops.export_scene.gltf(filepath=str(P/f'work/04_{name}_upload.glb'),use_selection=True,
                              export_format='GLB',export_animations=False,export_materials='NONE')
    bpy.data.objects.remove(ob,do_unlink=True)
bpy.context.view_layer.objects.active=body;body.select_set(True)
layer=me.uv_layers.new(name='Packed');layer.data.foreach_set('uv',uvs.ravel())
me.uv_layers.active=layer
for m in ('MM7 Body','MM7 Head'): me.materials.append(bpy.data.materials.new(m))
for p in me.polygons:p.material_index=int(head[p.index])
bpy.ops.wm.save_as_mainfile(filepath=str(P/'work/04_layout.blend'))
flip=lambda a:a*[1,-1]+[0,1]
np.savez_compressed(P/'work/04_mesh.npz',p=co@C[:3,:3],n=normals@C[:3,:3],tri=tri,
                    uv=flip(uvs),old_uv=flip(old_uv),head=head,hand=hands,skin=skin,
                    j=wj,w=ww,rest=rest,parent=parent,bones=np.array(bones))
(P/'work/04_layout.json').write_text(json.dumps(report,indent=2,default=float))
print('PACKED',[(n,report[n].get('fallbacks')) for n in report])
