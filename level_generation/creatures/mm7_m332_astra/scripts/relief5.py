"""Cycles bake on the two frozen UV sets. Pack physical reach, short cavity and curvature as linear RGB."""
import bpy,sys,numpy as np
from pathlib import Path
p=Path(__file__).resolve().parents[1]
dst=p/'work/s5'
dst.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(p/'work/bake.blend'))
sc=bpy.context.scene
for ob in sc.objects:ob.location=(0,0,0)
sc.render.engine='CYCLES'
sc.cycles.device='CPU'
sc.cycles.samples=4
sc.render.bake.margin=8
sc.render.bake.use_selected_to_active=False
parts=sys.argv[sys.argv.index('--')+1:]
for part,n,count in [('head',1024,5062),('body',2048,6874)]:
    if parts and part not in parts:continue
    ob=bpy.data.objects[part]
    assert len(ob.data.polygons)==count and all(not o.modifiers for o in sc.objects)
    for o in sc.objects:o.select_set(o==ob)
    bpy.context.view_layer.objects.active=ob
    mat=bpy.data.materials.new(part)
    mat.use_nodes=True
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    tree=mat.node_tree
    nodes=tree.nodes
    link=tree.links.new
    pack=nodes.new('ShaderNodeCombineXYZ')
    for j,(reach,samples) in enumerate(((.07,32),(.009,24))):
        node=nodes.new('ShaderNodeAmbientOcclusion')
        node.inputs['Distance'].default_value=reach
        node.samples=samples
        link(node.outputs['AO'],pack.inputs[j])
    link(nodes.new('ShaderNodeNewGeometry').outputs['Pointiness'],pack.inputs[2])
    emit=nodes.new('ShaderNodeEmission')
    link(pack.outputs[0],emit.inputs[0])
    link(emit.outputs[0],nodes['Material Output'].inputs['Surface'])
    tex=nodes.new('ShaderNodeTexImage')
    img=bpy.data.images.new(part,n,n,alpha=False,float_buffer=True,is_data=True)
    tex.image=img
    nodes.active=tex
    bpy.ops.object.bake(type='EMIT')
    pixels=np.empty(n*n*4,'f')
    img.pixels.foreach_get(pixels)
    rgb=pixels.reshape(n,n,4)[::-1,:,:3]
    assert np.isfinite(rgb).all() and (rgb[:,:,0]>.7).mean()>.3 and rgb[:,:,2].std()>.001
    np.save(dst/f'{part}_relief.npy',rgb)
    print(part,n,np.percentile(rgb,[10,50,90],axis=(0,1)),flush=True)
