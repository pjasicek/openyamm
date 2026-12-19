"""Neutral paint models only. Reopen each through Blender's glTF importer."""
import bpy,numpy as np,json,sys
from pathlib import Path
P=Path(__file__).resolve().parents[1]
w=P/'work/s3a'
requests=P/'requests'
requests.mkdir(exist_ok=True)
only=sys.argv[sys.argv.index('--')+1:]
results=json.loads((P/'review/s3a/reimport.json').read_text()) if only else {}
for name,sx,sy in [('body',2048,2048),('head',1024,1024),('staff',256,1024)]:
    if only and name not in only:continue
    path=(w if name=='staff' else requests)/(name+'.glb')
    bpy.ops.wm.open_mainfile(filepath=str(w/'bake.blend'))
    ob=bpy.data.objects[name]
    ob.location=(0,0,0)
    bpy.context.view_layer.objects.active=ob
    for o in bpy.context.scene.objects:o.select_set(o==ob)
    m=bpy.data.materials.new(name)
    ob.data.materials.append(m)
    m.use_nodes=True
    tree=m.node_tree
    tex=tree.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.new(name,sx,sy)
    tex.image.generated_color=(.62,.62,.62,1)
    tex.image.pack()
    tree.links.new(tex.outputs[0],tree.nodes['Principled BSDF'].inputs['Base Color'])
    bpy.ops.export_scene.gltf(filepath=str(path),use_selection=True,export_format='GLB',export_animations=False,export_skins=False)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path),merge_vertices=False)
    obj,=bpy.context.scene.objects
    assert obj.type=='MESH' and not obj.modifiers and not bpy.data.actions and len(obj.data.materials)==1
    me=obj.data
    source=np.load(w/f'{name}_uv.npz')
    q=np.array([v.co[:] for v in me.vertices])[[l.vertex_index for l in me.loops]].reshape(-1,3,3)
    uv=np.array([i.uv[:] for i in me.uv_layers.active.data]).reshape(-1,3,2)
    err=float(np.max(abs(q-source['positions'])))
    delta=float(np.max(abs(uv-source['uv'])))
    assert err<1e-6 and delta<1e-6
    results[name]=dict(triangles=len(q),max_uv_error=delta,max_position_error_m=err)
    print(name,results[name],flush=True)
(P/'review/s3a/reimport.json').write_text(json.dumps(results,indent=2))
