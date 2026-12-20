"""Wire the shared textures and native 16-stop tints into the accepted animation scene."""
import bpy,json
from pathlib import Path
w=Path(__file__).resolve().parents[1]/'work'
import sys
final='final' in sys.argv
maps=w.parent/'textures'/('final' if final else 'graded')
cfg=json.loads((maps/'ramps.json').read_text())
bpy.ops.wm.open_mainfile(filepath=str(w/'uv.blend'))
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
scene['Monster ID']=342
scene.id_properties_ui('Monster ID').update(min=340,max=348,default=342,description='m332 A1 through C3')
obj=bpy.data.objects['Elf']
for channel,(part,entry,mat) in enumerate(zip(['body','head'],cfg['materials'],obj.data.materials)):
    print(part,mat.name)
    assert mat.name==entry['base']
    mat.use_nodes=True
    tree=mat.node_tree
    tree.nodes.clear()
    link=tree.links.new
    def node(kind,x,y,label=''):
        n=tree.nodes.new('ShaderNode'+kind)
        n.location=x,y
        n.label=label
        if label:n.name=label
        return n
    def image(kind,y):
        tex=node('TexImage',-1390,y,kind)
        path=maps/f'{part}_{kind}.png'
        img=bpy.data.images.load(str(path))
        if kind!='basecolor':img.colorspace_settings.name='Non-Color'
        if kind=='mask':img.alpha_mode='CHANNEL_PACKED'
        img.filepath=bpy.path.relpath(str(path))
        tex.image=img
        return tex.outputs[0]
    base=image('basecolor',1050)
    mask=node('SeparateColor',-1050,650,'Hose R / Hair G')
    link(image('mask',670),mask.inputs[0])
    lum=node('VectorMath',-1050,1060,'Linear luminance')
    lum.operation='DOT_PRODUCT'
    lum.inputs[1].default_value=(.2126,.7152,.0722)
    link(base,lum.inputs[0])
    t=node('MapRange',-843,1030)
    link(lum.outputs['Value'],t.inputs[0])
    low,high=entry['ramps'][cfg['variants'][0]][channel]['range']
    t.inputs[1].default_value=low
    t.inputs[2].default_value=high
    selector=node('Value',-843,535,'Monster ID')
    driver=selector.outputs[0].driver_add('default_value').driver
    driver.type='AVERAGE'
    var=driver.variables.new()
    var.type='SINGLE_PROP'
    target=var.targets[0]
    target.id_type='SCENE'
    target.id=scene
    target.data_path='["Monster ID"]'
    for j,key in enumerate(cfg['variants']):
        y=1050-j*308
        r=entry['ramps'][key][channel]
        assert r['range']==[low,high] and len(r['colors'])==16
        ramp=node('ValToRGB',-590,y,key)
        stops=ramp.color_ramp.elements
        stops.remove(stops[1])
        for i,col in enumerate(r['colors']):
            e=stops.new(i/15) if i else stops[0]
            e.color=(*col,1)
        link(t.outputs[0],ramp.inputs[0])
        if j==0:
            dye=ramp.outputs[0]
            continue
        test=node('Math',-270,y,'ID '+str(340+j))
        test.operation='COMPARE'
        test.inputs[1].default_value=340+j
        test.inputs[2].default_value=.25
        link(selector.outputs[0],test.inputs[0])
        pick=node('MixRGB',-60,y)
        link(test.outputs[0],pick.inputs[0])
        link(dye,pick.inputs[1])
        link(ramp.outputs[0],pick.inputs[2])
        dye=pick.outputs[0]
    paint=node('MixRGB',165,545,entry['regions'][channel])
    link(mask.outputs[channel],paint.inputs[0])
    link(base,paint.inputs[1])
    link(dye,paint.inputs[2])
    orm=node('SeparateColor',160,268,'AO / roughness / metallic')
    link(image('orm',290),orm.inputs[0])
    bump=node('NormalMap',160,0)
    link(image('normal',-90),bump.inputs['Color'])
    shader=node('BsdfPrincipled',409,547)
    link(paint.outputs[0],shader.inputs['Base Color'])
    link(orm.outputs[1],shader.inputs['Roughness'])
    link(orm.outputs[2],shader.inputs['Metallic'])
    link(bump.outputs['Normal'],shader.inputs['Normal'])
    link(shader.outputs[0],node('OutputMaterial',744,548).inputs['Surface'])
    for n in tree.nodes:n.select=False
    tree.nodes.active=tree.nodes['basecolor']
    tree.nodes.active.select=True
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.shading.type='MATERIAL'
        space.overlay.show_overlays=False
        space.region_3d.view_location=(0,0,.91)
        space.region_3d.view_distance=2.94
        space.region_3d.view_rotation=(.70710678,.70710678,0,0)
scene.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=str(w/('stage4.blend' if final else 'stage3.blend')))
