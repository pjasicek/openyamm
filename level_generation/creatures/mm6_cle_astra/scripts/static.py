"""Static texture inputs and local quality probes only. Keep the final rig out of the paint service."""
from pathlib import Path
import bpy,sys,numpy as np
P=Path(__file__).resolve().parents[1]
work=P/'work'
paint='paint' in sys.argv
for part,size,stem in (('head',1024,'cle_head'),('body',2048,'cle')):
    if {'head','body'}.intersection(sys.argv) and part not in sys.argv: continue
    file=work/(part+('_paint' if paint else '')+'.glb')
    a=np.load(work/f'{part}_uv.npz')
    d=np.load(work/'bound.npz')
    assert paint or not (work/'uv.blend').exists()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    idx,t=np.unique(d['tri'][a['which']],return_inverse=True)
    me=bpy.data.meshes.new(part)
    me.from_pydata(d['v'][idx].tolist(),[],t.reshape(-1,3).tolist())
    me.uv_layers.new().data.foreach_set('uv',a['uv'].astype('f').ravel())
    me.update()
    assert not me.validate()
    obj=bpy.data.objects.new(part,me)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    for p in me.polygons: p.use_smooth=True
    me.normals_split_custom_set(d['normals'][a['which']].reshape(-1,3).tolist())
    mat=bpy.data.materials.new('Parted honey brown hair, light tan skin' if part=='head' else 'Green tunic, rust wool cloak, olive trousers, brown leather, gold cuffs')
    me.materials.append(mat)
    mat.use_nodes=True
    tree=mat.node_tree
    tex=tree.nodes.new('ShaderNodeTexImage')
    if paint:
        tex.image=bpy.data.images.load(str(P/f'textures/{stem}_basecolor.png'))
    else:
        tex.image=bpy.data.images.new(part,size,size)
        tex.image.generated_color=(.62,.62,.62,1)
        tex.image.pack()
    tree.links.new(tex.outputs[0],tree.nodes['Principled BSDF'].inputs['Base Color'])
    bpy.ops.export_scene.gltf(filepath=str(file),export_format='GLB',export_animations=False,export_skins=False)
