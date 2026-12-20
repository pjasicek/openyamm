"""Static texture inputs and local quality probes only. Keep the final rig out of the paint service."""
from pathlib import Path
import bpy,sys,numpy as np
P=Path(__file__).resolve().parents[1]
work=P/'work'
assert not (work/'uv.blend').exists()
d=np.load(work/'motion.npz')
for part,size in [('head',1024),('body',2048)]:
    a=np.load(work/f'{part}_uv.npz')
    vertices=np.load(work/'surface.npz')['v']/1000
    file=work/f'{part}.glb'
    bpy.ops.wm.read_factory_settings(use_empty=True)
    idx,t=np.unique(d['tri'][a['which']],return_inverse=True)
    me=bpy.data.meshes.new(part)
    me.from_pydata(vertices[idx].tolist(),[],t.reshape(-1,3).tolist())
    me.uv_layers.new().data.foreach_set('uv',a['uv'].astype('f').ravel())
    me.update()
    assert not me.validate()
    obj=bpy.data.objects.new(part,me)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    for p in me.polygons: p.use_smooth=True
    mat=bpy.data.materials.new(part)
    me.materials.append(mat)
    mat.use_nodes=True
    tree=mat.node_tree
    tex=tree.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.new(part,size,size)
    tex.image.generated_color=(.62,.62,.62,1)
    tex.image.pack()
    tree.links.new(tex.outputs[0],tree.nodes['Principled BSDF'].inputs['Base Color'])
    bpy.ops.export_scene.gltf(filepath=str(file),export_format='GLB',export_animations=False,export_skins=False)
