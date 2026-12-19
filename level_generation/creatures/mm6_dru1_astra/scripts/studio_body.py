"""Light the reviewed bind pose with the body maps and a flat head swatch per region."""
import bpy,numpy as np,sys,json,math
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
sys.dont_write_bytecode=True
from shader import material
from regions import linear
w=P/'work'
folder=w/'lit_body'
folder.mkdir(exist_ok=True)
keys=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(w/'stage2c.blend'))
sc=bpy.context.scene
ob=bpy.data.objects['Druidess']
me=ob.data
tex=P/'textures'
ramps=json.loads((tex/'dru1_ramps.json').read_text())['materials'][0]['ramps']
for name,r in ramps.items():material(name,r,'dru1',tex)
me.materials[0]=bpy.data.materials['dru1_a']
# Only the preview head uses corner colours. Its UV map remains available for approval.
a=me.color_attributes.new(name='Swatch',type='FLOAT_COLOR',domain='CORNER')
tags=np.load(w/'surface.npz')['tag']
a.data.foreach_set('color',np.repeat([linear(g) for g in tags],3,axis=0).astype('f').ravel())
head=me.materials[1]
head.use_nodes=True
tree=head.node_tree
attr=tree.nodes.new('ShaderNodeVertexColor')
attr.layer_name='Swatch'
bs=tree.nodes['Principled BSDF']
bs.inputs['Roughness'].default_value=.84
bs.inputs['Specular IOR Level'].default_value=.12
tree.links.new(attr.outputs[0],bs.inputs['Base Color'])
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(w/'stage3_body.blend'))
sc.render.engine='CYCLES'
sc.cycles.max_bounces=2
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX'
devices=prefs.get_devices_for_type('OPTIX')
if any(d.type=='OPTIX' for d in devices):
    for device in devices:device.use=device.type=='OPTIX'
    sc.cycles.device='GPU'
    sc.cycles.use_adaptive_sampling=False
sc.render.use_persistent_data=True
print(sc.cycles.device,[(d.name,d.type,d.use) for d in devices],flush=True)
sc.cycles.use_denoising=True
sc.cycles.denoiser='OPTIX' if sc.cycles.device=='GPU' else 'OPENIMAGEDENOISE'
sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=-1.38
sc.world=bpy.data.worlds.new('Studio sky')
sc.world.color=(.19,.203,.238)
sc.render.resolution_percentage=100
cam=bpy.data.objects.new('Review',bpy.data.cameras.new('Review'))
sc.collection.objects.link(cam)
sc.camera=cam
cam.data.sensor_fit='VERTICAL'
cam.data.sensor_height=24
lights=[]
for power,size,col in [(137,1.08,(1,.84,.69)),(48,1.72,(.75,.85,1)),(68,1.06,(1,.89,.73)),
                       (34,1.4,(1,.91,.86)),(6,.30,(1,1,1)),(35,.76,(.77,.84,1))]:
    data=bpy.data.lights.new('Softbox','AREA')
    data.energy=power
    data.shape='DISK'
    data.size=size
    data.color=col
    o=bpy.data.objects.new('Softbox',data)
    sc.collection.objects.link(o)
    lights.append(o)



shots={
    'chest':(0,(0,-.055,1.245),.343,1250,810,1),
    'belt':(5,(0,-.085,1.073),.191,936,570,3),
    'hands':(56,(.371,-.012,.867),.226,582,875,5),
    'palm':(-82,(.372,-.013,.866),.226,582,875,-3),
    'panel':(0,(0,-.10,.877),.439,810,1004,0),
    'boots':(26,(0,-.037,.235),.52,892,938,8),
    'cloak_back':(180,(0,.090,.9),1.702,922,1650,0),
    'gold_2m':(0,(0,-.06,1.16),.394,944,642,0)}
for tier in 'abc':
    for angle in range(0,360,45):
        shots[f'{tier}_{angle}']=(angle,(0,.015,.852),1.812,600,1184,0)
for key in keys or shots:
    tier=key[0] if key[1]=='_' else 'a'
    me.materials[0]=bpy.data.materials['dru1_'+tier]
    angle,center,span,width,height,elevation=shots[key]
    distance=2 if key=='gold_2m' else 0
    c=Vector(center)
    t=math.radians(angle)
    d=Vector((math.sin(t),-math.cos(t),0))
    u=Vector((math.cos(t),math.sin(t),0))
    cam.data.type='PERSP' if distance else 'ORTHO'
    cam.data.clip_start=3.884 if key=='palm' else .01
    cam.data.ortho_scale=span
    cam.data.lens=24*(distance or 1)/span
    cam.location=c+d*(math.sqrt(distance**2-(1.5-c.z)**2) if distance else 4)
    cam.location.z=1.50 if distance else c.z+4*math.tan(math.radians(elevation))
    cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
    for box,(across,depth,z) in zip(lights,[(-1,1.27,2.38),(1.2,1.54,1.64),(.76,-1,2.32),
                                        (-.58,.95,.32),(.10,1.2,1.92),(-1.35,-.4,1.14)]):
        offset=0
        box.location=u*across+d*depth+Vector((0,0,z+offset))
        box.rotation_euler=(Vector((0,0,1.17+offset))-box.location).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x=width
    sc.render.resolution_y=height
    sc.cycles.samples=48 if key[1]=='_' else 96
    sc.render.filepath=str(folder/(key+'.png'))
    bpy.ops.render.render(write_still=True)
