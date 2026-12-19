"""Perspective portraits, matching bind shots and tier turntables."""
import bpy,numpy as np,sys,json,math
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
sys.dont_write_bytecode=True
from shader import material
from regions import linear
w=P/'work'
folder=w/'s4b/lit'
folder.mkdir(exist_ok=True)
keys=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(w/'stage3_unpainted.blend'))
sc=bpy.context.scene
ob=bpy.data.objects['Druidess']
me=ob.data
from leather_normals import finish
data=np.load(w/'s4b/surface.npz')
assert len(me.vertices)==len(data['v'])
me.vertices.foreach_set('co',data['v'].astype('f').ravel())
me.update()
n=finish(*(data[k] for k in ('v','tri','tag','normals')))
me.normals_split_custom_set(n.reshape(-1,3).tolist())
tex=P/'textures'
ramps=json.loads((tex/'dru1_ramps.json').read_text())['materials'][0]['ramps']
for name,r in ramps.items():material(name,r,'dru1',tex)
me.materials[0]=bpy.data.materials['dru1_a']
if (tex/'dru1_head_basecolor.png').exists():
    me.materials[1]=material('Druidess_Head',None,'dru1_head',tex)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(w/'stage4b.blend'))
else:
    assert keys and all(k in ['hands','palm','boots','panel','belt','gold_2m'] for k in keys)
sc.render.engine='CYCLES'
# Mitigate a Cycles terminator at grazing incidence below the chin in the softbox setup.
ob.cycles.shadow_terminator_geometry_offset=1.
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
shots['shoulder']=(-43,(-.157,-.025,1.31),.157,900,740,18)
for a in (0,25,60,90):
    shots['face'+str(a)]=(a,(0,-.052,1.526),.214,1250,1240,0)
for a in (0,25,80,180,-80,-25):
    shots['bust'+str(a)]=(a,(0,0,1.46),.52,660,700,0)
for d in (1,1.5):
    for a in (-25,0,25):
        shots[f'close{d}_{a}']=(a,(0,-.02,1.507),d*.379,710,648,0)
for tier in 'abc':
    for angle in range(0,360,45):
        shots[f'{tier}_{angle}']=(angle,(0,.015,.852),1.812,600,1184,0)
shots['five']=(0,(0,0,.843),1.88,450,900,0)
for angle in (0,30,90,180):
    shots['cloak'+str(angle)]=(angle,(0,.075,.842),1.79,400,818,0)
for key in keys or [s for s in shots if s.startswith(('cloak','bust')) or s in ('boots','five','face0','face25')]:
    tier=key[0] if key[1]=='_' else 'a'
    me.materials[0]=bpy.data.materials['dru1_'+tier]
    angle,center,span,width,height,elevation=shots[key]
    distance=2 if key=='gold_2m' else 5 if key=='five' else 0
    if key.startswith('face'):distance=1.45
    if key.startswith('close'):distance=float(key[5:].split('_')[0])
    c=Vector(center)
    t=math.radians(angle)
    d=Vector((math.sin(t),-math.cos(t),0))
    u=Vector((math.cos(t),math.sin(t),0))
    cam.data.type='PERSP' if distance else 'ORTHO'
    cam.data.clip_start=3.884 if key=='palm' else .01
    cam.data.ortho_scale=span
    cam.data.lens=24*(distance or 1)/span
    cam.location=c+d*(math.sqrt(distance**2-(1.5-c.z)**2) if distance else 4)
    cam.location.z=(1.50 if key in ['gold_2m','five'] else c.z) if distance else c.z+4*math.tan(math.radians(elevation))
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
