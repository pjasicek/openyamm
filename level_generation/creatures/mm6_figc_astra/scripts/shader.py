"""Blender preview of the linear region engine shader."""
import bpy
def material(name,regions,stem,tex,installed=False):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    mat.use_fake_user=True
    mat['openyamm_specular_mask']=True
    mat['openyamm_specular']=1.
    tree=mat.node_tree
    bs=tree.nodes['Principled BSDF']
    bs.location=(400,80)
    tree.nodes['Material Output'].location=(730,80)
    link=tree.links.new
    def node(key,x,y):
        n=tree.nodes.new('ShaderNode'+key)
        n.location=(x,y)
        return n
    def image(kind,y):
        n=node('TexImage',-1220,y)
        n.image=bpy.data.images.load(str(tex/f'{stem}_{kind}.png'),check_existing=True)
        if kind!='basecolor': n.image.colorspace_settings.name='Non-Color'
        if kind=='region_mask': n.image.alpha_mode='CHANNEL_PACKED'
        if not n.image.packed_file: n.image.pack()
        return n.outputs[0]
    color=image('basecolor',620)
    if regions:
        lum=node('VectorMath',-890,530)
        lum.operation='DOT_PRODUCT'
        link(color,lum.inputs[0])
        lum.inputs[1].default_value=(.2126,.7152,.0722)
        mask=node('SeparateColor',-825,222)
        channels=image('region_mask',240)
        link(channels,mask.inputs[0])
        for i,ramp in enumerate(regions):
            y=530-275*i
            r=node('MapRange',-655,y)
            link(lum.outputs['Value'],r.inputs[0])
            r.inputs[1].default_value,r.inputs[2].default_value=ramp['range']
            stops=node('ValToRGB',-414,y)
            link(r.outputs[0],stops.inputs[0])
            elements=stops.color_ramp.elements
            elements.remove(elements[1])
            for j,col in enumerate(ramp['colors']):
                e=elements.new(j/15) if j else elements[0]
                e.color=(*col,1)
            tint=node('MixRGB',-100+i*200,y)
            link(channels.node.outputs[1] if i==3 else mask.outputs[i],tint.inputs[0])
            link(color,tint.inputs[1])
            link(stops.outputs[0],tint.inputs[2])
            color=tint.outputs[0]
    link(color,bs.inputs['Base Color'])
    orm=node('SeparateColor',-640,-120)
    link(image('orm',-102),orm.inputs[0])
    link(orm.outputs[1],bs.inputs['Roughness'])
    link(orm.outputs[2],bs.inputs['Metallic'])
    spec=node('Math',-282,-75)
    spec.operation='MULTIPLY'
    spec.inputs[1].default_value=.5
    link(orm.outputs[0],spec.inputs[0])
    link(spec.outputs[0],bs.inputs['Specular IOR Level'])
    normal=node('NormalMap',-520,-426)
    link(image('normal',-470),normal.inputs['Color'])
    link(normal.outputs[0],bs.inputs['Normal'])
    if installed:
        for key in ['Metallic','Specular IOR Level']:
            tree.links.remove(bs.inputs[key].links[0])
            bs.inputs[key].default_value=0
    return mat
