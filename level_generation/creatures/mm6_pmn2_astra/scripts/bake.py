"""Short range AO, object normals and a fine bevel in tangent space. No paint."""
from pathlib import Path
import bpy,sys
P=Path(__file__).resolve().parents[1]
folder=P/'textures/bakes'
folder.mkdir(exist_ok=True,parents=True)
for part in sys.argv[sys.argv.index('--')+1:] or ['body','head','staff']:
    bpy.ops.wm.open_mainfile(filepath=str(P/'work/s3a/bake.blend'))
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.render.bake.margin=2 if part!='body' else 3
    sc.render.bake.margin_type='EXTEND'
    sc.render.bake.use_selected_to_active=False
    if not sc.world:sc.world=bpy.data.worlds.new('World')
    sc.world.light_settings.distance=.035
    ob=bpy.data.objects[part]
    for o in sc.objects:o.select_set(o==ob)
    bpy.context.view_layer.objects.active=ob
    mat=bpy.data.materials.new(part)
    ob.data.materials.append(mat)
    mat.use_nodes=True
    tree=mat.node_tree
    node=tree.nodes.new('ShaderNodeTexImage')
    for name in ['ao','object','normal']:
        size=2048 if part=='body' and name=='ao' else 1024
        im=bpy.data.images.new(name,256 if part=='staff' else size,size,alpha=False)
        im.colorspace_settings.name='Non-Color'
        if name=='normal':
            bevel=tree.nodes.new('ShaderNodeBevel')
            bevel.inputs['Radius'].default_value=.0006 if part=='body' else .00032
            bevel.samples=8
            tree.links.new(bevel.outputs[0],tree.nodes['Principled BSDF'].inputs['Normal'])
        node.image=im
        tree.nodes.active=node
        sc.cycles.samples={'ao':96,'object':1,'normal':8}[name]
        sc.render.bake.normal_space='OBJECT' if name=='object' else 'TANGENT'
        bpy.ops.object.bake(type='AO' if name=='ao' else 'NORMAL')
        im.filepath_raw=str(folder/f'{part}_{name}.png')
        im.file_format='PNG'
        im.save()
        print('Baked',im.filepath_raw,flush=True)
