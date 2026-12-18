"""Static texture inputs and local quality probes only. Keep the final rig out of the paint service."""
from pathlib import Path
import bpy,sys,numpy as np
P=Path(__file__).resolve().parents[1]
work=P/'work'
paint='paint' in sys.argv
fitted='fitted' in sys.argv
for part,size,stem in (('head',1024,'pfem_head'),('body',2048,'pfem')):
    if 'head' in sys.argv and part!='head': continue
    file=work/(part+('_paint' if paint else '_fitted' if fitted else '')+'.glb')
    a=np.load(work/f'{part}_uv.npz')
    d=np.load(work/'bound.npz')
    if not (paint or fitted) and (work/'uv.blend').exists():
        # A frozen upload can only be refreshed for the explicitly requested head correction.
        assert 'head' in sys.argv and 'retired_uv_pct' in a
        bpy.ops.wm.open_mainfile(filepath=str(work/'uv.blend'))
        mesh,=[o.data for o in bpy.context.scene.objects if o.type=='MESH']
        uv=np.array([p.uv[:] for p in mesh.uv_layers.active.data]).reshape(-1,3,2)
        assert np.array_equal(uv[a['which']],a['uv'].astype('f'))
        assert np.array_equal(d['v'][d['tri'][a['which']]],a['positions'])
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
    mat=bpy.data.materials.new(part)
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
