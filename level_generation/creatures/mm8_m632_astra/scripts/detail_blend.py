"""Save one sculpt per game part at rest in Blender. Socket prop remains in attachment space."""
import bpy,numpy as np
from pathlib import Path
p=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
sets=[bpy.data.collections.new(n) for n in ('Dwarf - bind','Crossbow - socket')]
for group in sets:bpy.context.scene.collection.children.link(group)
sets[1].hide_viewport=True
data=np.load(p/'work/tmp/detail.npz')
v,f=data['v'],data['f']
i=j=0
for name,col,prop,nv,nf in data['info']:
    nv,nf=int(nv),int(nf)
    mesh=bpy.data.meshes.new(str(name))
    mesh.from_pydata((v[i:i+nv]*[1,-1,1]).tolist(),[],(f[j:j+nf,::-1]-i).tolist())
    assert not mesh.validate(),name
    mesh.polygons.foreach_set('use_smooth',np.ones(nf,dtype=bool))
    obj=bpy.data.objects.new(str(name),mesh)
    obj.color=[(n/255)**2.2 for n in bytes.fromhex(col)]+[1.]
    sets[int(prop)].objects.link(obj)
    i+=nv;j+=nf
assert i==len(v) and j==len(f)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active;space.overlay.show_overlays=False
        space.shading.color_type='OBJECT'
        space.region_3d.view_distance=2.65
        space.region_3d.view_location=(0,0,.70)
        space.region_3d.view_rotation=(.78,.59,-.10,-.18)
print('Objects',len(data['info']),'vertices',len(v),'faces',len(f))
bpy.ops.wm.save_as_mainfile(filepath=str(p/'work/m632_detail.blend'),compress=True)
